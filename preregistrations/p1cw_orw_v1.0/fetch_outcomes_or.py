#!/usr/bin/env python3
"""P1C-W Stage 2: request Oregon fire sizes ONLY after the freeze and its public registration.
Adapted from P1C v1.4 fetch_outcomes.py; same guards and retrieval rules, for this folder's files.
  G1 every frozen file in this folder still has its frozen SHA-256;
  G2 the plan and FREEZE.json are downloaded now from the public viridis-canon commit given on the command line, and match;
  G3 no outcomes.csv exists yet (one fetch);
  R1 every requested fod_id comes back exactly once;
  R2 year, discovery date, latitude and longitude equal the frozen blind record;
  R3 every request is logged. If R1 or R2 fails, outcomes.csv is not written.
Usage: python3 fetch_outcomes_or.py COMMIT RAW_IGNITIONS_JSON [--check]"""
import csv, gzip, hashlib, io, json, os, re, sys, time, urllib.parse, urllib.request
PLAN = 'PREREGISTRATION_P1CW_ORW_v1.0.md'; FOLDER = 'preregistrations/p1cw_orw_v1.0'
SERVICE = 'https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_FireOccurrenceCurrentEdition_01/MapServer/0'
sha = lambda b: hashlib.sha256(b).hexdigest()
now = lambda: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def get(url, data=None):
    with urllib.request.urlopen(urllib.request.Request(url, data=data, headers={'User-Agent': 'viridis-p1c/1.1'}), timeout=180) as r:
        return r.read()


def guards(commit, raw):
    F = json.load(open('FREEZE.json'))
    for p, h in F['sha256'].items():
        if sha(open(p, 'rb').read()) != h:
            sys.exit(f'G1 FAIL: {p} changed after the freeze')
    if sha(open(raw, 'rb').read()) != F['raw_sha256']['raw/fpafod_ignitions_blind.json']:
        sys.exit('G1 FAIL: raw ignitions differ from the frozen file')
    if not re.fullmatch('[0-9a-f]{40}', commit):
        sys.exit('G2 FAIL: need a full commit id')
    dl = {}
    for f in (PLAN, 'FREEZE.json'):
        u = f'https://raw.githubusercontent.com/jdhart81/viridis-canon/{commit}/{FOLDER}/{f}'; b = get(u)
        if sha(b) != sha(open(f, 'rb').read()):
            sys.exit(f'G2 FAIL: the public {f} differs')
        dl[f] = dict(url=u, sha256=sha(b), at_utc=now())
    if os.path.exists('outcomes.csv'):
        sys.exit('G3 FAIL: outcomes.csv already exists')
    ids = [int(float(r['fod_id'])) for r in csv.DictReader(io.StringIO(gzip.open('predictors_blind.csv.gz', 'rt').read()))]
    print('guards passed: frozen files intact, public copy verified', len(ids), 'ids')
    return ids, dl


def main():
    commit, raw = sys.argv[1], sys.argv[2]
    ids, dl = guards(commit, raw)
    if '--check' in sys.argv:
        return
    blind = {int(float(f['attributes']['fod_id'])): f['attributes'] for f in json.load(open(raw))}
    log = open('outcome_requests.log', 'a'); rows = []
    for i in range(0, len(ids), 200):
        body = urllib.parse.urlencode(dict(where='fod_id IN (' + ','.join(map(str, ids[i:i + 200])) + ')', returnGeometry='false', f='json',
                                           outFields='fod_id,fire_size,fire_size_class,fire_year,discovery_date,latitude,longitude'))
        for k in range(4):
            try:
                log.write(f'{now()} POST {SERVICE}/query {body}\n'); log.flush()
                r = json.loads(get(SERVICE + '/query', body.encode())); feats = r['features']; break
            except Exception:
                if k == 3:
                    raise
                time.sleep(5 * (k + 1))
        rows += [f['attributes'] for f in feats]
    log.close(); got = [int(r['fod_id']) for r in rows]; bad = []
    if sorted(got) != sorted(ids):
        bad.append(f'R1: asked {len(ids)}, got {len(got)}')
    mism = [r['fod_id'] for r in rows if any(r[k] != blind[int(r['fod_id'])][k] for k in ('fire_year', 'discovery_date', 'latitude', 'longitude'))]
    if mism:
        bad.append(f'R2: {len(mism)} records differ')
    rec = dict(fetched_at_utc=now(), registration_commit=commit, g2_downloads=dl, requested=len(ids), received=len(got), problems=bad,
               log_sha256=sha(open('outcome_requests.log', 'rb').read()))
    if bad:
        json.dump(rec, open('OUTCOME_FETCH_FAILED.json', 'w'), indent=1); sys.exit('RETRIEVAL FAIL: ' + '; '.join(bad))
    with open('outcomes.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['fod_id', 'fire_size', 'fire_size_class'], extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    rec['outcomes_sha256'] = sha(open('outcomes.csv', 'rb').read()); json.dump(rec, open('OUTCOME_FETCH.json', 'w'), indent=1)
    print('outcomes fetched', len(rows))


if __name__ == '__main__':
    main()
