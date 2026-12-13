import pytest
from etl.reconcile import check_record

SOURCE = {'State': 'CA', 'Measure ID': 'READM_30_HF', 'Score': '21.3', 'Start Date': '07/01/2023', 'End Date': '06/30/2025'}
STORED = {'geography': 'CA', 'measure_id': 'READM_30_HF', 'raw_value': '21.3', 'value': 21.3, 'period_id': '2023-07-01_2025-06-30'}

def test_original_benchmark_matches():
    check_record('test', SOURCE, STORED, benchmark=True)

@pytest.mark.parametrize('field,value', [('geography','US'), ('measure_id','READM_30_AMI'), ('period_id','2025-01-01_2025-12-31'), ('value',0), ('raw_value','0')])
def test_stored_benchmark_corruption_is_detected(field, value):
    with pytest.raises(AssertionError):
        check_record('test', SOURCE, {**STORED, field: value}, benchmark=True)

def test_consistent_stored_numeric_and_raw_corruption_is_detected():
    with pytest.raises(AssertionError):
        check_record('test', SOURCE, {**STORED, 'value': 0, 'raw_value': '0'}, benchmark=True)
