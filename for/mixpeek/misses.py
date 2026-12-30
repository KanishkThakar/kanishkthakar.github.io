"""How were MomentBench's published wrong answers wrong? Offline. Usage: python3 misses.py <momentbench clone> [out.json]
Film, aerospace and robotics, v0.2.5 primary groups. Only queries that have a right answer. Checks itself against the published Recall@1."""
import collections, glob, json, sys
R = sys.argv[1].rstrip('/')
gold = {}
for f in glob.glob(R + '/data/queries/scored/*.json'):
    d = json.load(open(f))
    for q in d if isinstance(d, list) else d['queries']: gold[q['query_id']] = q
board = json.load(open(R + '/docs/leaderboard.json'))
runs = {json.load(open(f))['run_id']: f for f in glob.glob(R + '/data/results/agentic-v0.2.5/record/*/*.json')}
def iou(p, g):
    if p['asset_id'] != g['asset_id']: return 0
    i = max(0, min(p['t_out'], g['t_out']) - max(p['t_in'], g['t_in'])); u = p['t_out'] - p['t_in'] + g['t_out'] - g['t_in'] - i
    return i / u if u > 0 else 0
def kind(q, t):
    if t['hit_at_1']: return 'right', None
    if not t['moments']: return ('no answer' if t['outcome'] == 'submitted' else 'failed'), None
    p = t['moments'][0]; g = max(q['gold_moments'], key=lambda g: (iou(p, g), g['asset_id'] == p['asset_id']))
    if iou(p, g) > 0: return 'bad cut', (p, g)
    return ('wrong moment' if p['asset_id'] in {x['asset_id'] for x in q['gold_moments']} else 'wrong video'), None
if __name__ == '__main__':
    rows = []; total = collections.Counter(); cuts = []
    print(json.dumps(board['groups'])[:900])
    for rid, f in sorted(runs.items(), key=lambda x: x[1]):
        d = json.load(open(f)); c = collections.Counter(); n = 0; rs = 0
        for t in d['trials']:
            q = gold.get(t['query_id'])
            if not q or not q['gold_moments']: continue
            k, x = kind(q, t); c[k] += 1; n += 1
            if x: cuts.append((d['model_id'], q['query_id'], *x))
        print(f.split('record/')[1][:52], d['model_id'], n, dict(c), 'R@1', round(100 * c['right'] / n, 1) if n else None, d.get('identity', {}).get('condition'))
