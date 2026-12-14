"""Small synthetic raw distributions exercise real ingestion and transaction boundaries."""
import csv,hashlib,json
from datetime import datetime,timezone
import pytest
from sqlalchemy import text
import etl.pipeline as pipe
from backend.db import make_engine

@pytest.fixture
def staged(tmp_path,monkeypatch):
    (tmp_path/'data/processed').mkdir(parents=True);(tmp_path/'etl').mkdir()
    (tmp_path/'sql').mkdir()
    (tmp_path/'sql/analytics.sql').write_text((pipe.ROOT/'sql/analytics.sql').read_text())
    (tmp_path/'etl/facility_crosswalk.csv').write_text('ccn,system,evidence\n')
    inputs=[('xubh-q36u','Hospital General Information',[{'Facility ID':'050133','Facility Name':'Synthetic test facility','State':'CA','City/Town':'Test','Address':'Synthetic','Hospital Type':'Acute Care Hospitals','Hospital overall rating':'3'}]),('y9us-9xdf','Footnotes',[{'Footnote':'1','Footnote Text':'Too few cases'}])]
    base={'Facility ID':'050133','Measure ID':'MORT_30_HF','Measure Name':'Synthetic test measure row','Score':'10','Start Date':'01/01/2025','End Date':'12/31/2025'}
    inputs.append(('ynj2-r877','Complications and Deaths - Hospital',[base,{**base,'Score':'11'},{**base,'Measure ID':'MORT_30_AMI','Score':'200'},{**base,'Facility ID':'009999','Score':'12'}]))
    inputs[0][2][0].update({'Hospital Ownership':'Synthetic test ownership','Emergency Services':'Yes','County/Parish':'Synthetic county','Meets criteria for birthing friendly designation':''})
    manifest=[]
    for id,title,records in inputs:
        path=tmp_path/(id+'.csv')
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
        manifest.append({'id':id,'title':title,'path':path.name,'url':'https://example.org/synthetic-test.csv','landing_page':'https://example.org','sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'rows':len(records),'columns':list(records[0]),'released':datetime.now(timezone.utc).date().isoformat(),'retrieved_at':datetime.now(timezone.utc).isoformat()})
    (tmp_path/'data/processed/manifest.json').write_text(json.dumps(manifest))
    eng=make_engine('sqlite:///'+str(tmp_path/'test.db'));monkeypatch.setattr(pipe,'ROOT',tmp_path);monkeypatch.setattr(pipe,'engine',eng)
    yield tmp_path,eng,manifest
    eng.dispose()

def test_real_pipeline_quarantines_duplicate_range_and_unknown_id(staged):
    root,eng,_=staged;pipe.main()
    with eng.connect() as c:
        assert c.execute(text('SELECT COUNT(*) FROM fact_hospital_performance')).scalar()==1
        rules=set(c.execute(text("SELECT rule FROM fact_data_quality WHERE severity='error'")).scalars())
        assert rules=={'duplicate','measure_range','foreign_key'}
    pipe.main()
    with eng.connect() as c:assert c.execute(text('SELECT COUNT(*) FROM fact_hospital_performance')).scalar()==1

def test_checksum_failure_rolls_back_directory_and_facts(staged):
    root,eng,_=staged;path=root/'ynj2-r877.csv';path.write_bytes(path.read_bytes()+b'\n')
    with pytest.raises(ValueError,match='Checksum mismatch'):pipe.main()
    with eng.connect() as c:
        assert c.execute(text('SELECT COUNT(*) FROM fact_hospital_performance')).scalar()==0
        assert c.execute(text('SELECT COUNT(*) FROM dim_hospital')).scalar()==0

def test_schema_failure_is_atomic(staged):
    root,eng,manifest=staged;path=root/'ynj2-r877.csv';path.write_text('Measure ID,Score\nMORT_30_HF,10\n')
    manifest[-1].update(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),columns=['Measure ID','Score']);(root/'data/processed/manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='Required schema fields'):pipe.main()
    with eng.connect() as c:assert c.execute(text('SELECT COUNT(*) FROM source_snapshot')).scalar()==0

def test_repeated_load_rechecks_directory_checksum(staged):
    root,eng,_=staged;pipe.main()
    path=root/'xubh-q36u.csv'
    path.write_text(path.read_text().replace('050133','009999'))
    with pytest.raises(ValueError,match='Checksum mismatch'):pipe.main()
    with eng.connect() as c:
        assert c.execute(text("SELECT COUNT(*) FROM dim_hospital WHERE ccn='009999'")).scalar()==0
        assert c.execute(text('SELECT COUNT(*) FROM fact_hospital_performance')).scalar()==1

@pytest.mark.parametrize('column',['Score','Measure ID','Start Date'])
def test_missing_adapter_fields_fail_before_load(staged,column):
    root,eng,manifest=staged;path=root/'ynj2-r877.csv'
    with path.open() as f:records=list(csv.DictReader(f))
    fields=[k for k in records[0] if k!=column]
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(records)
    manifest[-1].update(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),columns=fields)
    (root/'data/processed/manifest.json').write_text(json.dumps(manifest))
    with pytest.raises(ValueError,match='Required schema fields'):pipe.main()
    with eng.connect() as c:assert c.execute(text('SELECT COUNT(*) FROM dim_hospital')).scalar()==0

def test_blank_facility_never_becomes_national_reference(staged):
    root,eng,manifest=staged
    path=root/'ynj2-r877.csv'
    path.write_text(path.read_text().replace('050133,',','))
    manifest[-1]['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    (root/'data/processed/manifest.json').write_text(json.dumps(manifest))
    pipe.main()
    with eng.connect() as c:
        assert c.scalar(text('SELECT COUNT(*) FROM fact_benchmark'))==0
        assert c.scalar(text("SELECT COUNT(*) FROM fact_data_quality WHERE rule='identifier'"))>0


def test_row_count_and_configured_set_fail_closed(staged):
    root,_,manifest=staged
    manifest[-1]['rows']+=1
    with pytest.raises(ValueError,match='row count'):pipe.preflight(root,manifest)
    manifest[-1]['rows']-=1
    (root/'etl/sources.json').write_text(json.dumps([{'identifier':m['id']} for m in manifest]))
    with pytest.raises(ValueError,match='Incomplete'):pipe.preflight(root,manifest[:-1])


def test_refresh_stages_changed_period_without_touching_active_inputs(staged,monkeypatch):
    from etl import download
    root,_,manifest=staged
    monkeypatch.setattr(download,'ROOT',root)
    catalog=[]
    files={}
    for m in manifest:
        key=m['id']
        url=f'https://data.cms.gov/{key}.csv'
        files[url]=(root/m['path']).read_bytes().replace(b'12/31/2025',b'12/31/2026')
        catalog.append({'identifier':key,'title':m['title'],'landingPage':m['landing_page'],
                        'distribution':[{'mediaType':'text/csv','downloadURL':url}]})
    (root/'provenance').mkdir()
    (root/'provenance/manifest.json').write_text(json.dumps(manifest))
    (root/'etl/sources.json').write_text(json.dumps(catalog))
    files[download.CATALOG]=json.dumps(catalog).encode()
    monkeypatch.setattr(download,'get',files.__getitem__)
    before={p:p.read_bytes() for p in root.rglob('*.json')}
    candidate=download.main(refresh=True)
    assert '12/31/2026' in (candidate/'changes.json').read_text()
    assert (candidate/'data/processed/manifest.json').exists()
    assert all(p.read_bytes()==data for p,data in before.items())
