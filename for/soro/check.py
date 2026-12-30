"""Runs a real local WordPress (WordPress Playground) and publishes through Soro's plugin, before and after the patch.
Usage: python3 check.py <dir with soro-seo/, fixed/, aioseo5/, aioseo4/>"""
import json, os, pathlib, shutil, subprocess, sys, tempfile
D = pathlib.Path(sys.argv[1]).resolve(); HERE = pathlib.Path(__file__).resolve().parent; bad = n = 0
def run(soro, aio, shim=True):
    t = pathlib.Path(tempfile.mkdtemp())
    for f in ('run.php', 'shim.php'): shutil.copy(HERE / f, t / f)
    if not shim: (t / 'shim.php').write_text('<?php // left out: every save by All in One SEO fails')
    s = [{"step": "activatePlugin", "pluginPath": "/wordpress/wp-content/plugins/soro-seo/soro-seo.php"}]
    if aio: s.insert(0, {"step": "activatePlugin", "pluginPath": "/wordpress/wp-content/plugins/all-in-one-seo-pack/all_in_one_seo_pack.php"})
    s.append({"step": "runPHP", "code": "<?php require '/test/run.php'; file_put_contents('/test/done.txt', ob_get_contents());"})
    (t / 'bp.json').write_text(json.dumps({"preferredVersions": {"php": "8.3", "wp": "latest"}, "steps": s}))
    c = ['npx', '--yes', '@wp-playground/cli@latest', 'run-blueprint', f'--blueprint={t}/bp.json', f'--mount={D/soro}:/wordpress/wp-content/plugins/soro-seo', f'--mount={t}:/test']
    if aio: c.append(f'--mount={D/aio}:/wordpress/wp-content/plugins/all-in-one-seo-pack')
    r = subprocess.run(c, capture_output=True, text=True)
    p = t / 'done.txt'
    return p.read_text() if p.exists() else 'NO RESULT ' + (r.stdout + r.stderr)[-400:]
def ok(m, x):
    global bad, n; n += 1; bad += not x; print('PASS' if x else 'FAIL', m)
TAG = '<meta name="description" content="DESCRIPTION-FROM-SORO'
for aio in ('aioseo5', 'aioseo4'):
    o, f = run('soro-seo', aio), run('fixed', aio)
    ver = f.split('AIOSEO ')[1].split()[0]
    ok(f'{ver}: today the page does not show the description Soro sent', TAG not in o and 'STATUS 201' in o)
    ok(f'{ver}: with the patch it does', TAG in f)
    ok(f'{ver}: sending the article again makes no second post', 'AGAIN [true,true]' in f)
    ok(f'{ver}: an article with no SEO fields still goes in', 'PLAIN 201' in f)
    ok(f'{ver}: edit link was empty, now it is there', 'EDIT null' in o and 'action=edit' in f)
    if aio == 'aioseo5': ok(f'{ver}: focus keyword saved in the table', '"focus_keyword":"repot a fern"' in f and '"focus_keyword"' not in o)
f = run('fixed', 'aioseo5', shim=False); ok('if All in One SEO cannot save, the article is still published', 'STATUS 201' in f and TAG not in f)
f = run('fixed', None); ok('without All in One SEO, the article is still published', 'STATUS 201' in f and 'AGAIN [true,true]' in f)
print(n - bad, 'of', n, 'pass'); sys.exit(bool(bad))
