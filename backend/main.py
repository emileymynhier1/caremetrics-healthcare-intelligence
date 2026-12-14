import csv, io, json, os, uuid
from datetime import datetime, timezone, date
from typing import Optional, Literal
from fastapi import FastAPI, HTTPException, Header, Depends, Query
from fastapi.responses import Response, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict, field_validator
from sqlalchemy import insert, update, select, text
from backend.db import engine, init_db, initiative, quality, audit, report_schedule
from backend.analytics import rows, one, performance, comparison, history
from backend.fhir_demo import SAMPLE,validate_bundle

app=FastAPI(title='CareMetrics',version='2.0.3',description='Independent CMS aggregate-data analytics and isolated synthetic interoperability demonstration. No clinical deployment claims.')
app.add_middleware(CORSMiddleware,allow_origins=['http://127.0.0.1:5173','http://localhost:5173'],allow_methods=['GET','POST','PATCH'],allow_headers=['Content-Type','X-Demo-Role','Authorization'])
ROLES=['executive','analyst','quality_manager','administrator']
def now():return datetime.now(timezone.utc).isoformat()
def role(x_demo_role: str=Header('analyst'),authorization: Optional[str]=Header(None)):
    if os.getenv('DEMO_MODE','true').lower()=='true':
        if x_demo_role not in ROLES:raise HTTPException(401,'Unknown demonstration role')
        return x_demo_role
    try:
        tokens=json.loads(os.getenv('ROLE_TOKENS_JSON') or '{}')
        if not isinstance(tokens,dict):raise ValueError('Invalid token configuration')
    except (ValueError,TypeError):raise HTTPException(503,'Authentication configuration unavailable')
    if not authorization or not authorization.startswith('Bearer '):raise HTTPException(401,'Authentication required')
    import hmac
    for name,token in tokens.items():
        if name in ROLES and isinstance(token,str) and len(token)>=32 and hmac.compare_digest(authorization[7:].encode(),token.encode()):return name
    raise HTTPException(401,'Invalid credentials')
def require_write(who):
    if who not in ['analyst','quality_manager','administrator']:raise HTTPException(403,'Read-only demonstration role')
def log(conn,who,action,object_id,detail=''):
    conn.execute(insert(audit),{'id':str(uuid.uuid4()),'timestamp':now(),'role':who,'action':action,'object_id':object_id,'detail':detail})
init_db()
@app.get('/api/health')
def health():return {'status':'ok','database':engine.dialect.name,'demo_mode':os.getenv('DEMO_MODE','true').lower()=='true'}
@app.get('/api/hospitals')
def hospitals(state:Optional[str]='CA',who=Depends(role)):
    return rows('SELECT * FROM current_hospital'+(' WHERE state=:s' if state else '')+' ORDER BY name',{'s':state})
@app.get('/api/measures')
def measures(who=Depends(role)):
    from etl.measure_catalog import catalog_entry
    return [catalog_entry(m) for m in rows('SELECT * FROM dim_measure ORDER BY category,name')]
@app.get('/api/periods')
def periods(who=Depends(role)):return rows('SELECT * FROM dim_reporting_period ORDER BY end_date DESC,period_id DESC')
@app.get('/api/performance')
def get_performance(ccn:Optional[str]=None,state:Optional[str]=None,category:Optional[str]=None,measure_id:Optional[str]=None,period_id:Optional[str]=None,system:Optional[str]=None,limit:int=Query(1000,ge=1,le=10000),offset:int=Query(0,ge=0),who=Depends(role)):
    return performance(ccn,state,category,measure_id,period_id,system,limit,offset)
@app.get('/api/overview')
def overview(ccn:str='050133',who=Depends(role)):
    data=performance(ccn=ccn)['rows'];numeric=[r for r in data if r['value'] is not None]
    cats={}
    for r in data:
        v=cats.setdefault(r['category'],{'category':r['category'],'total':0,'available':0});v['total']+=1;v['available']+=r['value'] is not None
    return {'total':len(data),'available':len(numeric),'coverage_percent':100*len(numeric)/len(data) if data else None,'categories':list(cats.values()),'snapshots':rows('SELECT dataset_id,title,released,retrieved_at,rows FROM source_snapshot ORDER BY title'),'scope':'Coverage is numeric results / supported measure rows for this facility, not all CMS eligibility requirements.'}
