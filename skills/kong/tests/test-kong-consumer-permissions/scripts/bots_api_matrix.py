"""Matriz E2E do bots-api no Kong: cada endpoint do serviço x rota do Kong x consumer, + sondas ao vivo em dev."""
import os, sys, subprocess, importlib.util, collections, yaml, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kong_consumers as K
import os, re
REPO = K.REPO; E2E = K.OUT; os.makedirs(E2E, exist_ok=True)
if len(sys.argv) < 4: sys.exit('uso: bots_api_matrix.py <dev|prd> <consumer dono da chave> <sha do merge no kong-config>')
env, MERGE = sys.argv[1], sys.argv[3]
def endpoints():
    files=subprocess.run(['git','-C',os.path.expanduser('~/repositories/bots-api'),'grep','-l','url:','origin/HEAD','--','src/**/*.ts'],capture_output=True,text=True).stdout.split()
    out=set()
    for f in files:
        if 'spec' in f or 'test' in f: continue
        path=f.split(':',1)[1]
        t=subprocess.run(['git','-C',os.path.expanduser('~/repositories/bots-api'),'show',f'origin/HEAD:{path}'],capture_output=True,text=True).stdout
        for m in re.finditer(r'route\(\{(.{0,400}?)\}', t, re.S):
            b=m.group(1); u=re.search(r"url:\s*'([^']+)'",b); me=re.search(r"method:\s*'([A-Z]+)'",b)
            if u and me: out.add((me.group(1),u.group(1),path))
    return sorted((m, u) for m, u, _ in out if not u.startswith('/bff'))

def cfg(ref):
    names = [n for n in K.sh('git', '-C', REPO, 'ls-tree', '-r', '--name-only', ref, env + '/').split() if n.endswith('/bots-api/bots-api.yml')]
    t = K.sh('git', '-C', REPO, 'show', f'{ref}:{names[0]}'); open(f'{E2E}/{env}-{ref[:8]}.yml', 'w').write(t)
    return K.load_config(env, 'bots-api', f'{E2E}/{env}-{ref[:8]}.yml')

new_routes, consumers, prefix = cfg(MERGE)
old_routes, old_consumers, _ = cfg(MERGE + '^1')
eps = [list(x) for x in endpoints()] + [['GET', '/shared/v1/datetime/now'], ['GET', '/healthz']]
sub = {':cnpj': '00000000000000', ':flow': 'AIDA', ':weekday': 'monday', ':date': '2026-12-25'}
def concrete(p):
    for k, v in sub.items(): p = p.replace(k, v)
    return '/'.join('regressao' if s.startswith(':') else s for s in p.split('/'))
short = lambda r: r['name'].removeprefix('bots-api.').removesuffix('.route') if r else '— (404)'
rows = []
for m, p in eps:
    path = prefix + concrete(p)
    o, n = K.match(old_routes, m, path), K.match(new_routes, m, path)
    who = sorted(c for c, g in consumers.items() if n and K.allowed(n, g)) if n and n['key_header'] else []
    rows.append((m, p, path, o, n, who))
# sondas ao vivo
key = K.read_key(env, 'bots-api', None, None); hdr = K.KEY_HEADER_DEFAULT
owner = sys.argv[2]; groups = consumers[owner]
host = next(h for r in new_routes for h in r['hosts'] if 'contabilizei.com' in h)
live = []
for m, p, path, o, n, who in rows:
    if n and n['key_header'] is None:
        live.append(None); continue
    allowed = bool(n) and K.allowed(n, groups)
    if allowed and (m not in K.SAFE or env == 'prd'):
        live.append(('pulado', '', '')); continue
    exp = ('serviço' if allowed else '403 Kong') if n else '404 Kong'
    r1 = K.call(f'https://{host}{path}', m, {hdr: key})
    got = f"{r1['status']} {'serviço' if r1['upstream'] else 'Kong'}"
    okk = (r1['upstream'] if exp == 'serviço' else (str(r1['status']) == exp.split()[0] and not r1['upstream']))
    r0 = K.call(f'https://{host}{path}', 'GET' if m in K.SAFE else m, {}) if env != 'prd' or m in K.SAFE else None
    exp0 = '401 Kong' if n else '404 Kong'
    got0 = f"{r0['status']} {'serviço' if r0['upstream'] else 'Kong'}" if r0 else 'pulado'
    ok0 = (r0['status'] == int(exp0.split()[0]) and not r0['upstream']) if r0 else True
    live.append((('OK' if okk and ok0 else 'FALHOU'), f'{exp} / {got}', f'{exp0} / {got0}'))
L = [f'# Matriz E2E do bots-api no Kong ({env}, {dt.datetime.now():%Y-%m-%d %H:%M})', '',
     f'- YAML depois do merge (`{MERGE[:8]}`) comparado com o anterior (`{MERGE[:8]}^1`).',
     f'- Sondas ao vivo em `{host}` com a chave do `{owner}` e sem chave.', '',
     '| Método | Endpoint do bots-api | Rota antes | Rota depois | Consumers com acesso depois | Com chave (esperado / veio) | Sem chave (esperado / veio) | Resultado |',
     '|---|---|---|---|---|---|---|---|']
for (m, p, path, o, n, who), lv in zip(rows, live):
    if lv is None: lv = ('n/a', 'rota sem key-auth', '')
    L.append(f'| {m} | `{p}` | {short(o)} | {short(n)} | {", ".join(c.removesuffix("-to-bots-api") for c in who) or "—"} | {lv[1]} | {lv[2]} | {lv[0]} |')
fails = [x for x in live if x and x[0] == 'FALHOU']
cnt = collections.Counter(x[0] for x in live if x)
L[3:3] = [f'- **Sondas: {cnt["OK"]} OK, {cnt["FALHOU"]} falharam, {cnt["pulado"]} puladas** (escrita que chegaria ao serviço com a chave usada)',
          f'- Endpoints na catch-all antes: {sum(1 for r in rows if r[3] and r[3]["name"]=="bots-api.route")} · catch-all `bots-api.route` no YAML depois: {"SIM" if any(r["name"]=="bots-api.route" for r in new_routes) else "não"} · grupo `bots-api` em algum consumer: {"SIM" if any("bots-api" in g for g in consumers.values()) else "não"}',
          f'- Endpoints sem rota S2S depois (404 no Kong): {sum(1 for r in rows if not r[4])}']
# matriz consumer x rota
rn = [r for r in new_routes if r['allow'] is not None]
L += ['', '## Consumer × rota (depois)', '', '| Consumer | ' + ' | '.join(short(r) for r in rn) + ' |', '|---|' + '---|' * len(rn)]
for c in sorted(consumers):
    L.append(f'| `{c}` | ' + ' | '.join('✔' if K.allowed(r, consumers[c]) else '' for r in rn) + ' |')
open(f'{E2E}/{dt.date.today()}-bots-api-{env}-matrix.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[:8])); print('falhas:', fails)
