"""Integration tests against a disposable copy of the acquired public-data database."""
import io,json,shutil
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert,text
from sqlalchemy.exc import IntegrityError
import backend.db as db
import backend.analytics as analytics
import backend.main as main
from backend.db import make_engine,ROOT
from backend.reports import pdf_report,export_data,safe_csv
@pytest.fixture(scope='module')
def client(tmp_path_factory):
    source=ROOT/'data/processed/caremetrics.db'
    if not source.exists():pytest.skip('Run acquisition and pipeline before integration tests')
    path=tmp_path_factory.mktemp('integration')/'test.db'
    # SQLite online backup includes committed WAL transactions.
    import sqlite3
    with sqlite3.connect(source) as src,sqlite3.connect(path) as dst:src.backup(dst)
    eng=make_engine('sqlite:///'+str(path));old_db,old_a,old_m=db.engine,analytics.engine,main.engine
    db.engine=analytics.engine=main.engine=eng
    yield TestClient(main.app)
    db.engine,analytics.engine,main.engine=old_db,old_a,old_m;eng.dispose()
def test_health(client):assert client.get('/api/health').json()['status']=='ok'
def test_real_facility_identity(client):
    h=client.get('/api/hospitals').json();assert next(x for x in h if x['ccn']=='050133')['city']=='MARYSVILLE'
def test_api_fact_reconciles_to_source(client):
    r=client.get('/api/performance?ccn=050133&measure_id=READM_30_HF').json()['rows'][0]
    source=client.get('/api/record/'+r['id']).json();payload=json.loads(source['payload']);assert r['value']==float(payload['Score']);assert source['source_row']>1

def test_record_catalog_uses_the_same_adjustment_guidance(client):
    r=client.get('/api/performance?ccn=050133&measure_id=H_HSP_RATING_9_10').json()['rows'][0]
    source=client.get('/api/record/'+r['id']).json()
    catalog=next(m for m in client.get('/api/measures').json() if m['measure_id']==r['measure_id'])
    assert source['definition']==catalog['definition']
    assert 'not raw response proportions' in source['adjustment']

def test_opportunities_uses_bounded_queries_and_correct_references(client):
    from sqlalchemy import event
    statements=[]
    def observed(conn,cursor,statement,parameters,context,executemany):statements.append(statement)
    event.listen(main.engine,'before_cursor_execute',observed)
    try:result=client.get('/api/opportunities?ccn=050133').json()
    finally:event.remove(main.engine,'before_cursor_execute',observed)
    assert len(result)==48 and len(statements)<=5
    hf=next(r for r in result if r['measure_id']=='READM_30_HF')
    assert hf['national']==21.3 and hf['gap']['absolute']==pytest.approx(.7)

def test_official_vs_independent_benchmark(client):
    r=client.get('/api/benchmark?measure_id=READM_30_HF').json();v=[x['value'] for x in r['rows'] if x['value'] is not None]
    assert r['statistics']['mean']==pytest.approx(sum(v)/len(v));assert all(x['period_id']==r['period_id'] for x in r['official']);assert 'Not a CMS benchmark' in r['method']
def test_no_invented_history(client):assert client.get('/api/history?ccn=050133&measure_id=READM_30_HF').json()['period_change'] is None
def test_pagination_limits(client):assert client.get('/api/performance?limit=1000001').status_code==422
def test_executive_cannot_write(client):assert client.post('/api/fhir/validate',json={},headers={'X-Demo-Role':'executive'}).status_code==403
def test_audit_is_admin_only(client):
    assert client.get('/api/audit').status_code==403;assert client.get('/api/audit',headers={'X-Demo-Role':'administrator'}).status_code==200
def test_qi_persistence_and_baseline(client):
    r=client.get('/api/performance?ccn=050133&measure_id=READM_30_HF').json()['rows'][0]
    body={'title':'Investigate care transition documentation','ccn':'050133','measure_id':r['measure_id'],'period_id':r['period_id'],'target':r['value']-.5,'hypothesis':'Review whether follow-up processes warrant a prospective test.','actions':[{'text':'Review measure definition','done':False}],'cycles':[{'plan':'Audit aggregate process documentation'}]}
    result=client.post('/api/initiatives',json=body);assert result.status_code==201;created=result.json();assert created['baseline']==r['value']
    body['status']='studying';assert client.patch('/api/initiatives/'+created['id'],json=body).status_code==200
    assert any(x['id']==created['id'] and x['status']=='studying' for x in client.get('/api/initiatives').json())
    body['target']=1000;assert client.post('/api/initiatives',json=body).status_code==422

