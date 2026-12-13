from datetime import datetime
import statistics
from scripts.build_operational_case import generate,validate,build

def test_operational_source_is_deterministic_and_fully_reconciled(tmp_path):
    source=generate(days=3);assert source==generate(days=3)
    accepted,exceptions=validate(source);result=build(source,tmp_path/'operations.db')
    assert result['source_rows']==len(accepted)+len(exceptions)
    assert {e['rule'] for e in exceptions}>={'duplicate_encounter','timestamp_order','synthetic_identity_or_shift'}
    assert all(r['encounter_id'].startswith('synthetic-') for r in accepted)

def test_sql_medians_reconcile_to_independent_timestamp_calculation(tmp_path):
    source=generate(days=3);accepted,_=validate(source);result=build(source,tmp_path/'operations.db')
    for shift in result['shift_metrics']:
        values=[(datetime.fromisoformat(r['clinician_time'])-datetime.fromisoformat(r['arrival_time'])).total_seconds()/60 for r in accepted if r['shift_id']==shift['shift_id'] and r['clinician_time']]
        assert abs(shift['median_wait_minutes']-statistics.median(values))<1e-9
        assert shift['numeric_wait_n']==len(values)

def test_rolling_window_discloses_partial_initial_windows(tmp_path):
    result=build(generate(days=8),tmp_path/'operations.db')
    assert [r['observed_days_in_window'] for r in result['daily_volume']]==[1,2,3,4,5,6,7,7]

def test_left_before_seen_missing_contact_is_not_zero_wait():
    accepted,_=validate(generate(days=3))
    lwbs=[r for r in accepted if r['disposition']=='left_before_seen']
    assert lwbs and all(r['wait_minutes'] is None for r in lwbs)
