#!/usr/bin/env python3
"""Lista as NFS-e de uma empresa na plataforma e no experts-nfs, e cruza as duas fontes.

Só leitura. Uso:
  nfse.py <cnpj> [--env prd|dev] [--de AAAA-MM] [--ate AAAA-MM] [--dia AAAA-MM-DD]
          [--fonte ambos|plataforma|experts] [--via experts-nfs|direto] [--autor] [--json]
  nfse.py --ticket <origemId> [...]   # resolve o CNPJ pelo log do experts-nfs

Fontes:
  plataforma  todas as notas da empresa, inclusive as emitidas direto na plataforma
              (--via experts-nfs: rota GET /v3/notas-fiscais/plataforma/:cnpj do Cloud Run,
              com o identity token do gcloud; --via direto: listar-paginado do
              importacao-notas-worker, com o token do SSO `sso_token_nfs_worker_<env>`).
  experts     tabela nota_fiscal do banco do experts-nfs (o que passou por ele: Copilot,
              AIDA, IA do WhatsApp, massivo, recorrente), com origem e origem_id (ticket).

O autor de cada nota (e-mail/telefone, no logAlteracoes) só sai com --autor: é dado pessoal,
não levar para Jira nem canal compartilhado.
"""
import argparse
import datetime as dt
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CLOUD_RUN = {
    'prd': 'https://experts-nfs-754947058455.us-central1.run.app',
    'dev': 'https://experts-nfs-416872398669.us-central1.run.app',
}
WORKER = {
    'prd': 'https://contabilizeiapp.appspot.com/nfse/rest/auth',
    'dev': 'https://contabilizeiapp-dev-02.appspot.com/nfse/rest/auth',
}
PROJECT = {'prd': 'contabilizei-experts-prd', 'dev': 'contabilizei-experts-dev'}
DB = {  # serviço do ~/.pg_service.conf (prd só leitura), porta e alias do proxy
    'prd': ('prd_experts_experts_nfs', 5445, 'sql_exp_prd'),
    'dev': ('dev_experts_experts_nfs', 5435, 'sql_exp_dev'),
}
BRUNO_ENV = os.path.expanduser('~/repositories/experts-bruno/plataforma-importacao-notas-worker/.env')


def die(msg):
    sys.exit(f'erro: {msg}')


def only_digits(s):
    return re.sub(r'\D', '', s or '')


def http_get(url, headers, timeout=180):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        corpo = e.read().decode(errors='replace')[:300]
        die(f'HTTP {e.code} em {url.split("?")[0]}: {corpo}')


