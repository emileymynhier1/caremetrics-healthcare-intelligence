"""Execute bounded synthetic fixtures and export their actual, isolated results."""
import json
import sys
import tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.db import ROOT
from backend.interop_demo import FIXTURES,VALID,process_message


def main():
    folder=ROOT/'interoperability';(folder/'fixtures').mkdir(parents=True,exist_ok=True)
    cases=[]
    for name,raw in FIXTURES.items():
        with tempfile.TemporaryDirectory() as temporary:
            db=Path(temporary)/'synthetic.db'
            if name=='conflicting_replay':process_message(VALID,db)
            result=process_message(raw,db)
            cases.append({'name':name,'source':raw.replace('\r','\n'),'result':result})
        (folder/'fixtures'/(name+'.hl7')).write_text(raw.replace('\r','\n'))
    with tempfile.TemporaryDirectory() as temporary:
        db=Path(temporary)/'synthetic.db';process_message(VALID,db)
        replay=process_message(VALID,db)
    output={'scope':'Executed synthetic fixture evidence; public site displays precomputed results. Local API/CLI performs actual transformation and separate SQLite persistence. No CMS links or real patient records.','cases':cases,'replay':replay,'terminology':[{'system':'LOINC','code':'8310-5','display':'Body temperature','url':'https://loinc.org/8310-5/','license':'https://loinc.org/license/'},{'system':'UCUM','code':'Cel','display':'degree Celsius','url':'https://ucum.org/ucum','license':'https://ucum.org/license'}]}
    (folder/'fixture-evidence.json').write_text(json.dumps(output,indent=2))
    (folder/'fixtures/valid-extracted-resources.json').write_text(json.dumps(cases[0]['result']['bundle'],indent=2))
    (ROOT/'reports/interoperability-verification.json').write_text(json.dumps({'fixture_results':[{ 'fixture':c['name'],'valid':c['result']['valid'],'errors':c['result'].get('errors',[]),'stored_observations':c['result'].get('storage_counts',{}).get('demo_observation',c['result'].get('accepted_observations'))} for c in cases],'replayed':replay['replayed'],'replay_observations':replay['storage_counts']['demo_observation'],'separate_database':True},indent=2))
    print('Executed four synthetic fixtures and an idempotent replay; evidence written.')

if __name__=='__main__':main()