@app.get('/api/benchmark')
def benchmark_api(measure_id:str,period_id:Optional[str]=None,state:Optional[str]='CA',system:Optional[str]=None,ccns:Optional[str]=None,who=Depends(role)):
    return comparison(measure_id,period_id,state,system,ccns.split(',') if ccns else None)
@app.get('/api/history')
def get_history(ccn:str,measure_id:str,who=Depends(role)):return history(ccn,measure_id)
@app.get('/api/record/{record_id}')
def record(record_id:str,who=Depends(role)):
    found=rows('SELECT f.*,s.url,s.landing_page,s.sha256,s.retrieved_at,m.definition,m.methodology_url FROM fact_hospital_performance f JOIN source_snapshot s ON s.snapshot_id=f.snapshot_id JOIN dim_measure m ON m.measure_id=f.measure_id WHERE f.id=:id',{'id':record_id})
    if not found:raise HTTPException(404,'Record not found')
    from etl.measure_catalog import catalog_entry
    metadata=catalog_entry(one('SELECT * FROM dim_measure WHERE measure_id=:m',{'m':found[0]['measure_id']}))
    return {**found[0],**metadata}
@app.get('/api/quality')
def quality_list(severity:Optional[str]=None,rule:Optional[str]=None,status:Optional[str]=None,ccn:Optional[str]=None,limit:int=Query(100,ge=1,le=1000),offset:int=Query(0,ge=0),who=Depends(role)):
    clauses=[];p={'limit':limit,'offset':offset}
    for key,val in [('severity',severity),('rule',rule),('status',status),('ccn',ccn)]:
        if val:clauses.append(key+'=:'+key);p[key]=val
    wh=' WHERE '+' AND '.join(clauses) if clauses else ''
    return {'total':one('SELECT COUNT(*) n FROM fact_data_quality'+wh,p)['n'],'summary':rows('SELECT rule,severity,COUNT(*) n FROM fact_data_quality GROUP BY rule,severity ORDER BY severity,rule'),'rows':rows('SELECT id,snapshot_id,source_row,ccn,measure_id,rule,severity,message,status,resolution FROM fact_data_quality'+wh+' ORDER BY CASE severity WHEN \'error\' THEN 0 WHEN \'warning\' THEN 1 ELSE 2 END,id LIMIT :limit OFFSET :offset',p)}
@app.get('/api/quality/{issue_id}')
def quality_record(issue_id:str,who=Depends(role)):
    r=rows('SELECT q.*,s.url,s.sha256,s.title FROM fact_data_quality q JOIN source_snapshot s ON q.snapshot_id=s.snapshot_id WHERE q.id=:id',{'id':issue_id})
    if not r:raise HTTPException(404,'Issue not found')
    return r[0]
class Disposition(BaseModel):
    status:Literal['open','acknowledged','resolved']
    resolution:str=Field(min_length=5,max_length=2000)
@app.patch('/api/quality/{issue_id}')
def resolve(issue_id:str,body:Disposition,who=Depends(role)):
    require_write(who)
    with engine.begin() as c:
        result=c.execute(update(quality).where(quality.c.id==issue_id).values(**body.model_dump()))
        if not result.rowcount:raise HTTPException(404,'Issue not found')
        log(c,who,'quality.disposition',issue_id,body.resolution)
    return {'id':issue_id,**body.model_dump()}
class Action(BaseModel):
    text:str=Field(min_length=3,max_length=500)
    due_date:Optional[str]=Field(None,pattern=r'^\d{4}-\d{2}-\d{2}$')
    done:bool=False
    @field_validator('due_date')
    @classmethod
    def valid_date(cls,value):
        if value is not None:date.fromisoformat(value)
        return value
