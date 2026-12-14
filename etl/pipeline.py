"""Raw -> staging -> validated -> SQL analytics. Snapshot loads are atomic and idempotent."""
import csv, hashlib, json, math, re, time, uuid
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import select, insert, text
from backend.db import ROOT,engine,metadata,hospital,profile,measure,period,snapshot,fact,benchmark,quality,run
from etl.registry import semantics,DOC
from etl.contracts import preflight

def digest(*items):return hashlib.sha256('|'.join(str(x) for x in items).encode()).hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()
def parse_value(raw):
    s=str('' if raw is None else raw).strip()
    states={'':'missing','Not Available':'unavailable','Not Applicable':'not_applicable','N/A':'unavailable','Too Few to Report':'suppressed','--':'unavailable'}
    if s in states:return None,states[s]
    if re.search(r'too few|suppress',s,re.I):return None,'suppressed'
    try:
        n=float(s.replace(',','').rstrip('%'))
        if not math.isfinite(n):return None,'invalid'
        return n,'available'
    except ValueError:return None,'invalid'
def date(s):
    if not s:return None
    for fmt in ['%m/%d/%Y','%Y-%m-%d']:
        try:return datetime.strptime(s,fmt).date().isoformat()
        except ValueError:pass
    raise ValueError('Invalid reporting date: '+s)
def validate(value,status,sem,start,end,ccn,known):
    errors=[]
    if ccn not in known:errors.append(('foreign_key','Facility CCN not found in current general information'))
    if not re.fullmatch(r'[A-Z0-9]{6}',ccn):errors.append(('identifier','CCN must preserve six source characters'))
    return errors+validate_value(value,status,sem,start,end)

def validate_value(value,status,sem,start,end):
    errors=[]
    if status=='invalid':errors.append(('numeric_type','Unrecognized numeric value'))
    if value is not None and ((sem['minimum'] is not None and value<sem['minimum']) or (sem['maximum'] is not None and value>sem['maximum'])):errors.append(('measure_range','Value outside registered measure range'))
    if start and end and start>end:errors.append(('period_order','Reporting start is later than end'))
    return errors

