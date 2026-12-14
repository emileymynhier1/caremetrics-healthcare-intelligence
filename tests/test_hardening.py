"""Regression cases for boundaries that are easy to miss with clean fixtures."""
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import sqlite3

import pytest

from backend import interop_demo
from backend.analytics import midranks, percentile
from backend.fhir_demo import SAMPLE, validate_bundle
from backend.main import InteropFixture, run_interop
from backend.reports import safe_csv
from etl.pipeline import parse_value, validate_value
from etl.registry import semantics


def test_zero_and_range_boundaries():
    assert parse_value(0)==(0.0,'available')
    assert parse_value(None)==(None,'missing')
    assert {rule for rule,_ in validate_value(101,'available',semantics('READM_30_HF'),'2026','2025')}=={'measure_range','period_order'}


def test_unknown_prefixes_do_not_inherit_clinical_semantics():
    for mid in ['READM_30_NEW','MORT_NEW','HAI_7_SIR','NEW-HRRP']:
        assert semantics(mid) is None


def test_tied_midranks_ignore_missing_and_keep_zero():
    values=[None,0,-1,3,1,1,2,None,2]
    ranks=midranks(values)
    assert midranks([None])=={}
    for v in values:
        assert ranks.get(v)==percentile(v,values,'higher')


def test_formula_prefixes_and_numeric_types():
    for value in ['  =2','\ttext','\rtext','\ntext','\ufeff-1',' ＋1','＠x','＝2','－1']:
        assert safe_csv(value)=="'"+value
    assert safe_csv(-2.1)==-2.1


@pytest.mark.parametrize(('source','replacement'),[
    ('DEMO|SYNTHETIC','OTHER|SYNTHETIC'),('2.5.1','2.5.1|unexpected'),
    ('37.0','3_7'),('+0000','Z'),('+0000','+1700'),('^^^CAREMetrics','^extra^^CAREMetrics'),
    ('Synthetic observation request','Unreviewed'),('synthetic-person-001','synthetic-'+'a'*60)
])
def test_unmapped_content_and_invalid_values_are_rejected(source,replacement):
    with pytest.raises(ValueError):
        interop_demo.transform(interop_demo.VALID.replace(source,replacement))


def test_invalid_reference_types_and_disagreeing_patients():
    bundle=deepcopy(SAMPLE)
    observation=bundle['entry'][2]['resource']
    observation['encounter']['reference']=[]
    assert not validate_bundle(bundle)['valid']
    observation['encounter']['reference']='Encounter/synthetic-encounter'
    second=deepcopy(bundle['entry'][0])
    second['resource']['id']='synthetic-second'
    bundle['entry'].append(second)
    observation['subject']['reference']='Patient/synthetic-second'
    assert not validate_bundle(bundle)['valid']


def test_quantity_and_timestamp_are_checked_after_mapping():
    _,bundle=interop_demo.transform(interop_demo.VALID)
    observation=bundle['entry'][2]['resource']
    observation['valueQuantity']['code']='m'
    assert not validate_bundle(bundle)['valid']
    observation['valueQuantity']['code']='Cel'
    observation['effectiveDateTime']='2026-02-30T12:00:00Z'
    assert not validate_bundle(bundle)['valid']


def test_concurrent_redelivery_creates_one_observation(tmp_path):
    path=tmp_path/'demo.db'
    with ThreadPoolExecutor(max_workers=4) as pool:
        runs=list(pool.map(lambda _:interop_demo.process_message(interop_demo.VALID,path),range(4)))
    assert all(r['valid'] and r['storage_counts']['demo_observation']==1 for r in runs)
    assert sum(r['replayed'] for r in runs)==3


def test_first_conflict_request_preserves_original_value(tmp_path,monkeypatch):
    db=tmp_path/'interop.db'
    process=interop_demo.process_message
    monkeypatch.setattr(interop_demo,'process_message',lambda msg:process(msg,db))
    result=run_interop(InteropFixture(fixture='conflicting_replay'),'analyst')
    assert not result['valid'] and result['accepted_observations']==1
    with sqlite3.connect(db) as connection:
        assert connection.execute('SELECT value FROM demo_observation').fetchall()==[(37.0,)]
