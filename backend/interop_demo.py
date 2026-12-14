"""Bounded synthetic ORU^R01 extraction into FHIR R4 resources and isolated SQLite.

This is a documented teaching subset, not an HL7 engine, FHIR server or clinical system.
The API accepts only named bundled fixtures. It cannot submit arbitrary patient data.
"""
import hashlib
import json
import math
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from backend.db import ROOT
from backend.fhir_demo import validate_bundle

NAMESPACE='https://example.org/caremetrics/synthetic-identifiers'
DATABASE=ROOT/'data/processed/synthetic-interop.db'


def segment(name, fields):
    values=['']*(max(fields)+1);values[0]=name
    for index,value in fields.items():values[index]=value
    return '|'.join(values)


VALID='\r'.join([
    'MSH|^~\\&|CAREMetrics|SYNTHETIC|DEMO|SYNTHETIC|20260101120000+0000||ORU^R01|synthetic-message-001|T|2.5.1',
    segment('PID',{3:'synthetic-person-001^^^CAREMetrics-SYNTHETIC^MR'}),
    segment('PV1',{2:'I',19:'synthetic-visit-001'}),
    segment('OBR',{1:'1',4:'SYNTHETIC^Synthetic observation request^L'}),
    segment('OBX',{1:'1',2:'NM',3:'8310-5^Body temperature^LN',5:'37.0',6:'Cel^degree Celsius^UCUM',11:'F',14:'20260101120000+0000'}),
])+'\r'
FIXTURES={'valid':VALID,'invalid_unit':VALID.replace('Cel^degree Celsius^UCUM','mg/dL^mass concentration^UCUM'),
          'invalid_timestamp':VALID.replace('20260101120000+0000','20260230120000+0000'),
          'conflicting_replay':VALID.replace('|37.0|','|38.0|')}


def _synthetic(value):
    if len(value)>64 or not re.fullmatch(r'synthetic-[A-Za-z0-9.-]+',value):raise ValueError('Only explicit synthetic identifiers are supported')
    return value


def transform(raw):
    if not isinstance(raw,str) or len(raw.encode())>20000:raise ValueError('Message exceeds the bounded fixture size')
    segments=[line.split('|') for line in raw.replace('\r\n','\r').replace('\n','\r').split('\r') if line]
    if [s[0] for s in segments]!=['MSH','PID','PV1','OBR','OBX']:raise ValueError('Expected exactly MSH, PID, PV1, OBR and one OBX')
    msh,pid,pv1,obr,obx=segments
    def get(s,n):return s[n] if len(s)>n else ''
    if get(msh,1)!='^~\\&' or get(msh,8)!='ORU^R01' or get(msh,11)!='2.5.1':raise ValueError('Only the documented ORU^R01 v2.5.1 delimiters/version are supported')
    if get(msh,2)!='CAREMetrics' or get(msh,3)!='SYNTHETIC' or get(msh,10)!='T':raise ValueError('Synthetic test sender and processing ID required')
    if msh[4:6]!=['DEMO','SYNTHETIC'] or get(obr,4)!='SYNTHETIC^Synthetic observation request^L':
        raise ValueError('Synthetic receiver and order required')
    if get(obr,1)!='1' or get(obx,1)!='1':raise ValueError('Only the first order and result are supported')
    control=_synthetic(get(msh,9))
    ident=get(pid,3).split('^')
    if len(ident)!=5 or any(ident[1:3]) or ident[3:]!=['CAREMetrics-SYNTHETIC','MR']:raise ValueError('Synthetic identifier namespace required')
    patient=_synthetic(ident[0]);encounter=_synthetic(get(pv1,19))
    for seg,allowed in [(msh,{1,2,3,4,5,6,8,9,10,11}),(pid,{3}),(pv1,{2,19}),(obr,{1,4}),(obx,{1,2,3,5,6,11,14})]:
        if any(value and i not in allowed for i,value in enumerate(seg) if i):raise ValueError(f'Unsupported populated field in {seg[0]}; use the supplied synthetic subset')
    if get(pv1,2)!='I':raise ValueError('Only synthetic inpatient encounter class I is mapped')
    if get(obx,2)!='NM' or get(obx,11)!='F':raise ValueError('Only numeric final observations are supported')
    if get(obx,3)!='8310-5^Body temperature^LN' or get(obx,6)!='Cel^degree Celsius^UCUM':raise ValueError('Unsupported LOINC/UCUM pairing; no unit conversion or terminology guessing')
    if not re.fullmatch(r'[+-]?[0-9]+(?:\.[0-9]+)?',get(obx,5)):
        raise ValueError('Expected a decimal observation')
    for ts in (get(msh,6), get(obx,14)):
        if not re.fullmatch(r'[0-9]{14}[+-](?:(?:0[0-9]|1[0-3])[0-5][0-9]|1400)',ts):
            raise ValueError('Expected a timestamp with seconds and a numeric time zone')
    value=float(get(obx,5))
    if not math.isfinite(value):raise ValueError('Observation value must be finite')
    stamp=datetime.strptime(get(obx,14),'%Y%m%d%H%M%S%z').isoformat()
    datetime.strptime(get(msh,6),'%Y%m%d%H%M%S%z')
    tag={'tag':[{'system':'https://example.org/caremetrics','code':'SYNTHETIC'}]}
    resources=[
        {'resourceType':'Patient','id':patient,'meta':tag,'identifier':[{'system':NAMESPACE,'value':patient}],'active':True},
        {'resourceType':'Encounter','id':encounter,'meta':tag,'identifier':[{'system':NAMESPACE,'value':encounter}],'status':'finished','class':{'system':'http://terminology.hl7.org/CodeSystem/v3-ActCode','code':'IMP'},'subject':{'reference':'Patient/'+patient}},
        {'resourceType':'Observation','id':control+'-obx-1','meta':tag,'status':'final','code':{'coding':[{'system':'http://loinc.org','code':'8310-5','display':'Body temperature'}]},'subject':{'reference':'Patient/'+patient},'encounter':{'reference':'Encounter/'+encounter},'effectiveDateTime':stamp,'valueQuantity':{'value':value,'unit':'degree Celsius','system':'http://unitsofmeasure.org','code':'Cel'}},
    ]
    bundle={'resourceType':'Bundle','type':'collection','entry':[{'resource':r} for r in resources]}
    validation=validate_bundle(bundle)
    if not validation['valid']:raise ValueError('; '.join(validation['errors']))
    return control,bundle