class Cycle(BaseModel):
    plan:str=Field(min_length=3,max_length=2000)
    do:str=Field(default='',max_length=2000)
    study:str=Field(default='',max_length=2000)
    act:str=Field(default='',max_length=2000)
class Initiative(BaseModel):
    title:str=Field(min_length=5,max_length=200)
    ccn:str=Field(pattern=r'^[A-Z0-9]{6}$')
    measure_id:str=Field(max_length=100)
    period_id:str=Field(max_length=100)
    target:float=Field(allow_inf_nan=False)
    owner_role:Literal['analyst','quality_manager','administrator']='quality_manager'
    hypothesis:str=Field(min_length=10,max_length=3000)
    status:Literal['proposed','active','studying','closed']='proposed'
    actions:list[Action]=Field(default_factory=list,max_length=30)
    cycles:list[Cycle]=Field(default_factory=list,max_length=30)
def initiative_data(body):
    baseline=rows('SELECT value FROM analytics_performance WHERE ccn=:c AND measure_id=:m AND period_id=:p',{'c':body.ccn,'m':body.measure_id,'p':body.period_id})
    if not baseline or baseline[0]['value'] is None:raise HTTPException(422,'A published numeric baseline is required')
    m=one('SELECT minimum,maximum,direction FROM dim_measure WHERE measure_id=:m',{'m':body.measure_id})
    if (m['minimum'] is not None and body.target<m['minimum']) or (m['maximum'] is not None and body.target>m['maximum']):raise HTTPException(422,'Target is outside the measure range')
    if (m['direction']=='lower' and body.target>=baseline[0]['value']) or (m['direction']=='higher' and body.target<=baseline[0]['value']):raise HTTPException(422,'Proposed improvement target must follow the desirable direction')
    d=body.model_dump();d['actions_json']=json.dumps(d.pop('actions'));d['cycles_json']=json.dumps(d.pop('cycles'));d['baseline']=baseline[0]['value'];d['updated_at']=now();return d
@app.get('/api/initiatives')
def initiatives(who=Depends(role)):
    data=rows('SELECT * FROM quality_initiative ORDER BY created_at DESC')
    for r in data:r['actions']=json.loads(r.pop('actions_json'));r['cycles']=json.loads(r.pop('cycles_json'))
    return data
@app.post('/api/initiatives',status_code=201)
def create_initiative(body:Initiative,who=Depends(role)):
    require_write(who);d=initiative_data(body);d.update(id=str(uuid.uuid4()),created_at=now())
    with engine.begin() as c:c.execute(insert(initiative),d);log(c,who,'initiative.created',d['id'])
    return d
@app.patch('/api/initiatives/{initiative_id}')
def update_initiative(initiative_id:str,body:Initiative,who=Depends(role)):
    require_write(who);d=initiative_data(body)
    with engine.begin() as c:
        old=c.execute(select(initiative).where(initiative.c.id==initiative_id)).mappings().first()
        if not old:raise HTTPException(404,'Initiative not found')
        if any(old[k]!=d[k] for k in ['ccn','measure_id','period_id']):raise HTTPException(422,'Baseline identity is immutable; create a new initiative')
        c.execute(update(initiative).where(initiative.c.id==initiative_id).values(**d));log(c,who,'initiative.updated',initiative_id)
    return {'id':initiative_id,**d}
@app.get('/api/fhir/sample')
def fhir_sample(who=Depends(role)):return SAMPLE
@app.post('/api/fhir/validate')
def fhir_validate(body:dict,who=Depends(role)):
    require_write(who)
    if len(json.dumps(body))>100000:raise HTTPException(413,'Synthetic bundle exceeds demonstration limit')
    return validate_bundle(body)
@app.get('/api/audit')
def audit_log(who=Depends(role)):
    if who!='administrator':raise HTTPException(403,'Administrator role required')
    return rows('SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 200')

class InteropFixture(BaseModel):
    fixture:Literal['valid','invalid_unit','invalid_timestamp','conflicting_replay']='valid'

