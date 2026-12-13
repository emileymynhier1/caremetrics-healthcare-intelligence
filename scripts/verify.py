"""Run from the repository root after acquisition. Fails instead of skipping missing data."""
import csv,hashlib,json,re,subprocess,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.db import ROOT,engine
from backend.analytics import rows,one
from etl.pipeline import parse_value,main as ingest
from sqlalchemy import text

def main():
    began=time.perf_counter();manifest=ROOT/'data/processed/manifest.json'
    if not manifest.exists():raise SystemExit('Acquire data and run ingestion first; integration verification cannot be skipped.')
    expected={};checked=0;nulls=0
    with engine.connect() as c:
        for r in c.execute(text('SELECT snapshot_id,source_row,value,raw_value,value_status,footnote,payload FROM fact_hospital_performance')).mappings():
            value,status=parse_value(r['raw_value'])
            if status=='unavailable' and '1' in re.split(r'[,; ]+',r['footnote'] or ''):status='suppressed'
            assert value==r['value'] and status==r['value_status'],(r['snapshot_id'],r['source_row'])
            payload=json.loads(r['payload']);h=hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
            expected.setdefault(r['snapshot_id'],{})[r['source_row']]=h;checked+=1;nulls+=value is None
    matched=0
    for src in rows('SELECT snapshot_id,path,sha256 FROM source_snapshot'):
        path=ROOT/src['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==src['sha256']
        wanted=expected.get(src['snapshot_id'],{})
        if not wanted:continue
        with path.open(encoding='utf-8-sig',newline='') as f:
            for line,payload in enumerate(csv.DictReader(f),2):
                if line in wanted:
                    assert hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()==wanted[line]
                    matched+=1
    assert matched==checked
    benchmarks=rows('SELECT value,raw_value FROM fact_benchmark')
    assert all(parse_value(r['raw_value'])[0]==r['value'] for r in benchmarks)
    before={t:one('SELECT COUNT(*) n FROM '+t)['n'] for t in ['fact_hospital_performance','fact_benchmark','source_snapshot','fact_data_quality']}
    ingest()
    after={t:one('SELECT COUNT(*) n FROM '+t)['n'] for t in before};assert before==after
    result={'fact_values_and_original_rows_reconciled':checked,'null_values_preserved':nulls,'official_benchmarks_reconciled':len(benchmarks),'idempotent_counts':after,'duration_seconds':round(time.perf_counter()-began,3)}
    (ROOT/'reports/reconciliation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    subprocess.run([sys.executable,'-m','pytest','-q','--junitxml=reports/pytest-results.xml'],check=True,cwd=ROOT)
if __name__=='__main__':main()
