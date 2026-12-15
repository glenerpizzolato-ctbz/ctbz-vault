#!/usr/bin/env python3
"""Regressão das permissões por consumer de um serviço no Kong (kong-config).

  probe: sondas ativas (sem chave, chave inválida, chave de um consumer) contra cada rota do serviço.
  logs:  tráfego real de cada consumer no log do Kong, classificado pelas rotas do YAML.

Uso:
  kong_consumers.py probe --env dev [--service bots-api] [--key-file F --key-var V] [--consumer C]
  kong_consumers.py logs  --env prd [--service bots-api] [--since 2026-12-11T21:13:00Z] [--until ...] [--writes-only] [--file YAML do MR]

Lê o YAML do origin/master de ~/repositories/kong-config (ou --file). Nunca imprime chaves.
Relatório em ~/Downloads/skills/test-kong-consumer-permissions/.
"""
import argparse, collections, datetime as dt, json, os, re, subprocess, sys, time, urllib.error, urllib.request
import yaml

REPO = os.path.expanduser('~/repositories/kong-config')
OUT = os.path.expanduser('~/Downloads/skills/test-kong-consumer-permissions')
GCP = {'dev': ('contabilizei-dev-01', 'kong-dev'), 'prd': ('contabilizei-prod-01', 'kong')}
KEY_HEADER_DEFAULT = 'x-ctbz-api-gateway-token'
SAFE = ('GET', 'HEAD')
BOTS_API_KEYS = (os.path.expanduser('~/repositories/bots-api/docs/bruno/.env'), {'dev': 'DECK_BRUNO_EXPERTS_TO_BOTS_API_dev', 'prd': 'DECK_BRUNO_EXPERTS_TO_BOTS_API_prod'})


