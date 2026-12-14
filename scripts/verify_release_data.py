"""Reconcile the distributed snapshot and workbook with the single-release SQLite model."""
import json
import math
import sqlite3
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from etl.measure_catalog import catalog_entry
from etl.registry import semantics


def verify(db):
    data = ROOT/'frontend/public/data'
    catalog = json.loads((data/'catalog.json').read_text())
    packed = json.loads((data/'performance.json').read_text())
    assert not db.execute('PRAGMA foreign_key_check').fetchall()
    assert db.execute('SELECT count(*) FROM source_snapshot').fetchone()[0] == 21
    source_ids = {s['snapshot_id'] for s in catalog['sources']}
    assert source_ids == {s[0] for s in db.execute('SELECT snapshot_id FROM source_snapshot')}
    measures = {m['measure_id']:m for m in catalog['measures']}
    periods = {r['period_id'] for r in catalog['periods']}
    assert len(measures)==48 and len(periods)==9
    for row in db.execute('SELECT * FROM dim_measure'):
        item = measures[row['measure_id']]
        assert item == catalog_entry(dict(row))
        assert all(item[k] for k in ('name','definition','unit','direction','calculation_type','adjustment',
                                      'denominator_guidance','population','comparison_caution','source_references'))
        assert all(item[k]==v for k,v in semantics(row['measure_id']).items())
    facts = {row['id']:row for row in db.execute("SELECT * FROM analytics_performance WHERE state='CA'")}
    assert len(facts)==len(packed['rows'])==15534
    keys, ccns = set(),set()
    for values in packed['rows']:
        fields = packed['columns']
        f = dict(zip(fields,values,strict=True))
        origin = facts.pop(f['id'])
        assert all(origin[k]==v for k,v in f.items())
        key = (f['ccn'],f['measure_id'],f['period_id'])
        assert key not in keys and key[1] in measures and key[2] in periods and f['snapshot_id'] in source_ids
        keys.add(key)
        ccns.add(key[0])
    assert ccns == {h['ccn'] for h in catalog['hospitals']} and len(ccns)==336
    refs = {(r['measure_id'],r['period_id'],r['geography']):r for r in catalog['benchmarks']}
    assert len(refs)==len(catalog['benchmarks'])==66
    for r in db.execute("SELECT * FROM fact_benchmark WHERE geography IN ('CA','US')"):
        item = refs.pop((r['measure_id'],r['period_id'],r['geography']))
        assert all(r[k]==v for k,v in item.items())
    assert not refs
    evidence = json.loads((ROOT/'case-study/evidence.json').read_text())
    cases = {(r['ccn'],r['measure_id']):r for r in db.execute((ROOT/'case-study/reproduce.sql').read_text())}
    assert len(cases)==20
    workbook = load_workbook(ROOT/'bi/caremetrics-analysis.xlsx',data_only=True)
    sheet = workbook['Benchmark calculations']
    formulas = load_workbook(ROOT/'bi/caremetrics-analysis.xlsx',data_only=False)['Benchmark calculations']
    for i,case in enumerate(evidence['evidence'],7):
        params = (case['measure_id'],case['period_id'])
        values = db.execute("""SELECT count(value),avg(value),max(CASE WHEN ccn=? THEN value END)
                               FROM analytics_performance WHERE state='CA' AND measure_id=? AND period_id=?""",
                            (case['ccn'],*params)).fetchone()
        us, = db.execute("SELECT value FROM fact_benchmark WHERE measure_id=? AND period_id=? AND geography='US'",params).fetchall()
        result=cases[(case['ccn'],case['measure_id'])]
        assert result['cms_ca']==case['official_ca'] and result['cms_us']==case['official_us']
        assert result['value']==case['hospital_value'] and result['numeric_n']==case['ca_numeric_facilities']
        assert values[0]==case['ca_numeric_facilities'] and math.isclose(values[1],case['ca_facility_mean'])
        assert formulas[f'K{i}'].data_type=='f'
        assert values[2]==sheet[f'E{i}'].value and math.isclose(values[2]-us[0],sheet[f'K{i}'].value,abs_tol=1e-9)
    assert i==26
    print('Matched 48 catalog entries, 15,534 rows, 66 US/CA references and 20 saved workbook gaps to SQL.')


if __name__=='__main__':
    with sqlite3.connect((ROOT/'data/processed/caremetrics.db').as_uri()+'?mode=ro',uri=True) as db:
        db.row_factory=sqlite3.Row
        verify(db)
