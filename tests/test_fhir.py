from copy import deepcopy
from backend.fhir_demo import SAMPLE,validate_bundle

def test_synthetic_sample():
    r=validate_bundle(SAMPLE);assert r['valid'];assert len(r['mapped'])==5;assert all(x['cms_link'] is None for x in r['mapped'])
def test_reject_unlabelled_resource():
    b=deepcopy(SAMPLE);del b['entry'][0]['resource']['meta'];assert not validate_bundle(b)['valid']
def test_reject_dangling_reference():
    b=deepcopy(SAMPLE);b['entry'][1]['resource']['subject']['reference']='Patient/missing';assert not validate_bundle(b)['valid']
def test_reject_data_collection_score():
    b=deepcopy(SAMPLE);b['entry'][4]['resource']['type']='data-collection';assert not validate_bundle(b)['valid']
def test_duplicate_resource():
    b=deepcopy(SAMPLE);b['entry'].append(b['entry'][0]);assert not validate_bundle(b)['valid']
def test_malformed_nested_resources_return_errors():
    from backend.fhir_demo import validate_bundle
    for body in [None, [], {'resourceType':'Bundle','type':'collection','entry':[]}, {'resourceType':'Bundle','type':'collection','entry':[{'resource':[]}]}, {'resourceType':'Bundle','type':'collection','entry':[{'resource':{'resourceType':[],'id':4}}]}]:
        assert validate_bundle(body)['valid'] is False