def sh(*cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def load_config(env, service, file=None):
    if file:
        text = open(file).read()
    else:
        sh('git', '-C', REPO, 'fetch', '-q', 'origin')
        names = [n for n in sh('git', '-C', REPO, 'ls-tree', '-r', '--name-only', 'origin/master', env + '/').split()
                 if re.search(rf'/{re.escape(service)}/{re.escape(service)}\.ya?ml$', n)]
        if len(names) != 1:
            sys.exit(f'YAML do serviço {service} em {env}/ não encontrado (ou ambíguo): {names}')
        text = sh('git', '-C', REPO, 'show', f'origin/master:{names[0]}')
    doc = yaml.safe_load(text)
    svc = next(s for s in doc['services'] if s['name'] == service)
    prefix = next((p['config']['path_prefix'] for p in svc.get('plugins', []) if p['name'] == 'path-prefix'), '')
    routes = []
    for r in svc['routes']:
        plugins = {p['name']: p.get('config', {}) for p in r.get('plugins', [])}
        routes.append({
            'name': r['name'], 'paths': r['paths'], 'methods': r.get('methods') or [], 'hosts': r.get('hosts', []),
            'prio': r.get('regex_priority', 0),
            'allow': set(plugins.get('acl', {}).get('allow', [])) if 'acl' in plugins else None,
            'key_header': (plugins.get('key-auth', {}).get('key_names') or [None])[0] if 'key-auth' in plugins else None,
        })
    consumers = {c['username']: {a['group'] for a in c.get('acls', [])} for c in doc.get('consumers', [])}
    return routes, consumers, prefix


def match(routes, method, path):
    """Roteamento do Kong (traditional_compatible): regex por regex_priority, depois o prefixo mais longo."""
    regex = sorted(((r, p[1:]) for r in routes for p in r['paths'] if p.startswith('~')), key=lambda x: -x[0]['prio'])
    for r, p in regex:
        if method in r['methods'] and re.match(p, path):
            return r
    best = max(((len(p), r) for r in routes for p in r['paths']
                if not p.startswith('~') and method in r['methods'] and path.startswith(p)), default=None, key=lambda x: x[0])
    return best[1] if best else None


def allowed(route, groups):
    return route['allow'] is None or bool(route['allow'] & groups)


def sample_path(p):
    if not p.startswith('~'):
        return p
    s = p[1:].lstrip('^').rstrip('$')
    while re.search(r'\([^()]*\)\?', s):
        s = re.sub(r'\([^()]*\)\?', '', s)
    return s.replace('[^/]+', 'regressao').replace('[0-9]+', '1')


def call(url, method, headers):
    req = urllib.request.Request(url, method=method, headers={'User-Agent': 'curl/8.5.0', **headers},
                                 data=b'{}' if method not in SAFE else None)
    if method not in SAFE:
        req.add_header('Content-Type', 'application/json')
    try:
        resp = urllib.request.urlopen(req, timeout=30)
    except urllib.error.HTTPError as e:
        resp = e
    body = resp.read()[:300].decode('utf-8', 'replace')
    h = {k.lower(): v for k, v in resp.headers.items()}
    return {'status': resp.status, 'route': h.get('x-kong-route-matched'),  # o Kong de prd não manda o header
            'upstream': 'x-kong-upstream-latency' in h,
            'request_id': h.get('x-kong-request-id', ''), 'body': re.sub(r'\s+', ' ', body)[:120]}


def gcloud_logs(env, extra, since, until, limit):
    project, ns = GCP[env]
    flt = f'resource.labels.namespace_name="{ns}" AND timestamp>="{since}"' + (f' AND timestamp<"{until}"' if until else '') + ' AND ' + extra
    out = sh('gcloud', 'logging', 'read', flt, '--project', project, f'--limit={limit}', '--format=json(timestamp,jsonPayload.consumer,jsonPayload.method,jsonPayload.uri,jsonPayload.status,jsonPayload.upstream_status,jsonPayload.upstream_uri,jsonPayload.request_id)')
    return [{'ts': e.get('timestamp'), **e.get('jsonPayload', {})} for e in json.loads(out or '[]')]


def read_key(env, service, key_file, key_var):
    if not key_file and service == 'bots-api':
        key_file, key_var = BOTS_API_KEYS[0], key_var or BOTS_API_KEYS[1][env]
    if not key_file or not key_var:
        return None
    for line in open(key_file):
        k, _, v = line.strip().partition('=')
        if k == key_var:
            return v.strip().strip('"\'')
    sys.exit(f'{key_var} não encontrada em {key_file}')


def write_report(name, lines):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    open(path, 'w').write('\n'.join(lines) + '\n')
    return path


def whoami(env, url, header, key):
    """Dono da chave: faz uma chamada GET e procura o request_id no log do Kong."""
    rid = call(url, 'GET', {header: key})['request_id']
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=15)).strftime('%Y-%m-%dT%H:%M:%SZ')
    for _ in range(10):
        time.sleep(15)
        hits = [h.get('consumer') for h in gcloud_logs(env, f'jsonPayload.request_id="{rid}"', since, None, 5) if h.get('consumer')]
        if hits:
            return hits[0]
    sys.exit('não achei no log o consumer da chave; rode de novo com --consumer')