def months(de, ate):
    """Janelas de até 12 meses (limite do listar-paginado), em (ano, mes) inclusivos."""
    ini = de[0] * 12 + de[1] - 1
    fim = ate[0] * 12 + ate[1] - 1
    if ini > fim:
        die('--de depois de --ate')
    out = []
    while fim >= ini:
        j = max(ini, fim - 11)
        out.append(((j // 12, j % 12 + 1), (fim // 12, fim % 12 + 1)))
        fim = j - 1
    return out


def ym(s):
    m = re.fullmatch(r'(\d{4})-(\d{2})', s)
    if not m:
        die(f'mês inválido: {s} (use AAAA-MM)')
    return int(m[1]), int(m[2])


# ---------- plataforma ----------

def plataforma_via_experts(env, cnpj, de, ate):
    tok = subprocess.run(['gcloud', 'auth', 'print-identity-token'], capture_output=True, text=True).stdout.strip()
    if not tok:
        die('sem identity token: rode `gcloud auth login`')
    notas = []
    for (a1, m1), (a2, m2) in months(de, ate):
        q = urllib.parse.urlencode({'start_month': m1, 'start_year': a1, 'end_month': m2, 'end_year': a2})
        notas += http_get(f'{CLOUD_RUN[env]}/v3/notas-fiscais/plataforma/{cnpj}?{q}', {'Authorization': f'Bearer {tok}'})
    return notas


def sso_token(env):
    var = f'sso_token_nfs_worker_{env}'
    if os.environ.get(var):
        return os.environ[var]
    if os.path.exists(BRUNO_ENV):
        for line in open(BRUNO_ENV):
            k, _, v = line.strip().partition('=')
            if k == var and v.strip().strip('"'):
                return v.strip().strip('"')
    die(f'sem `{var}` (variável de ambiente ou {BRUNO_ENV}). Gere o token do SSO (vault: apis/sso-token-dev-prd.md) '
        f'ou use --via experts-nfs, que não precisa dele.')


def plataforma_direto(env, cnpj, de, ate):
    tok = sso_token(env)
    notas = []
    for (a1, m1), (a2, m2) in months(de, ate):
        cursor = None
        for _ in range(50):
            p = {'anoInicial': a1, 'mesInicial': m1, 'anoFinal': a2, 'mesFinal': m2, 'pageSize': 100,
                 'incluirLink': 'false', 'auth_token': tok}
            if cursor:
                p['cursor'] = cursor
            d = http_get(f'{WORKER[env]}/notafiscal/listar-paginado/{cnpj}?{urllib.parse.urlencode(p)}', {})
            if not isinstance(d, dict) or not isinstance(d.get('notas'), list):
                die('listar-paginado respondeu sem `notas` (token inválido ou formato mudou)')
            notas += d['notas']
            cursor = d.get('cursor')
            if not cursor:
                break
    return notas


def parse_data(s):
    if isinstance(s, (int, float)):
        return dt.datetime.fromtimestamp(s / 1000, dt.timezone(dt.timedelta(hours=-3))).replace(tzinfo=None)
    try:
        return dt.datetime.strptime(s, '%d/%m/%Y %H:%M:%S')
    except (TypeError, ValueError):
        return None


def parse_log(html):
    """Primeira entrada do logAlteracoes: (autor, alteração, origem)."""
    txt = re.sub(r'<[^>]+>', '', html or '')
    m = re.search(r'\d{2}/\d{2}/\d{4} [\d:]+ - (\S+)\s*Alteração:\s*([^\n]+)(?:\s*Origem:\s*([^\n]+))?', txt)
    if not m:
        return '', '', ''
    return m[1].strip(), m[2].strip(), (m[3] or '').strip()


def norm_plataforma(n):
    situ = n.get('situacaoNota')
    autor, alteracao, origem = parse_log(n.get('logAlteracoes'))
    return {
        'id': str(n.get('id')),
        'numero': str(n.get('numero') or ''),
        'data': parse_data(n.get('dataEmissao')),
        'situacao': situ.get('id') if isinstance(situ, dict) else situ,
        'importada': bool(n.get('importada')),
        'origem_plataforma': origem or ('Importação' if n.get('importada') else alteracao),
        'autor': autor,
        'valor': n.get('valorServico'),
    }


# ---------- experts-nfs (banco) ----------

def port_open(port):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(('127.0.0.1', port)) == 0


def experts_db(env, cnpj, de, ate):
    service, port, alias = DB[env]
    started = False
    if not port_open(port):
        subprocess.run(['zsh', '-ic', f'_sql_proxy_start_alias {alias}'], capture_output=True)
        for _ in range(30):
            if port_open(port):
                break
            time.sleep(1)
        else:
            die(f'proxy {alias} não subiu na porta {port}')
        started = True
    try:
        ini = f'{de[0]}-{de[1]:02d}-01'
        a, m = ate
        fim = f'{a + (m == 12)}-{m % 12 + 1:02d}-01'
        sql = ("select coalesce(json_agg(t),'[]') from (select id, numero, status, origem, origem_id, \"idNotaGerada\" as id_plataforma, "
               "to_char(\"createdAt\" - interval '3 hours','YYYY-MM-DD HH24:MI') as criada, left(coalesce(erro,''),120) as erro "
               f"from nota_fiscal where \"cnpjEmissor\"='{cnpj}' and \"createdAt\" >= '{ini}'::timestamp + interval '3 hours' "
               f"and \"createdAt\" < '{fim}'::timestamp + interval '3 hours' order by \"createdAt\") t")
        r = subprocess.run(['psql', '-w', f'service={service}', '-Atc', sql], capture_output=True, text=True)
        if r.returncode:
            die(f'psql: {r.stderr.strip()[:300]}')
        return json.loads(r.stdout or '[]')
    finally:
        if started:
            subprocess.run(['zsh', '-ic', f'_sql_proxy_kill_alias {alias}'], capture_output=True)


# ---------- ticket -> cnpj ----------

def cnpj_do_ticket(env, ticket):
    filtro = (f'resource.type="cloud_run_revision" AND resource.labels.service_name="experts-nfs" '
              f'AND jsonPayload.origemId="{ticket}" AND jsonPayload.cnpjEmissor:*')
    r = subprocess.run(['gcloud', 'logging', 'read', filtro, '--project', PROJECT[env], '--freshness', '30d',
                        '--limit', '1', '--format', 'value(jsonPayload.cnpjEmissor)'], capture_output=True, text=True)
    c = only_digits(r.stdout)
    if not c:
        die(f'ticket {ticket} sem emissão no log do experts-nfs nos últimos 30 dias; informe o CNPJ')
    return c


# ---------- saída ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cnpj', nargs='?')
    ap.add_argument('--ticket')
    ap.add_argument('--env', choices=['prd', 'dev'], default='prd')
    ap.add_argument('--de')
    ap.add_argument('--ate')
    ap.add_argument('--dia', help='só as notas deste dia (AAAA-MM-DD); define --de/--ate pelo mês')
    ap.add_argument('--fonte', choices=['ambos', 'plataforma', 'experts'], default='ambos')
    ap.add_argument('--via', choices=['experts-nfs', 'direto'], default='experts-nfs')
    ap.add_argument('--autor', action='store_true', help='mostra quem emitiu (dado pessoal, só local)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    cnpj = only_digits(a.cnpj) if a.cnpj else (cnpj_do_ticket(a.env, a.ticket) if a.ticket else die('informe o CNPJ ou --ticket'))
    if len(cnpj) != 14:
        die(f'CNPJ inválido: {cnpj}')
    hoje = dt.date.today()
    dia = dt.date.fromisoformat(a.dia) if a.dia else None
    de = ym(a.de) if a.de else ((dia.year, dia.month) if dia else (hoje.year, hoje.month))
    ate = ym(a.ate) if a.ate else ((dia.year, dia.month) if dia else (hoje.year, hoje.month))

    plat, exp = [], []
    if a.fonte in ('ambos', 'plataforma'):
        bruto = plataforma_via_experts(a.env, cnpj, de, ate) if a.via == 'experts-nfs' else plataforma_direto(a.env, cnpj, de, ate)
        plat = [norm_plataforma(n) for n in bruto]
        if dia:
            plat = [n for n in plat if n['data'] and n['data'].date() == dia]
        plat.sort(key=lambda n: n['data'] or dt.datetime.min)
    if a.fonte in ('ambos', 'experts'):
        exp = experts_db(a.env, cnpj, de, ate)
        if dia:
            exp = [e for e in exp if e['criada'].startswith(dia.isoformat())]

    # cruzamento: nota da plataforma que passou pelo experts-nfs (pelo id gerado ou pelo número)
    por_id = {str(e.get('id_plataforma')): e for e in exp if e.get('id_plataforma')}
    por_num = {str(e.get('numero')): e for e in exp if e.get('numero')}
    for n in plat:
        e = por_id.get(n['id']) or por_num.get(n['numero'])
        n['experts'] = f"{e['origem']} {e.get('origem_id') or ''}".strip() if e else ''
        if not a.autor:
            n.pop('autor')

    if a.json:
        print(json.dumps({'cnpj': cnpj, 'env': a.env, 'plataforma': plat, 'experts': exp}, default=str, ensure_ascii=False, indent=2))
        return

    periodo = dia.isoformat() if dia else f'{de[0]}-{de[1]:02d} a {ate[0]}-{ate[1]:02d}'
    print(f'# NFS-e de {cnpj} ({a.env}, {periodo})\n')
    if a.fonte != 'experts':
        print(f'## Plataforma ({len(plat)} notas, via {a.via})\n')
        cols = ['Emissão (BRT)', 'Nº', 'Situação', 'Origem na plataforma', 'No experts-nfs (origem ticket)'] + (['Autor'] if a.autor else [])
        print('| ' + ' | '.join(cols) + ' |\n|' + ' --- |' * len(cols))
        for n in plat:
            row = [n['data'].strftime('%d/%m %H:%M') if n['data'] else '?', n['numero'], n['situacao'] or '',
                   n['origem_plataforma'], n['experts'] or '—'] + ([n['autor']] if a.autor else [])
            print('| ' + ' | '.join(str(x) for x in row) + ' |')
        print()
    if a.fonte != 'plataforma':
        print(f'## experts-nfs ({len(exp)} registros em nota_fiscal)\n')
        print('| Criada (BRT) | Nº | Status | Origem | Ticket (origem_id) | Erro |\n| --- | --- | --- | --- | --- | --- |')
        for e in exp:
            print(f"| {e['criada'][5:]} | {e.get('numero') or '—'} | {e['status']} | {e['origem']} | {e.get('origem_id') or '—'} | {e['erro'] or ''} |")


if __name__ == '__main__':
    main()
