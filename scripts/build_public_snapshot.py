"""Export an allowlisted, read-only public snapshot. Never export local notes or audit logs."""
import csv
import hashlib
import json
import shutil
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.db import ROOT, engine
from backend.analytics import rows, one
from etl.reconcile import reconcile
from etl.measure_catalog import catalog_entry

OUT=ROOT/'frontend/public/data'
FIELDS=['id','ccn','measure_id','period_id','snapshot_id','value','raw_value','value_status','footnote','footnote_text','comparison','denominator','lower_estimate','higher_estimate','source_row']


def main():
    verification=reconcile(engine, ROOT)
    OUT.mkdir(parents=True, exist_ok=True)
    hospitals=rows("SELECT * FROM current_hospital WHERE ccn IN (SELECT DISTINCT ccn FROM analytics_performance WHERE state='CA') ORDER BY name")
    reviews=json.loads((ROOT/'etl/profile_reviews.json').read_text())
    for hospital in hospitals:
        hospital['profile_reviews']=[r for r in reviews if r['ccn']==hospital['ccn'] and hospital.get(r['field'])==r['source_value']]
    measures=[catalog_entry(m) for m in rows('SELECT * FROM dim_measure ORDER BY category,name')]
    facts=rows("SELECT "+','.join(FIELDS)+" FROM analytics_performance WHERE state='CA' ORDER BY ccn,measure_id,period_id")
    sources=rows('SELECT snapshot_id,dataset_id,title,url,landing_page,retrieved_at,released,sha256,rows FROM source_snapshot ORDER BY title')
    benchmarks=rows("SELECT b.measure_id,b.period_id,b.geography,b.value,b.raw_value,b.snapshot_id,b.source_row FROM fact_benchmark b JOIN source_snapshot s ON s.snapshot_id=b.snapshot_id WHERE geography IN ('US','CA') AND s.retrieved_at=(SELECT MAX(s2.retrieved_at) FROM source_snapshot s2 WHERE s2.dataset_id=s.dataset_id)")
    # Explicit column selection prevents accidental publishing of local dispositions/notes.
    issues=rows("SELECT id,snapshot_id,source_row,ccn,measure_id,rule,severity,message,payload FROM fact_data_quality WHERE severity='error' ORDER BY id")
    examples=rows("SELECT id,snapshot_id,source_row,ccn,measure_id,rule,severity,message,payload FROM fact_data_quality WHERE severity='info' ORDER BY id LIMIT 12")
    for issue in issues+examples:issue['payload']=json.loads(issue['payload'])
    counts={'source_rows':sum(s['rows'] for s in sources),'distributions':len(sources),'performance_records':one('SELECT COUNT(*) n FROM fact_hospital_performance')['n'],'analyzed_facilities':one('SELECT COUNT(DISTINCT ccn) n FROM fact_hospital_performance')['n'],'measures':len(measures),'official_references':one('SELECT COUNT(*) n FROM fact_benchmark')['n'],'null_results':one('SELECT COUNT(*) n FROM fact_hospital_performance WHERE value IS NULL')['n'],'quarantined_rows':len(issues),'demo_facilities':len(hospitals),'demo_records':len(facts)}
    catalog={'schema_version':2,'scope':'California hospitals with supported measure rows; nationwide pipeline counts are labeled separately.','snapshot_date':'2026-12-13','counts':counts,'hospitals':hospitals,'measures':measures,'periods':rows('SELECT * FROM dim_reporting_period ORDER BY end_date DESC,period_id DESC'),'sources':sources,'benchmarks':benchmarks,'quality_summary':rows('SELECT rule,severity,COUNT(*) n FROM fact_data_quality GROUP BY rule,severity'),'verification':verification}
    files={'catalog.json':catalog,'performance.json':{'columns':FIELDS,'rows':[[r[f] for f in FIELDS] for r in facts]},'issues.json':{'errors':issues,'missingness_examples':examples,'scope':'All nationwide error-level quarantine records; 12 illustrative expected-missingness records, not the complete information queue.'}}
    if (ROOT/'interoperability/fixture-evidence.json').exists():files['interoperability.json']=json.loads((ROOT/'interoperability/fixture-evidence.json').read_text())
    if (ROOT/'operational-case/evidence.json').exists():files['operations.json']=json.loads((ROOT/'operational-case/evidence.json').read_text())
    checksums={}
    for name,data in files.items():
        content=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode();(OUT/name).write_bytes(content)
        checksums[name]={'sha256':hashlib.sha256(content).hexdigest(),'bytes':len(content)}
    (OUT/'manifest.json').write_text(json.dumps({'schema_version':2,'files':checksums},indent=2))
    reports=ROOT/'frontend/public/reports';reports.mkdir(parents=True,exist_ok=True)
    # Only named, reviewed artifacts are eligible. Rebuild after report revisions.
    for source,target in [('case-study/executive-brief.pdf','clinical-executive-brief.pdf'),('case-study/analytical-report.pdf','clinical-analytical-report.pdf'),('case-study/caremetrics-case-study.pptx','clinical-case-study.pptx'),('bi/caremetrics-analysis.xlsx','caremetrics-analysis.xlsx'),('operational-case/operational-report.pdf','synthetic-operational-report.pdf')]:
        shutil.copy2(ROOT/source,reports/target)
    (ROOT/'reports/public-snapshot-verification.json').write_text(json.dumps({'counts':counts,'checksums':checksums,'source_reconciliation':verification,'boundary':'CMS aggregates, isolated synthetic evidence and explicitly allowlisted report artifacts; no local initiative, disposition, audit, schedule, token or patient tables.'},indent=2))
    print(json.dumps({'counts':counts,'files':checksums},indent=2))

if __name__=='__main__':main()
