"""Isolated synthetic R4 subset validator, not a clinical FHIR server."""
import json, math, re
from datetime import datetime
from jsonschema import Draft202012Validator
TYPES=['Patient','Encounter','Observation','Measure','MeasureReport']
BASE={
 'type':'object','required':['resourceType','id','meta'],
 'properties':{
  'id':{'type':'string','maxLength':64,'pattern':r'^synthetic-[A-Za-z0-9.-]+\Z'},
  'meta':{'type':'object','required':['tag'],'properties':{
   'tag':{'type':'array','contains':{'type':'object','properties':{'code':{'const':'SYNTHETIC'}},'required':['code']}}
  }}
 }
}
REQUIRED={'Patient':[],'Encounter':['status','class','subject'],'Observation':['status','code','subject'],'Measure':['status','url'],'MeasureReport':['status','type','measure','period']}
SAMPLE={'resourceType':'Bundle','type':'collection','entry':[]}
items=[{'resourceType':'Patient','id':'synthetic-patient','active':True}, {'resourceType':'Encounter','id':'synthetic-encounter','status':'finished','class':{'system':'http://terminology.hl7.org/CodeSystem/v3-ActCode','code':'IMP'},'subject':{'reference':'Patient/synthetic-patient'},'period':{'start':'2026-01-01','end':'2026-01-02'}}, {'resourceType':'Observation','id':'synthetic-observation','status':'final','code':{'text':'Synthetic discharge education documented'},'subject':{'reference':'Patient/synthetic-patient'},'encounter':{'reference':'Encounter/synthetic-encounter'},'valueBoolean':True}, {'resourceType':'Measure','id':'synthetic-measure','url':'https://example.org/fhir/Measure/synthetic-education','status':'draft','experimental':True,'description':'Synthetic workflow example, not a CMS measure'}, {'resourceType':'MeasureReport','id':'synthetic-report','status':'complete','type':'summary','measure':'https://example.org/fhir/Measure/synthetic-education','period':{'start':'2026-01-01','end':'2026-01-31'},'group':[{'population':[{'code':{'text':'numerator'},'count':1},{'code':{'text':'denominator'},'count':1}],'measureScore':{'value':1}}]}]
for r in items:r['meta']={'tag':[{'system':'https://example.org/caremetrics','code':'SYNTHETIC'}]};SAMPLE['entry'].append({'resource':r})

