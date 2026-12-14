"""Acquire immutable CMS distributions; never overwrite a content-addressed snapshot."""
from tempfile import mkdtemp, NamedTemporaryFile
from urllib.parse import urlparse
from etl.contracts import preflight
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


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile('w', dir=path.parent, delete=False) as temp:
        json.dump(value, temp, indent=2)
    Path(temp.name).replace(path)


def measure_periods(path):
    keys = set()
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            mid = row.get('Measure ID') or row.get('HCAHPS Measure ID') or row.get('Measure Name')
            if mid or row.get('Fiscal Year'):
                keys.add((mid or 'program', row.get('Start Date',''), row.get('End Date',''), row.get('Fiscal Year','')))
    return keys


def main(refresh=False):
    start = time.perf_counter()
    sources = json.loads((ROOT/'etl/sources.json').read_text())
    pinned = {m['id']:m for m in json.loads((ROOT/'provenance/manifest.json').read_text())}
    ids = [d['identifier'] for d in sources]
    if set(ids) != set(pinned) or len(ids) != len(pinned):
        raise ValueError('Configured sources differ from provenance')
    target = ROOT
    if refresh:
        matches = [d for d in json.loads(get(CATALOG)) if d['identifier'] in pinned]
        if sorted(d['identifier'] for d in matches) != sorted(ids):
            raise ValueError('Catalog changed the configured dataset set')
        sources = sorted(matches, key=lambda d: ids.index(d['identifier']))
        (ROOT/'work').mkdir(exist_ok=True)
        target = Path(mkdtemp(prefix='refresh-', dir=ROOT/'work'))
        print('Review only:', target.relative_to(ROOT), flush=True)
        write_json(target/'etl/sources.json', sources)
    manifests, changes = [], []
    for d in sources:
        key = d['identifier']
        old = pinned[key]
        url = next(x['downloadURL'] for x in d['distribution'] if x.get('mediaType')=='text/csv')
        parsed = urlparse(url)
        if parsed.scheme != 'https' or parsed.netloc != 'data.cms.gov':
            raise ValueError(f'Unreviewed distribution host for {key}')
        previous = ROOT / old['path']
        cached = not refresh and previous.is_file()
        data = previous.read_bytes() if cached else get(url)
        digest = hashlib.sha256(data).hexdigest()
        if not refresh and digest != old['sha256']:
            raise ValueError(f'Review required for {key}. Stage updates with --refresh.')
        directory = target/'data/raw'/key/digest
        directory.mkdir(parents=True, exist_ok=True)
        dest = directory/'source.csv'
        if not dest.exists():
            with dest.open('xb') as f:
                f.write(data)
        if hashlib.sha256(dest.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Raw integrity failure for {key}')
        reader = csv.reader(io.StringIO(data.decode('utf-8-sig'),newline=''))
        columns = next(reader)
        rows = sum(1 for _ in reader)
        m = {'id':key,'title':d['title'],'url':url,'landing_page':d['landingPage'],
             'modified':d.get('modified'),'released':d.get('released'),
             'retrieved_at':datetime.now(timezone.utc).isoformat(),'sha256':digest,
             'bytes':len(data),'rows':rows,'columns':columns,'path':str(dest.relative_to(target))}
        if not refresh:
            if any(m[k]!=old[k] for k in ('url','rows','columns','path','bytes','released','landing_page')):
                raise ValueError(f'Distribution metadata changed for {key}')
            # Preserve the publication snapshot's retrieval time for reproducible builds.
            m = old
        if refresh:
            diff = {k:[old.get(k),m[k]] for k in m if k!='retrieved_at' and old.get(k)!=m[k]}
            if digest != old['sha256']:
                if not previous.exists() or hashlib.sha256(previous.read_bytes()).hexdigest()!=old['sha256']:
                    raise ValueError('Restore pinned inputs before comparing candidate periods')
                before, after = measure_periods(previous), measure_periods(dest)
                diff.update(removed=sorted(before-after), added=sorted(after-before))
            if diff:
                changes.append({'dataset':key,'changes':diff})
        if not (directory/'manifest.json').exists():
            write_json(directory/'manifest.json',m)
        manifests.append(m)
        print(key,rows,len(data),flush=True)
    if refresh:
        write_json(target/'changes.json', changes)
        write_json(target/'provenance/manifest.json', manifests)
    preflight(target, manifests)
    out = target/'data/processed'
    write_json(out/'manifest.json', manifests)
    write_json(out/'acquisition.json', {'duration_seconds':round(time.perf_counter()-start,3),
               'datasets':len(manifests),'source_rows':sum(m['rows'] for m in manifests),
               'verified_at':datetime.now(timezone.utc).isoformat()})
    return target


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--refresh',action='store_true',help='stage a separate review directory under work/')
    main(parser.parse_args().refresh)