def probe(a):
    routes, consumers, prefix = load_config(a.env, a.service, a.file)
    host = next(h for r in routes for h in r['hosts'] if 'contabilizei.com' in h)
    key = read_key(a.env, a.service, a.key_file, a.key_var)
    header = next((r['key_header'] for r in routes if r['key_header']), KEY_HEADER_DEFAULT)
    catch_all = any(p == prefix for r in routes for p in r['paths'] if not p.startswith('~'))
    cases = []  # (descrição, método, path, headers, rota esperada, tipo)
    for r in routes:
        path = sample_path(next(p for p in r['paths']))
        method = next((m for m in r['methods'] if m in SAFE), r['methods'][0])
        sim = match(routes, method, path)
        assert sim is r, f'sonda de {r["name"]} ({method} {path}) cairia em {sim and sim["name"]}: ajustar sample_path'
        if r['key_header'] is None:
            cases.append((r['name'], method, path, {}, r['name'], 'sem-auth'))
            continue
        cases.append((r['name'], method, path, {}, r['name'], 'sem-chave'))
        cases.append((r['name'], method, path, {header: 'chave-invalida-regressao'}, r['name'], 'chave-invalida'))
        if key:
            cases.append((r['name'], method, path, {header: key}, r['name'], 'com-chave'))
    consumer = a.consumer
    if key and not consumer:
        # rota com key-auth: um path não mapeado dá 404 antes da autenticação e não deixa consumer no log
        auth = next(c for c in cases if c[5] == 'com-chave' and c[1] in SAFE)
        consumer = whoami(a.env, f'https://{host}{auth[2]}', header, key)
    groups = consumers.get(consumer, set())
    if key:
        cases.append(('(path não mapeado)', 'GET', prefix + '/__regressao__', {header: key}, None, 'nao-mapeado'))
    results = []
    for desc, method, path, headers, exp_route, kind in cases:
        r = next((x for x in routes if x['name'] == desc), None)
        # escrita com chave só vai quando o esperado é o 403 do Kong (não chega ao serviço), e nunca em prd
        if kind == 'com-chave' and method not in SAFE and (a.env == 'prd' or allowed(r, groups)):
            results.append((desc, method, path, kind, exp_route, None))
            continue
        results.append((desc, method, path, kind, exp_route, call(f'https://{host}{path}', method, headers)))
    groups = consumers.get(consumer, set())
    rows, fails = [], []
    for desc, method, path, kind, exp_route, res in results:
        r = next((x for x in routes if x['name'] == desc), None)
        if res is None:
            rows.append((desc, method, path, kind, 'pulado (escrita que chegaria ao serviço)', '-', '-', 'n/a'))
            continue
        if kind == 'sem-auth':
            exp = 'chega ao serviço'; ok = res['upstream'] and res['route'] in (None, exp_route)
        elif kind in ('sem-chave', 'chave-invalida'):
            exp = '401 do Kong'; ok = res['status'] == 401 and not res['upstream']
        elif kind == 'com-chave':
            if allowed(r, groups):
                exp = 'chega ao serviço'; ok = res['upstream'] and res['route'] in (None, exp_route)
            else:
                exp = '403 do Kong'; ok = res['status'] == 403 and not res['upstream']
        else:
            exp_route = match(routes, 'GET', path)['name'] if catch_all else ''
            exp = f'cai na {exp_route}' if catch_all else '404 do Kong (sem rota)'
            ok = (res['upstream'] and res['route'] in (None, exp_route)) if catch_all else (res['status'] == 404 and not res['upstream'])
        got = f"{res['status']} {'serviço' if res['upstream'] else 'Kong'}"
        rows.append((desc, method, path, kind, exp, got, res['route'] or '-', 'OK' if ok else 'FALHOU'))
        if not ok:
            fails.append(f"- `{desc}` {kind}: esperado {exp}, veio {got} rota={res['route'] or '-'} ({res['body']})")
    now = dt.datetime.now().strftime('%Y-%m-%d %H:%M')
    total = sum(1 for r in rows if r[-1] != 'n/a')
    passed = sum(1 for r in rows if r[-1] == 'OK')
    lines = [f'# Sondas do Kong: {a.service} em {a.env} ({now})', '',
             f'- Host: `{host}` · chave de: `{consumer or "(nenhuma)"}` · grupos: {", ".join(sorted(groups)) or "-"}',
             f'- **{passed} de {total} sondas passaram**' + (f' ({len(rows) - total} puladas: escrita que chegaria ao serviço)' if total < len(rows) else ''), '',
             '| Rota (simulada) | Método | Path | Caso | Esperado | Veio | x-kong-route-matched¹ | Resultado |', '|---|---|---|---|---|---|---|---|']
    lines += ['| ' + ' | '.join(f'`{c}`' if i == 2 else str(c) for i, c in enumerate(row)) + ' |' for row in rows]
    lines += ['', '¹ O Kong só manda o header quando a chamada chega ao serviço; nos 401/403 dele a rota é a simulada pelo YAML.']
    if fails:
        lines += ['', '## Falhas', *fails]
    path = write_report(f'{dt.date.today()}-{a.service}-{a.env}-probe.md', lines)
    print('\n'.join(lines[:4]))
    print('\n'.join(fails) or 'Todas as sondas passaram.')
    print('relatório:', path)