@app.post('/api/interop/run')
def run_interop(body:InteropFixture,who=Depends(role)):
    require_write(who)
    from backend.interop_demo import FIXTURES,process_message
    if body.fixture=='conflicting_replay':
        # This fixture models two deliveries even when it is the first run.
        baseline=process_message(FIXTURES['valid'])
        if not baseline['valid']:return baseline
    return process_message(FIXTURES[body.fixture])
@app.get('/api/lineage')
def lineage(who=Depends(role)):return rows('SELECT * FROM source_snapshot ORDER BY title,retrieved_at')
@app.get('/api/runs')
def runs(who=Depends(role)):return rows('SELECT * FROM pipeline_run ORDER BY timestamp DESC LIMIT 20')
@app.get('/api/reports/{kind}')
def report(kind:Literal['executive','benchmark','experience','quality','initiative'],ccn:str=Query('050133',pattern=r'^[A-Z0-9]{6}$'),who=Depends(role)):
    from backend.reports import pdf_report
    if not rows('SELECT ccn FROM dim_hospital WHERE ccn=:c',{'c':ccn}):raise HTTPException(404,'Hospital not found')
    data=pdf_report(kind,ccn)
    with engine.begin() as c:log(c,who,'report.generated',kind,ccn)
    return Response(data,media_type='application/pdf',headers={'Content-Disposition':f'attachment; filename="caremetrics-{kind}-{ccn}.pdf"'})
@app.get('/api/export')
def export(format:Literal['csv','xlsx']='csv',ccn:Optional[str]=None,state:Optional[str]='CA',measure_id:Optional[str]=None,who=Depends(role)):
    from backend.reports import export_data
    data,mime=export_data(format,ccn,state,measure_id)
    return Response(data,media_type=mime,headers={'Content-Disposition':f'attachment; filename="caremetrics-measures.{format}"'})
class Schedule(BaseModel):
    report_type:Literal['executive','benchmark','experience','quality','initiative']
    cadence:Literal['weekly','monthly']
    recipient_roles:list[Literal['executive','analyst','quality_manager','administrator']]=Field(min_length=1)
    next_due:str=Field(pattern=r'^\d{4}-\d{2}-\d{2}$')
@app.get('/api/schedules')
def schedules(who=Depends(role)):return rows('SELECT * FROM report_schedule ORDER BY next_due')
@app.post('/api/schedules',status_code=201)
def create_schedule(body:Schedule,who=Depends(role)):
    if who!='administrator':raise HTTPException(403,'Administrator role required')
    try:datetime.strptime(body.next_due,'%Y-%m-%d')
    except ValueError:raise HTTPException(422,'Invalid due date')
    d=body.model_dump();d.update(id=str(uuid.uuid4()),recipient_roles=','.join(body.recipient_roles),status='registered')
    with engine.begin() as c:c.execute(insert(report_schedule),d);log(c,who,'schedule.registered',d['id'])
    return d
@app.get('/api/opportunities')
def opportunities(ccn:str='050133',who=Depends(role)):
    from backend.analytics import gap
    data=performance(ccn=ccn)['rows']
    # Fetch the reference catalog once, rather than issuing one query per measure.
    refs=rows("""WITH ranked AS (
      SELECT b.measure_id,b.period_id,b.value,
        ROW_NUMBER() OVER (PARTITION BY b.measure_id,b.period_id
          ORDER BY s.retrieved_at DESC,s.snapshot_id DESC,b.id) AS rn
      FROM fact_benchmark b JOIN source_snapshot s ON b.snapshot_id=s.snapshot_id
      WHERE b.geography='US')
      SELECT measure_id,period_id,value FROM ranked WHERE rn=1""")
    reference={(r['measure_id'],r['period_id']):r['value'] for r in refs}
    for r in data:
        ref=reference.get((r['measure_id'],r['period_id']))
        r['national']=ref
        r['gap']=gap(r['value'],ref,r['direction'])
    return data
