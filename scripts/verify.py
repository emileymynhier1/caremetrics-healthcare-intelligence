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
    from etl.reconcile import reconcile
    result=reconcile(engine, ROOT)
    before={t:one('SELECT COUNT(*) n FROM '+t)['n'] for t in ['fact_hospital_performance','fact_benchmark','source_snapshot','fact_data_quality']}
    ingest()
    after={t:one('SELECT COUNT(*) n FROM '+t)['n'] for t in before};assert before==after
    result.update(idempotent_counts=after,duration_seconds=round(time.perf_counter()-began,3))
    (ROOT/'reports/reconciliation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
    subprocess.run([sys.executable,'-m','pytest','-q','--junitxml=work/checks/pytest-results.xml'],check=True,cwd=ROOT)
if __name__=='__main__':main()
