import pytest
from backend.analytics import gap,describe,percentile,spc
@pytest.mark.parametrize('v,b,d,delta,unfavorable',[(20,18,'lower',2,True),(80,75,'higher',5,False),(0,0,'lower',0,False)])
def test_gaps(v,b,d,delta,unfavorable):
    g=gap(v,b,d);assert g['absolute']==delta;assert g['unfavorable']==unfavorable
    if b==0:assert g['relative_percent'] is None
    else:assert g['relative_percent']==pytest.approx(delta/abs(b)*100)
def test_missing_gap():assert gap(None,20,'lower')['unfavorable'] is None
def test_summary_excludes_missing_not_zero():
    s=describe([0,2,None,4]);assert s['n']==3 and s['mean']==2 and s['median']==2

def test_midrank_ties_and_direction():
    assert percentile(2,[1,2,2,3],'higher')==50
    assert percentile(1,[1,2,2,3],'lower')==87.5

def test_insufficient_spc():assert not spc([10]*19)['eligible']
def test_spc_constant_series():
    assert not spc([10]*20)['eligible']
    r=spc([10]*20,analyst_reviewed=True,stable_definition=True,independent_observations=True);assert r['eligible'] and r['lower']==r['upper']==r['center']==10