def test_issue_disposition_preserves_raw(client):
    q=client.get('/api/quality?severity=error&limit=1').json()['rows'][0];before=client.get('/api/quality/'+q['id']).json()
    assert client.patch('/api/quality/'+q['id'],json={'status':'acknowledged','resolution':'Identity reconciliation pending CMS reference review.'}).status_code==200
    after=client.get('/api/quality/'+q['id']).json();assert before['payload']==after['payload'];assert after['status']=='acknowledged'
@pytest.mark.parametrize('kind',['executive','benchmark','experience','quality','initiative'])
def test_reports_are_valid_pdf(client,kind):
    from pypdf import PdfReader
    r=client.get('/api/reports/'+kind+'?ccn=050133');assert r.status_code==200
    reader=PdfReader(io.BytesIO(r.content));assert len(reader.pages)>0;assert 'CMS' in reader.pages[-1].extract_text()

def test_csv_and_excel_exports(client):
    import csv
    from openpyxl import load_workbook
    c=client.get('/api/export?format=csv&ccn=050133').content.decode('utf-8-sig');records=list(csv.DictReader(io.StringIO(c)));assert all(x['ccn']=='050133' for x in records)
    x=client.get('/api/export?format=xlsx&ccn=050133');w=load_workbook(io.BytesIO(x.content));assert w['Hospital performance'].max_row==len(records)+1

def test_csv_formula_injection():assert safe_csv('=HYPERLINK("bad")').startswith("'") and safe_csv(-5)==-5

def test_foreign_key_enforcement(client):
    with pytest.raises(IntegrityError):
        with main.engine.begin() as c:c.execute(text("INSERT INTO quality_initiative(id,ccn) VALUES('invalid','BAD999')"))

def test_report_schedule(client):
    b={'report_type':'quality','cadence':'monthly','recipient_roles':['executive'],'next_due':'2027-01-01'}
    assert client.post('/api/schedules',json=b).status_code==403
    assert client.post('/api/schedules',json=b,headers={'X-Demo-Role':'administrator'}).status_code==201

def test_non_demo_requires_bearer(client,monkeypatch):
    monkeypatch.setenv('DEMO_MODE','false');monkeypatch.setenv('ROLE_TOKENS_JSON',json.dumps({'analyst':'x'*32}))
    assert client.get('/api/measures').status_code==401
    assert client.get('/api/measures',headers={'Authorization':'Bearer '+'x'*32}).status_code==200

def test_invalid_auth_configuration_fails_closed(client,monkeypatch):
    monkeypatch.setenv('DEMO_MODE','false');monkeypatch.setenv('ROLE_TOKENS_JSON','[]')
    assert client.get('/api/measures').status_code==503

def test_report_identity_is_validated(client):
    assert client.get('/api/reports/executive?ccn=bad').status_code==422
    assert client.get('/api/reports/executive?ccn=ZZZZZZ').status_code==404

def test_action_calendar_date_is_validated():
    from pydantic import ValidationError
    with pytest.raises(ValidationError):main.Action(text='Review source',due_date='2026-02-30')

def test_export_reads_every_page(monkeypatch):
    import backend.reports as reports
    calls=[]
    def paged(**kwargs):
        calls.append(kwargs['offset'])
        return {'total':2,'rows':[{'ccn':'050133' if kwargs['offset']==0 else '050335'}]}
    monkeypatch.setattr(reports,'performance',paged)
    content,_=reports.export_data('csv')
    assert calls==[0,1] and b'050133' in content and b'050335' in content

def test_public_initiative_sample_omits_local_records(monkeypatch):
    from backend import reports
    from pypdf import PdfReader
    query=reports.rows
    def guard(sql,*args):
        assert 'quality_initiative' not in sql
        return query(sql,*args)
    monkeypatch.setattr(reports,'rows',guard)
    pdf=reports.pdf_report('initiative','050133',public_sample=True)
    assert '0 locally recorded' in PdfReader(io.BytesIO(pdf)).pages[0].extract_text()


def test_experience_report_uses_only_survey_rows():
    from backend.reports import pdf_report
    from backend.analytics import performance
    from pypdf import PdfReader
    rows=performance(ccn='050133',category='Patient experience')['rows']
    numeric=sum(row['value'] is not None for row in rows)
    pdf=pdf_report('experience','050133')
    assert f'{numeric} of {len(rows)} supported' in PdfReader(io.BytesIO(pdf)).pages[0].extract_text()
