import sqlite3
from copy import deepcopy
from backend.interop_demo import FIXTURES,VALID,process_message,transform
from backend.fhir_demo import SAMPLE,validate_bundle

def test_source_message_maps_and_persists_typed_linked_resources(tmp_path):
    db=tmp_path/'synthetic.db';result=process_message(VALID,db)
    assert result['valid'] and result['storage_counts']['demo_observation']==1
    with sqlite3.connect(db) as connection:
        assert connection.execute('SELECT value,unit,code FROM demo_observation').fetchone()==(37.0,'Cel','8310-5')
        assert connection.execute('PRAGMA foreign_key_check').fetchall()==[]
        assert connection.execute("SELECT name FROM sqlite_master WHERE name LIKE 'fact_%'").fetchall()==[]
    assert result['analytics']=={'linked_observations':1,'coded_unit_coverage_percent':100}

def test_replay_is_idempotent_and_conflicting_replay_is_rejected(tmp_path):
    db=tmp_path/'synthetic.db';process_message(VALID,db)
    result=process_message(VALID,db);assert result['replayed'] and result['storage_counts']['demo_message']==1
    conflict=process_message(FIXTURES['conflicting_replay'],db)
    assert not conflict['valid'] and conflict['accepted_observations']==1
    with sqlite3.connect(db) as connection:assert connection.execute('SELECT value FROM demo_observation').fetchone()[0]==37

def test_invalid_unit_and_timestamp_create_exceptions_without_partial_data(tmp_path):
    db=tmp_path/'synthetic.db'
    for name in ['invalid_unit','invalid_timestamp']:
        result=process_message(FIXTURES[name],db);assert not result['valid'] and result['accepted_observations']==0
    with sqlite3.connect(db) as connection:assert connection.execute('SELECT COUNT(*) FROM demo_exception').fetchone()[0]==2

def test_unapproved_demographics_are_rejected(tmp_path):
    raw=VALID.replace('CAREMetrics-SYNTHETIC^MR','CAREMetrics-SYNTHETIC^MR||NotAllowed')
    assert not process_message(raw,tmp_path/'synthetic.db')['valid']

def test_fhir_wrong_resource_reference_type_is_rejected():
    bundle=deepcopy(SAMPLE);bundle['entry'][2]['resource']['subject']['reference']='Encounter/synthetic-encounter'
    assert not validate_bundle(bundle)['valid']

def test_fhir_wrong_boolean_type_is_rejected():
    bundle=deepcopy(SAMPLE);bundle['entry'][2]['resource']['valueBoolean']='true'
    assert not validate_bundle(bundle)['valid']