def validate_bundle(bundle):
    errors=[];mapped=[]
    if not isinstance(bundle,dict) or bundle.get('resourceType')!='Bundle' or bundle.get('type')!='collection':return {'valid':False,'errors':['Expected a synthetic collection Bundle'],'mapped':[]}
    entries=bundle.get('entry',[])
    if not isinstance(entries,list) or len(entries)>100:return {'valid':False,'errors':['entry must be an array with at most 100 resources'],'mapped':[]}
    resources=[e['resource'] for e in entries if isinstance(e,dict) and isinstance(e.get('resource'),dict)]
    if not entries:errors.append('At least one synthetic resource is required')
    if len(resources)!=len(entries):errors.append('Each entry must contain a resource object')
    if any(not isinstance(r.get('resourceType'),str) or not isinstance(r.get('id'),str) for r in resources):
        return {'valid':False,'errors':['Resource type and id must be strings'],'mapped':[]}
    refs={r['resourceType']+'/'+r['id']:r for r in resources}
    if len(refs)!=len(resources):errors.append('Duplicate resource identity')
    for i,r in enumerate(resources):
        typ=r.get('resourceType');schema=json.loads(json.dumps(BASE))
        if typ not in TYPES:errors.append(f'entry {i}: unsupported resource type');continue
        schema['required']+=REQUIRED[typ]
        for e in Draft202012Validator(schema).iter_errors(r):errors.append(f'entry {i}: {e.message}')
        for field in ['subject','encounter']:
            if field in r and (not isinstance(r[field],dict) or not isinstance(r[field].get('reference'),str) or r[field]['reference'] not in refs):errors.append(f'entry {i}: unresolved {field} reference')
            elif field in r and not r[field]['reference'].startswith('Patient/' if field=='subject' else 'Encounter/'):
                errors.append(f'entry {i}: {field} reference has the wrong resource type')
        if typ=='Encounter':
            if r.get('status') not in ['planned','arrived','triaged','in-progress','onleave','finished','cancelled','entered-in-error','unknown']:errors.append(f'entry {i}: invalid Encounter status')
            if not isinstance(r.get('class'),dict) or not isinstance(r['class'].get('code'),str):errors.append(f'entry {i}: Encounter class requires a coded object')
        if typ=='Observation':
            if r.get('status') not in ['registered','preliminary','final','amended','corrected','cancelled','entered-in-error','unknown']:errors.append(f'entry {i}: invalid Observation status')
            link=r.get('encounter')
            if isinstance(link,dict) and isinstance(link.get('reference'),str):
                visit=refs.get(link['reference'],{})
                subject,person=r.get('subject'),visit.get('subject')
                if isinstance(subject,dict) and isinstance(person,dict) and subject.get('reference')!=person.get('reference'):
                    errors.append(f'entry {i}: Observation and Encounter subjects differ')
            if 'effectiveDateTime' in r:
                ts=r['effectiveDateTime']
                try:
                    if not isinstance(ts,str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(Z|[+-]((0[0-9]|1[0-3]):[0-5][0-9]|14:00))',ts):
                        raise ValueError
                    datetime.fromisoformat(ts)
                except ValueError:
                    errors.append(f'entry {i}: expected a complete timestamp with offset')
            code=r.get('code')
            if not isinstance(code,dict) or not (isinstance(code.get('text'),str) or (isinstance(code.get('coding'),list) and code['coding'] and all(isinstance(c,dict) and isinstance(c.get('system'),str) and isinstance(c.get('code'),str) for c in code['coding']))):errors.append(f'entry {i}: Observation code must contain text or typed coding')
            if 'valueBoolean' in r and not isinstance(r['valueBoolean'],bool):errors.append(f'entry {i}: valueBoolean must be boolean')
            if 'valueQuantity' in r:
                q=r['valueQuantity']
                if not isinstance(q,dict) or isinstance(q.get('value'),bool) or not isinstance(q.get('value'),(int,float)) or (isinstance(q['value'],float) and not math.isfinite(q['value'])) or not isinstance(q.get('system'),str) or not isinstance(q.get('code'),str):errors.append(f'entry {i}: valueQuantity requires finite numeric value and coded units')
                elif (q['system'],q['code'])!=('http://unitsofmeasure.org','Cel') or not isinstance(code,dict) or not isinstance(code.get('coding'),list) or not any(
                    isinstance(c,dict) and (c.get('system'),c.get('code'))==('http://loinc.org','8310-5') for c in code['coding']
                ):
                    errors.append(f'entry {i}: unsupported quantity coding or units')
            values=[k for k in r if k.startswith('value')]
            if len(values)>1 or (values and 'dataAbsentReason' in r):errors.append(f'entry {i}: mutually exclusive observation values/dataAbsentReason')
        if typ=='MeasureReport':
            if r.get('status') not in ['complete','pending','error']:errors.append(f'entry {i}: invalid MeasureReport status')
            if r.get('type') not in ['individual','subject-list','summary','data-collection']:errors.append(f'entry {i}: invalid MeasureReport type')
            if r.get('type')=='data-collection' and r.get('group'):errors.append(f'entry {i}: data-collection cannot include scores')
        mapped.append({'resource_type':typ,'synthetic_id':r.get('id'),'mapped_entity':{'Patient':'demo_person','Encounter':'demo_visit','Observation':'demo_observation','Measure':'demo_definition','MeasureReport':'demo_result'}[typ],'cms_link':None})
    return {'valid':not errors,'errors':errors,'mapped':mapped if not errors else [],'limitation':'Scoped R4 structure/reference validation only. No full profile, terminology, CQL or HL7 conformance validation. Never merged into CMS tables.'}