def norm(uri):
    return re.sub(r'/(?=[^/]*[0-9])[^/]{3,}', '/{id}', uri)


def logs(a):
    routes, consumers, prefix = load_config(a.env, a.service, a.file)
    since = a.since or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M:%SZ')
    flt = f'jsonPayload.uri:"{prefix}/"' + (' AND NOT jsonPayload.method=("GET" OR "HEAD" OR "OPTIONS")' if a.writes_only else '') + ''.join(f' AND NOT jsonPayload.uri:"{x}"' for x in a.exclude_uri)
    entries = gcloud_logs(a.env, flt, since, a.until, a.limit)
    catch_all = next((r['name'] for r in routes for p in r['paths'] if p == prefix), None)
    stats = collections.defaultdict(lambda: collections.Counter())
    by_route = collections.defaultdict(collections.Counter)
    problems, fase2, predicted = collections.Counter(), collections.Counter(), collections.Counter()
    bad_upstream = 0
    for e in entries:
        method, uri = e.get('method', ''), (e.get('uri') or '').split('?')[0]
        st, up, c = int(e.get('status') or 0), e.get('upstream_status') or '', e.get('consumer') or '(sem consumer)'
        r = match(routes, method, uri)
        rname = r['name'] if r else '(sem rota)'
        if r and r['key_header'] is None:
            continue  # rota sem key-auth (ex: /bff): fora do escopo do consumer
        kong = not up and st in (401, 403, 404)
        cls = f'kong-{st}' if kong else ('2xx/3xx' if st < 400 else ('4xx-serviço' if st < 500 else '5xx'))
        stats[c][cls] += 1
        if up and prefix and (e.get('upstream_uri') or '').startswith(prefix + '/'):
            bad_upstream += 1
        if r and c in consumers and not allowed(r, consumers[c]):
            stats[c]['previsto-403'] += 1
            predicted[(c, method, norm(uri), rname)] += 1
        by_route[c][rname] += 1
        if c != '(sem consumer)' and kong:
            problems[(c, method, norm(uri), st)] += 1
        if catch_all and rname == catch_all and c != '(sem consumer)':
            fase2[(c, method, norm(uri))] += 1
    now = dt.datetime.now().strftime('%Y-%m-%d %H:%M')
    truncated = len(entries) >= a.limit
    cols = ['2xx/3xx', '4xx-serviço', '5xx', 'kong-401', 'kong-403', 'kong-404', 'previsto-403']
    lines = [f'# Regressão pelo log do Kong: {a.service} em {a.env} ({now})', '',
             f'- Janela: `{since}` a `{a.until or "agora"}` · {len(entries)} chamadas S2S' + (' (só escritas)' if a.writes_only else '') + (f' · sem URIs com {", ".join(a.exclude_uri)}' if a.exclude_uri else '') + (f' · **truncado no limite de {a.limit}**' if truncated else ''),
             f'- Consumers no YAML: {len(consumers)} · com tráfego na janela: {len([c for c in stats if c in consumers])}',
             f'- **Bloqueios do Kong (401/403/404) em consumers conhecidos: {sum(problems.values())}**',
             f'- **Chamadas que o YAML do origin/master nega (previsto-403): {sum(predicted.values())}** (se o deploy já foi aplicado, devem ser iguais aos kong-403)',
             f'- Chamadas que chegaram ao serviço com `{prefix}` no `upstream_uri`: {bad_upstream}', '',
             '| Consumer | Grupos | ' + ' | '.join(cols) + ' | Rotas (simuladas) |', '|---|---|' + '---|' * len(cols) + '---|']
    for c in sorted(set(consumers) | set(stats)):
        g = ', '.join(sorted(x.removeprefix(a.service + '-') for x in consumers.get(c, set()) if x != a.service)) or '-'
        rs = ', '.join(f'{k.removeprefix(a.service + ".").removesuffix(".route")} {v}' for k, v in by_route[c].most_common())
        lines.append(f'| `{c}` | {g} | ' + ' | '.join(str(stats[c][k]) for k in cols) + f' | {rs or "sem tráfego"} |')
    if problems:
        lines += ['', '## Bloqueios do Kong em consumers conhecidos', '', '| Consumer | Método | URI | Status | Qtd |', '|---|---|---|---|---|']
        lines += [f'| `{c}` | {m} | `{u}` | {s} | {n} |' for (c, m, u, s), n in problems.most_common()]
    if predicted:
        lines += ['', '## Negadas pelo YAML (previsto-403)', '', '| Consumer | Método | URI | Rota | Qtd |', '|---|---|---|---|---|']
        lines += [f'| `{c}` | {m} | `{u}` | {r} | {n} |' for (c, m, u, r), n in predicted.most_common(40)]
    if fase2:
        lines += ['', f'## Ainda na rota catch-all `{catch_all}` (viram 404 na Fase 2)', '', '| Consumer | Método | URI | Qtd |', '|---|---|---|---|']
        lines += [f'| `{c}` | {m} | `{u}` | {n} |' for (c, m, u), n in fase2.most_common(40)]
    path = write_report(f'{dt.date.today()}-{a.service}-{a.env}-logs.md', lines)
    print('\n'.join(lines))
    print('relatório:', path)


