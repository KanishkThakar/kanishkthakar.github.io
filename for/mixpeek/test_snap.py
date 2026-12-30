"""Does snapping published answers to shot cuts help? Usage: python3 test_snap.py <momentbench clone> <folder with cuts_*.txt and dur_*.txt>"""
import sys, os, glob, json
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'misses.py')).read().split("if __name__")[0])
W = sys.argv[2]; CUTS = {}
for f in glob.glob(W + '/cuts_*.txt'):
    n = os.path.basename(f)[5:-4]; d = float(open(f'{W}/dur_{n}.txt').read()); c = sorted(float(x.strip(',')) for x in open(f).read().split() if x.strip(','))
    CUTS[n] = [0.0, *[x for x in c if 0.2 < x < d - 0.2], d]
def snap(p):
    c = CUTS.get(p['asset_id'])
    if not c: return p
    s = [(a, b) for a, b in zip(c, c[1:])]
    k = [x for x in s if (min(x[1], p['t_out']) - max(x[0], p['t_in'])) / (x[1] - x[0]) >= .5]
    if k: a, b = k[0][0], k[-1][1]
    else:
        m = (p['t_in'] + p['t_out']) / 2; h = [x for x in s if x[0] <= m < x[1]]
        if not h: return p
        a, b = h[0]
    return {**p, 't_in': a, 't_out': b}
hit = lambda p, q: any(iou(p, g) >= .5 for g in q['gold_moments'])
tot = [0, 0, 0, 0, 0]
primary = {r['run_id'] for g in board['groups'] for r in g['rows']}
print('model, answers scored, right before, right after, fixed, broken')
for rid, f in sorted(runs.items(), key=lambda x: x[1]):
    if '/film/' not in f: continue
    d = json.load(open(f)); n = b = a = fx = br = 0
    for t in d['trials']:
        q = gold.get(t['query_id'])
        if not q or not q['gold_moments'] or q['gold_moments'][0]['asset_id'] not in CUTS: continue
        n += 1; p = t['moments'][0] if t['moments'] else None
        x = bool(p) and hit(p, q); y = bool(p) and hit(snap(p), q); assert x == t['hit_at_1'] or not p, (rid, t['query_id'])
        b += x; a += y; fx += y and not x; br += x and not y
    tot = [i + j for i, j in zip(tot, (n, b, a, fx, br))]
    print(d['model_id'], rid[-8:], n, b, a, fx, br)
print('all', *tot)