def main():
    start=time.perf_counter();metadata.create_all(engine)
    manifests=json.loads((ROOT/'data/processed/manifest.json').read_text());sources={m['id']:m for m in manifests}
    preflight(ROOT, manifests)
    footnotes={}
    with (ROOT/sources['y9us-9xdf']['path']).open(encoding='utf-8-sig') as f:
        footnotes={r['Footnote']:r['Footnote Text'] for r in csv.DictReader(f)}
    with (ROOT/'etl/facility_crosswalk.csv').open() as f:cross={r['ccn']:r for r in csv.DictReader(f)}
    stats={'source_rows':sum(m['rows'] for m in manifests),'datasets':len(manifests),'loaded_facts':0,'loaded_benchmarks':0,'quarantined':0,'skipped_snapshots':0,'unsupported_rows':0,'rules':['schema_columns','checksum','foreign_key','identifier','numeric_type','measure_range','period_order','duplicate','unavailable_value','schema_change','source_freshness']}
    with engine.begin() as conn:
        known=set();registered={r[0] for r in conn.execute(select(hospital.c.ccn))}; mids={r[0] for r in conn.execute(select(measure.c.measure_id))};pids={r[0] for r in conn.execute(select(period.c.period_id))}
        existing={r[0] for r in conn.execute(select(snapshot.c.snapshot_id))}
        m=sources['xubh-q36u']
        with (ROOT/m['path']).open(encoding='utf-8-sig') as f:
            hs=[]
            for r in csv.DictReader(f):
                c=r['Facility ID'];x=cross.get(c,{})
                if not re.fullmatch(r'[A-Z0-9]{6}',c) or c in known:
                    raise ValueError('Invalid or duplicate directory identifier')
                known.add(c)
                if c not in registered:
                    hs.append({'ccn':c,'name':r['Facility Name'],'state':r['State'],'city':r['City/Town'],'address':r['Address'],'hospital_type':r['Hospital Type'],'system':x.get('system','Other / unverified'),'system_evidence':x.get('evidence',''),'overall_rating':parse_value(r['Hospital overall rating'])[0]})
            if hs:conn.execute(insert(hospital),hs)
        for m in manifests:
            sid=digest(m['id'],m['sha256'])
            if sid in existing:stats['skipped_snapshots']+=1;continue
            p=ROOT/m['path']
            if hashlib.sha256(p.read_bytes()).hexdigest()!=m['sha256']:raise ValueError('Checksum mismatch: '+str(p))
            previous=conn.execute(select(snapshot.c.columns_json).where(snapshot.c.dataset_id==m['id']).order_by(snapshot.c.retrieved_at.desc())).first()
            conn.execute(insert(snapshot),{'snapshot_id':sid,'dataset_id':m['id'],'title':m['title'],'url':m['url'],'landing_page':m['landing_page'],'retrieved_at':m['retrieved_at'],'released':m.get('released'),'sha256':m['sha256'],'rows':m['rows'],'columns_json':json.dumps(m['columns']),'path':m['path']})
            issues=[];facts=[];benchmarks=[];seen=set()
            def issue(line,r,rule,message,severity='error'):
                issues.append({'id':digest(sid,line,rule),'snapshot_id':sid,'source_row':line,'ccn':r.get('Facility ID'),'measure_id':r.get('Measure ID',r.get('HCAHPS Measure ID',r.get('Measure Name'))),'rule':rule,'severity':severity,'message':message,'payload':json.dumps(r),'status':'open','resolution':''})
            if previous and json.loads(previous[0])!=m['columns']:issue(0,{},'schema_change','Source columns changed; inspect adapter compatibility','warning')
            if m.get('released') and (datetime.now(timezone.utc).date()-datetime.fromisoformat(m['released']).date()).days>180:issue(0,{},'source_freshness','Release older than 180 days; annual program cadence may be expected','warning')
            if m['id'] in ['xubh-q36u','y9us-9xdf','4j6d-yzce']:
                if issues:conn.execute(insert(quality),issues)
                continue
            with p.open(encoding='utf-8-sig',newline='') as f:
                reader=csv.DictReader(f)
                required=['Facility ID'] if any(v in m['title'] for v in [' - Hospital','Program','Total Performance']) else []
                if any(k not in reader.fieldnames for k in required):raise ValueError('Required schema fields absent: '+m['id'])
                for line,r in enumerate(reader,2):
                    mid=r.get('Measure ID',r.get('HCAHPS Measure ID',r.get('Measure Name','')))
                    raw=r.get('Score',r.get('National Rate',r.get('HCAHPS Answer Percent',r.get('Excess Readmission Ratio',''))))
                    name=r.get('Measure Name',r.get('HCAHPS Question',mid))
                    ps=r.get('Start Date');pe=r.get('End Date');pid=None
                    ft=r.get('Footnote',r.get('HCAHPS Answer Percent Footnote',''))
                    if m['id']=='ypbt-wvdk':mid='HVBP_TPS';raw=r['Total Performance Score'];name='Hospital Value-Based Purchasing Total Performance Score';pid='FY'+r['Fiscal Year']
                    if m['id']=='yq43-i98g':mid='HAC_TOTAL';raw=r['Total HAC Score'];name='Hospital-Acquired Condition Reduction Program Total HAC Score';pid='FY'+r['Fiscal Year'];ft=r.get('Total HAC Score Footnote','')
                    sem=semantics(mid)
                    if not sem:stats['unsupported_rows']+=1;continue
                    # State complications/readmissions files report category counts, not a state rate.
                    if not any(k in r for k in ['Score','National Rate','HCAHPS Answer Percent','Excess Readmission Ratio','Total Performance Score','Total HAC Score']):stats['unsupported_rows']+=1;continue
                    try:a,b=date(ps),date(pe)
                    except ValueError as e:issue(line,r,'period_order',str(e));stats['quarantined']+=1;continue
                    if pid and not re.fullmatch(r'FY[0-9]{4}',pid):
                        issue(line,r,'period_order','Invalid fiscal year');stats['quarantined']+=1;continue
                    if not pid and (not a or not b):issue(line,r,'period_order','Missing observation period');stats['quarantined']+=1;continue
                    pid=pid or a+'_'+b
                    if mid not in mids:
                        definition=name+'. Published CMS aggregate; full specifications and exclusions are in the linked source documentation. '+('Percent of favorable responses for this exact response category; do not combine with star or linear mean scores.' if sem['category']=='Patient experience' else 'CMS risk adjustment is retained where applicable; no local re-estimation.')
                        conn.execute(insert(measure),dict(measure_id=mid,name=name,definition=definition,methodology_url=DOC,**sem));mids.add(mid)
                    if pid not in pids:
                        conn.execute(insert(period),{'period_id':pid,'start_date':a,'end_date':b,'label':f'{a} to {b}' if a else pid+' program score (component periods differ)'});pids.add(pid)
                    val,status=parse_value(raw)
                    if status=='unavailable' and '1' in re.split(r'[,; ]+',ft):status='suppressed'
                    facility_row='Facility ID' in r
                    c=r.get('Facility ID') or ''
                    geo=r.get('State','US')
                    if not facility_row and not re.fullmatch(r'[A-Z]{2}',geo or ''):
                        issue(line,r,'identifier','Missing or invalid geography');stats['quarantined']+=1;continue
                    key=(c if facility_row else geo,mid,pid)
                    if key in seen:issue(line,r,'duplicate','Repeated facility/geography-measure-period within snapshot');stats['quarantined']+=1;continue
                    seen.add(key)
                    errors=validate(val,status,sem,a,b,c,known) if facility_row else validate_value(val,status,sem,a,b)
                    if errors:
                        for rule,msg in errors:issue(line,r,rule,msg)
                        stats['quarantined']+=1;continue
                    if c:
                        if val is None:issue(line,r,'unavailable_value',f'CMS value is {status}; retained as null, never zero','info')
                        facts.append({'id':digest(sid,*key),'ccn':c,'measure_id':mid,'period_id':pid,'snapshot_id':sid,'value':val,'raw_value':raw,'value_status':status,'footnote':ft,'footnote_text':'; '.join(footnotes.get(x,x) for x in re.split(r'[,; ]+',ft) if x),'comparison':r.get('Compared to National',''),'denominator':r.get('Denominator',r.get('Sample',r.get('Number of Discharges',r.get('Number of Completed Surveys','')))),'lower_estimate':r.get('Lower Estimate',''),'higher_estimate':r.get('Higher Estimate',''),'source_row':line,'payload':json.dumps(r)})
                    else:benchmarks.append({'id':digest(sid,*key),'measure_id':mid,'period_id':pid,'geography':r.get('State','US'),'value':val,'raw_value':raw,'method':'Official CMS published benchmark','snapshot_id':sid,'footnote':ft,'source_row':line})
            if facts:conn.execute(insert(fact),facts)
            if benchmarks:conn.execute(insert(benchmark),benchmarks)
            if issues:conn.execute(insert(quality),issues)
            stats['loaded_facts']+=len(facts);stats['loaded_benchmarks']+=len(benchmarks)
            print(m['id'],len(facts),len(benchmarks),len(issues),flush=True)
        # Additive, source-versioned profile backfill also works for a v1 database.
        directory=sources['xubh-q36u'];directory_id=digest(directory['id'],directory['sha256'])
        profiled=set(conn.execute(select(profile.c.ccn).where(profile.c.snapshot_id==directory_id)).scalars())
        with (ROOT/directory['path']).open(encoding='utf-8-sig',newline='') as stream:
            profiles=[]
            for line,r in enumerate(csv.DictReader(stream),2):
                if r['Facility ID'] not in profiled:
                    profiles.append({'ccn':r['Facility ID'],'snapshot_id':directory_id,'name':r['Facility Name'],'state':r['State'],'city':r['City/Town'],'hospital_type':r['Hospital Type'],'ownership':r['Hospital Ownership'],'emergency_services':r['Emergency Services'],'county':r['County/Parish'],'birthing_friendly':r['Meets criteria for birthing friendly designation'],'source_row':line})
            if profiles:conn.execute(insert(profile),profiles)
        sql=(ROOT/'sql/analytics.sql').read_text()
        for statement in sql.split(';'):
            statement=statement.strip()
            if not statement:continue
            if conn.dialect.name=='postgresql':
                # Preserve dependent dbt/user views. Existing column order is stable;
                # new profile attributes are appended by this additive migration.
                if statement.startswith('DROP VIEW'):continue
                statement=statement.replace('CREATE VIEW','CREATE OR REPLACE VIEW',1)
            conn.execute(text(statement))
        for label,table in [('total_facts','fact_hospital_performance'),('facilities','dim_hospital'),('measures','dim_measure'),('quality_findings','fact_data_quality')]:stats[label]=conn.execute(text('SELECT COUNT(*) FROM '+table)).scalar()
        stats['duration_seconds']=round(time.perf_counter()-start,3)
        conn.execute(insert(run),{'id':str(uuid.uuid4()),'timestamp':utc(),'duration_seconds':stats['duration_seconds'],'summary_json':json.dumps(stats)})
    (ROOT/'data/processed/validation-summary.json').write_text(json.dumps(stats,indent=2));print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