def selftest():
    routes = [{'name': 'catch', 'paths': ['/s'], 'methods': ['GET', 'POST'], 'prio': 0, 'allow': {'s'}, 'key_header': 'k', 'hosts': []},
              {'name': 'rx', 'paths': ['~/s/a/[^/]+$'], 'methods': ['GET'], 'prio': 10, 'allow': {'s-a'}, 'key_header': 'k', 'hosts': []},
              {'name': 'pre', 'paths': ['/s/b'], 'methods': ['GET'], 'prio': 0, 'allow': {'s-b'}, 'key_header': 'k', 'hosts': []}]
    assert match(routes, 'GET', '/s/a/1')['name'] == 'rx'
    assert match(routes, 'GET', '/s/a/1/x')['name'] == 'catch'
    assert match(routes, 'GET', '/s/b/x')['name'] == 'pre'
    assert match(routes, 'POST', '/s/b')['name'] == 'catch'
    assert match(routes, 'GET', '/t') is None
    assert norm('/s/v1/business-hours/ATIVACAO_MIGRACAO/status') == '/s/v1/business-hours/ATIVACAO_MIGRACAO/status'
    assert norm('/s/empresa/12345678000190') == '/s/empresa/{id}'
    assert sample_path('~/s/c(/[^/]+(/d)?)?$') == '/s/c'
    assert sample_path('~/s/a/[^/]+$') == '/s/a/regressao'
    assert not allowed(routes[1], {'s'}) and allowed(routes[1], {'s', 's-a'})
    print('selftest ok')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('probe', 'logs'):
        p = sub.add_parser(name)
        p.add_argument('--env', choices=['dev', 'prd'], required=True)
        p.add_argument('--service', default='bots-api')
        p.add_argument('--file', help='YAML local em vez do origin/master')
    sub.choices['probe'].add_argument('--key-file')
    sub.choices['probe'].add_argument('--key-var')
    sub.choices['probe'].add_argument('--consumer', help='dono da chave, se já souber (pula a busca no log)')
    sub.choices['logs'].add_argument('--since', help='ISO UTC; padrão: últimas 24h')
    sub.choices['logs'].add_argument('--until')
    sub.choices['logs'].add_argument('--limit', type=int, default=50000)
    sub.choices['logs'].add_argument('--writes-only', action='store_true', help='só POST/PUT/PATCH/DELETE: permite janela longa (escritas raras)')
    sub.choices['logs'].add_argument('--exclude-uri', action='append', default=[], help='trecho de URI a ignorar (repetível), para tirar o tráfego de alto volume da janela longa')
    sub.add_parser('selftest')
    a = ap.parse_args()
    {'probe': probe, 'logs': logs, 'selftest': lambda _: selftest()}[a.cmd](a)