SCHEMA='''
CREATE TABLE IF NOT EXISTS demo_message(control_id TEXT PRIMARY KEY,sha256 TEXT NOT NULL,version TEXT NOT NULL,raw_message TEXT NOT NULL,bundle_json TEXT NOT NULL,received_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS demo_person(id TEXT PRIMARY KEY,namespace TEXT NOT NULL,synthetic INTEGER NOT NULL CHECK(synthetic=1));
CREATE TABLE IF NOT EXISTS demo_visit(id TEXT PRIMARY KEY,person_id TEXT NOT NULL REFERENCES demo_person(id),class TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS demo_observation(id TEXT PRIMARY KEY,control_id TEXT NOT NULL REFERENCES demo_message(control_id),person_id TEXT NOT NULL REFERENCES demo_person(id),visit_id TEXT NOT NULL REFERENCES demo_visit(id),code_system TEXT NOT NULL,code TEXT NOT NULL,value REAL NOT NULL,unit_system TEXT NOT NULL,unit TEXT NOT NULL,effective_time TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS demo_exception(id INTEGER PRIMARY KEY,sha256 TEXT NOT NULL,error TEXT NOT NULL,received_at TEXT NOT NULL);
'''


def process_message(raw, db_path=DATABASE):
    path=Path(db_path)
    if path.resolve()==(ROOT/'data/processed/caremetrics.db').resolve():raise ValueError('Synthetic interoperability must use a separate database')
    path.parent.mkdir(parents=True,exist_ok=True)
    digest=hashlib.sha256(raw.encode()).hexdigest();timestamp=datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(path) as connection:
        connection.execute('PRAGMA foreign_keys=ON');connection.executescript(SCHEMA)
        try:
            control,bundle=transform(raw)
            connection.execute('BEGIN IMMEDIATE')
            existing=connection.execute('SELECT sha256 FROM demo_message WHERE control_id=?',(control,)).fetchone()
            if existing and existing[0]!=digest:raise ValueError('Conflicting replay: message control identifier already has different content')
            replay=bool(existing)
            if not replay:
                patient,visit,observation=[e['resource'] for e in bundle['entry']]
                existing_visit=connection.execute('SELECT person_id FROM demo_visit WHERE id=?',(visit['id'],)).fetchone()
                if existing_visit and existing_visit[0]!=patient['id']:raise ValueError('Encounter identifier conflicts with its stored patient relationship')
                connection.execute('INSERT INTO demo_message VALUES(?,?,?,?,?,?)',(control,digest,'2.5.1',raw,json.dumps(bundle),timestamp))
                connection.execute('INSERT OR IGNORE INTO demo_person VALUES(?,?,1)',(patient['id'],NAMESPACE))
                connection.execute('INSERT OR IGNORE INTO demo_visit VALUES(?,?,?)',(visit['id'],patient['id'],'IMP'))
                q=observation['valueQuantity']
                connection.execute('INSERT INTO demo_observation VALUES(?,?,?,?,?,?,?,?,?,?)',(observation['id'],control,patient['id'],visit['id'],'http://loinc.org','8310-5',q['value'],q['system'],q['code'],observation['effectiveDateTime']))
            connection.commit()
            counts={name:connection.execute('SELECT COUNT(*) FROM '+name).fetchone()[0] for name in ['demo_message','demo_person','demo_visit','demo_observation','demo_exception']}
            linked=connection.execute('SELECT COUNT(*) FROM demo_observation o JOIN demo_visit v ON v.id=o.visit_id JOIN demo_person p ON p.id=o.person_id WHERE v.person_id=p.id').fetchone()[0]
            return {'valid':True,'replayed':replay,'bundle':bundle,'storage_counts':counts,'analytics':{'linked_observations':linked,'coded_unit_coverage_percent':100 if counts['demo_observation'] else None},'cms_link':None,'limitation':'Extracted-resource collection Bundle; scoped subset validation only. Separate synthetic SQLite storage. No full HL7/FHIR conformance or clinical interpretation.'}
        except (ValueError,KeyError,TypeError,sqlite3.IntegrityError) as error:
            connection.rollback()
            connection.execute('INSERT INTO demo_exception(sha256,error,received_at) VALUES(?,?,?)',(digest,str(error),timestamp));connection.commit()
            return {'valid':False,'errors':[str(error)],'cms_link':None,'accepted_observations':connection.execute('SELECT COUNT(*) FROM demo_observation').fetchone()[0]}


if __name__=='__main__':
    print(json.dumps(process_message(VALID),indent=2))
