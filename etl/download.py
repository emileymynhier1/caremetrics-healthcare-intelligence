"""Acquire immutable CMS distributions; never overwrite a content-addressed snapshot."""
import argparse, csv, hashlib, io, json, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CATALOG = 'https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items'

def get(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=90) as response:
                return response.read()
        except Exception:
            if attempt == 2: raise
            time.sleep(2 ** attempt)

def main(refresh=False):
    start = time.perf_counter()
    source_path = ROOT/'etl/sources.json'
    sources = json.loads(source_path.read_text())
    if refresh:
        ids = {d['identifier'] for d in sources}
        sources = [d for d in json.loads(get(CATALOG)) if d['identifier'] in ids]
        if len(sources) != len(ids): raise ValueError('Catalog dropped a configured dataset')
        source_path.write_text(json.dumps(sources,indent=2))
    manifests=[]
    for d in sources:
        url=next(x['downloadURL'] for x in d['distribution'] if x.get('mediaType')=='text/csv')
        b=get(url); digest=hashlib.sha256(b).hexdigest()
        directory=ROOT/'data/raw'/d['identifier']/digest; directory.mkdir(parents=True,exist_ok=True)
        dest=directory/'source.csv'
        if not dest.exists():
            with dest.open('xb') as f: f.write(b)
        elif hashlib.sha256(dest.read_bytes()).hexdigest()!=digest: raise ValueError('Raw integrity failure')
        reader=csv.reader(io.StringIO(b.decode('utf-8-sig'))); columns=next(reader); rows=sum(1 for _ in reader)
        m={'id':d['identifier'],'title':d['title'],'url':url,'landing_page':d['landingPage'],'modified':d.get('modified'),'released':d.get('released'),'retrieved_at':datetime.now(timezone.utc).isoformat(),'sha256':digest,'bytes':len(b),'rows':rows,'columns':columns,'path':str(dest.relative_to(ROOT))}
        previous=directory/'manifest.json'
        if previous.exists():m=json.loads(previous.read_text())
        else:previous.write_text(json.dumps(m,indent=2))
        manifests.append(m); print(d['identifier'],rows,len(b),flush=True)
    out=ROOT/'data/processed';out.mkdir(exist_ok=True)
    (out/'manifest.json').write_text(json.dumps(manifests,indent=2))
    (out/'acquisition.json').write_text(json.dumps({'duration_seconds':round(time.perf_counter()-start,3),'datasets':len(manifests),'source_rows':sum(m['rows'] for m in manifests)},indent=2))
    print('Acquired',len(manifests),'datasets')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--refresh',action='store_true'); main(p.parse_args().refresh)
