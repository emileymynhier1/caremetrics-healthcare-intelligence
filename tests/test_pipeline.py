import math
import pytest
from etl.pipeline import parse_value,validate,date,digest
from etl.registry import semantics
@pytest.mark.parametrize('raw,status',[('Not Available','unavailable'),('Not Applicable','not_applicable'),('Too Few to Report','suppressed'),('','missing'),('N/A','unavailable'),('nan','invalid'),('inf','invalid'),('abc','invalid')])
def test_non_numeric_never_zero(raw,status):assert parse_value(raw)==(None,status)
def test_real_zero():assert parse_value('0')==(0.0,'available')
def test_decimal_percent():assert parse_value('12.5%')==(12.5,'available')
def test_range_and_identity():
    rules=[r for r,_ in validate(101,'available',semantics('H_COMP_1_A_P'),'2025-12-31','2025-01-01','50133',{'050133'})]
    assert set(rules)=={'foreign_key','identifier','measure_range','period_order'}
def test_negative_hac_score_permitted():assert not validate(-.5,'available',semantics('HAC_TOTAL'),None,None,'050133',{'050133'})
def test_unknown_measure_not_guessed():assert semantics('UNVERIFIED_SCORE') is None
def test_date_validation():
    assert date('01/01/2025')=='2025-01-01'
    with pytest.raises(ValueError):date('02/30/2025')
def test_content_identity():assert digest('dataset','hash')==digest('dataset','hash') and digest('a','b')!=digest('a','c')
