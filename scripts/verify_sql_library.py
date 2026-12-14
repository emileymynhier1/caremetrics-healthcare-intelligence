"""Execute published SQL examples against the ingested snapshot and reconcile key results."""
import json,hashlib
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.db import ROOT
from backend.analytics import rows

def main():
    params={'ccn':'050133','state':'CA','measure_id':'READM_30_HF','period_id':'2023-07-01_2025-06-30'}
    results={}
    for path in sorted((ROOT/'sql/library').glob('*.sql')):
        result=rows(path.read_text(),params)
        results[path.name]={'rows':len(result),'query_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'result':result}
    compare=results['01_exact_period_benchmark.sql']['result'][0]
    assert compare['value']==22 and compare['numeric_n']==273
    assert abs(compare['facility_mean']-21.41025641025641)<1e-10
    assert results['04_duplicate_grain.sql']['rows']==0
    assert results['03_unmatched_identifiers.sql']['rows']==38
    assert sum(r['quarantined_rows'] for r in results['03_unmatched_identifiers.sql']['result'])==275
    assert sum(r['supported_rows'] for r in results['02_missingness.sql']['result'])==15534
    assert all(r['numeric_rows']+r['missing_rows']==r['supported_rows'] for r in results['02_missingness.sql']['result'])
    assert next(r['value'] for r in results['07_official_reference.sql']['result'] if r['geography']=='US')==21.3
    lineage,=results['05_lineage.sql']['result']
    assert (lineage['dataset_id'],lineage['source_row'],lineage['value'])==('632h-zaca',4885,22)
    inventory=results['06_observation_inventory.sql']['result']
    assert len(inventory)==48 and all(row['prior_period'] is None for row in inventory)
    assert any('INDEX' in r['detail'] for r in results['08_sqlite_query_plan.sql']['result'])
    (ROOT/'reports/sql-library-verification.json').write_text(json.dumps({'parameters':params,'results':results,'boundary':'SQLite execution on the bundled source snapshot. Query plans are not production performance benchmarks.'},indent=2))
    print('Executed and reconciled',len(results),'SQL examples')

if __name__=='__main__':main()
