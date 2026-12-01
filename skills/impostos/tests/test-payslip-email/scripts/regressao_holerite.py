#!/usr/bin/env python3
"""
Regression of the holerite email (function-email-holerites -> function-html-to-pdf -> email-service).

Subcommands:
    config --env dev|prd   Read-only. Deployed revision/image, Cloud Run timeout, the limit env vars
                           (HOLERITE_DEADLINE_MS < timeout < sub ack), the push subscription and its DLQ.
    dev --cases ...        Active, DEV only. Publishes synthetic folhas in functions.email-holerites and
                           checks every hop. Cases:
                             feliz   2 valid employees + 1 BASE_CALCULO-only, plus a folha with no valid
                                     employee (no send). Reuses the vault E2E (e2e_holerite_dev.py).
                             rajada  a folha with --employees (default 12) employees: one push request
                                     (202), no ERROR, one email_replications row with one attachment per
                                     employee, every html-to-pdf call 2xx (or retried) and never more
                                     calls at once than the concurrency the code computes.
                             dlq     a folha whose PDF is too big for the email-service (10 MB): 10 fast
                                     failures and the DLQ, no send (~10 min). Reuses e2e_holerite_sub_dlq_dev.py.
    prd --desde <ISO>      Read-only. Since the deploy: push requests by status and latency (no 504, no
                           request near the Cloud Run timeout), ERROR logs by kind (PDF, deadline, email-service),
                           html-to-pdf 5xx, "Holerites enviados" count, DLQ backlog. Never publishes.

Only the test contact gets an email (CONTATO_TESTE, fixed): the folhas are synthetic, with the fake CNPJ
00000000000191, and dev SMTP rejects with 421 anyway.

Output: ~/Downloads/skills/test-payslip-email/<run>/report.md (+ the vault E2E artifacts for "feliz").
Exit code 1 when any check fails.
"""

import argparse
import json
import math
import os
import subprocess
import sys
import time
from datetime import datetime, timezone

VAULT_SCRIPTS = os.path.expanduser('~/ctbz-vault/obsidian/repositories/experts-functions/scripts')
sys.path.insert(0, VAULT_SCRIPTS)
import e2e_holerite_dev as base  # noqa: E402

CONTATO_TESTE = 'glener.pizzolato@contabilizei.com.br'
PROJECTS = {'dev': 'contabilizei-experts-dev', 'prd': 'contabilizei-experts-prd'}
REGION = 'us-central1'
EMAIL_SVC = 'function-email-holerites'
PDF_SVC = 'function-html-to-pdf'
SUB = 'function-email-holerites-sub'
DLQ_SUB = 'functions.email-holerites.dlq-sub'
# Mirror of holerite-sender.service.ts (keep in sync).
DEFAULTS = {'HTML_TO_PDF_CONCURRENCY': 3, 'HTML_TO_PDF_MAX_CONCURRENCY': 10, 'PDF_TARGET_ROUNDS': 5}
ENV_VARS = ('HOLERITE_DEADLINE_MS', 'HTML_TO_PDF_CONCURRENCY', 'HTML_TO_PDF_MAX_CONCURRENCY', 'HTML_TO_PDF_TIMEOUT_MS')

check = base.check
run = base.run


def now() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def ts(value: str) -> float:
    return datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp()


def latency_s(entry: dict) -> float:
    return float((entry.get('httpRequest', {}).get('latency') or '0s').rstrip('s') or 0)


def logs(project: str, flt: str, limit: int = 1000) -> list[dict]:
    out = run(['gcloud', 'logging', 'read', flt, f'--project={project}', '--format=json', f'--limit={limit}'])
    return json.loads(out or '[]')


def requests(project: str, service: str, since: str, until: str, path: str = '') -> list[dict]:
    flt = (
        f'resource.type="cloud_run_revision" resource.labels.service_name="{service}" '
        f'logName:"run.googleapis.com%2Frequests" timestamp>="{since}" timestamp<="{until}"'
    )
    if path:
        flt += f' httpRequest.requestUrl:"{path}"'
    return logs(project, flt)


def message(entry: dict) -> str:
    return str((entry.get('jsonPayload') or {}).get('message') or entry.get('textPayload') or '')


def pdf_concurrency(n: int, env: dict) -> int:
    base_c = int(env.get('HTML_TO_PDF_CONCURRENCY') or DEFAULTS['HTML_TO_PDF_CONCURRENCY'])
    ceiling = max(base_c, int(env.get('HTML_TO_PDF_MAX_CONCURRENCY') or DEFAULTS['HTML_TO_PDF_MAX_CONCURRENCY']))
    return min(ceiling, max(base_c, math.ceil(n / DEFAULTS['PDF_TARGET_ROUNDS'])))


def max_overlap(entries: list[dict]) -> int:
    """Max calls in flight at once. The request log timestamp is when the request was received."""
    events = []
    for e in entries:
        start = ts(e['timestamp'])
        events += [(start, 1), (start + latency_s(e), -1)]
    peak = cur = 0
    for _, delta in sorted(events, key=lambda x: (x[0], x[1])):
        cur += delta
        peak = max(peak, cur)
    return peak


def service(project: str, name: str) -> dict:
    return json.loads(run(['gcloud', 'run', 'services', 'describe', name, f'--project={project}', f'--region={REGION}', '--format=json']))


def service_env(svc: dict) -> dict:
    container = svc['spec']['template']['spec']['containers'][0]
    return {e['name']: e.get('value') for e in container.get('env', [])}


# ---------------------------------------------------------------- config

def cmd_config(env_name: str) -> dict:
    project = PROJECTS[env_name]
    svc = service(project, EMAIL_SVC)
    spec = svc['spec']['template']['spec']
    image = spec['containers'][0]['image'].split('/')[-1]
    env = service_env(svc)
    timeout = int(spec.get('timeoutSeconds') or 0)
    check(f'[config {env_name}] revisão pronta', bool(svc['status'].get('latestReadyRevisionName')),
          f"{svc['status'].get('latestReadyRevisionName')} ({image})")
    missing = [v for v in ENV_VARS if not env.get(v)]
    check(f'[config {env_name}] variáveis de limite', not missing,
          ', '.join(f'{v}={env.get(v)}' for v in ENV_VARS) + (f' | faltando: {missing}' if missing else ''))
    sub = json.loads(run(['gcloud', 'pubsub', 'subscriptions', 'describe', SUB, f'--project={project}', '--format=json']))
    ack = int(sub.get('ackDeadlineSeconds') or 0)
    deadline_s = int(env.get('HOLERITE_DEADLINE_MS') or 0) / 1000
    check(f'[config {env_name}] prazo < timeout do Cloud Run < ack da sub', 0 < deadline_s < timeout < ack,
          f'prazo {deadline_s:.0f} s, timeout {timeout} s, ack {ack} s')
    dlq = (sub.get('deadLetterPolicy') or {})
    check(f'[config {env_name}] DLQ configurada', bool(dlq.get('deadLetterTopic')),
          f"{dlq.get('deadLetterTopic', '-').split('/')[-1]} após {dlq.get('maxDeliveryAttempts')} tentativas")
    per_call = int(env.get('HTML_TO_PDF_TIMEOUT_MS') or 0) / 1000
    check(f'[config {env_name}] timeout por PDF < prazo', 0 < per_call < deadline_s, f'{per_call:.0f} s')
    pdf = service(project, PDF_SVC)
    pdf_spec = pdf['spec']['template']['spec']
    pdf_ann = pdf['spec']['template']['metadata'].get('annotations', {})
    check(f'[config {env_name}] html-to-pdf no mesmo build', pdf_spec['containers'][0]['image'].split('/')[-1] == image,
          f"{pdf['status'].get('latestReadyRevisionName')} cc={pdf_spec.get('containerConcurrency')} "
          f"min={pdf_ann.get('autoscaling.knative.dev/minScale', 0)} max={pdf_ann.get('autoscaling.knative.dev/maxScale')}")
    return env


# ---------------------------------------------------------------- dev

def case_rajada(run_id: str, n: int, env: dict, timeout: int) -> None:
    project = PROJECTS['dev']
    nome = f'Responsavel Regressao Rajada {run_id}'
    colabs = [
        base.colaborador(f'Colaborador Rajada {i:03d}', [base.movimento('PROVENTO', 'Salário', 3000.0 + i), base.movimento('DESCONTO', 'INSS', 250.0)])
        for i in range(n)
    ]
    since = now()
    check(f'[rajada] folha com {n} colaboradores publicada', bool(base.publish(base.payload(CONTATO_TESTE, nome, colabs))))
    email_id, lines = base.wait_function_log(nome, since, timeout)
    time.sleep(60)  # catch a redelivery or a late log
    until = now()
    pdf_reqs = requests(project, PDF_SVC, since, until)
    expected = pdf_concurrency(n, env)
    peak = max_overlap(pdf_reqs)
    check(f'[rajada] no máximo {expected} PDFs ao mesmo tempo (e não {n})', 0 < peak <= expected, f'pico {peak}')
    if email_id is None:
        oom = logs(project, (
            f'resource.type="cloud_run_revision" resource.labels.service_name="{PDF_SVC}" '
            f'timestamp>="{since}" timestamp<="{until}" SEARCH("Out-of-memory")'
        ), 5)
        statuses = sorted({str(r['httpRequest'].get('status')) for r in pdf_reqs})
        dev_limit = bool(oom) or '429' in statuses
        check('[rajada] function enviou ao email-service, sem ERROR', False,
              (' | '.join(lines[-1:])[:250] or 'sem log')
              + (f' — LIMITAÇÃO DE DEV: html-to-pdf com OOM/429 (status {statuses}), ver SKILL.md' if dev_limit else ''))
        return
    check('[rajada] function enviou ao email-service, sem ERROR', True, email_id)
    reqs = requests(project, EMAIL_SVC, since, until, '/rhc/folha/notificar')
    detail = ', '.join(f"{r['httpRequest'].get('status')} {latency_s(r):.1f}s" for r in reqs)
    check('[rajada] uma única entrega (1 requisição, 202)', len(reqs) == 1 and reqs[0]['httpRequest'].get('status') == 202, detail)
    deadline_s = int(env.get('HOLERITE_DEADLINE_MS') or 0) / 1000
    check('[rajada] latência abaixo do prazo da tentativa', bool(reqs) and latency_s(reqs[0]) < deadline_s, detail)
    rows = base.psql_json(
        f"select id, jsonb_array_length(attachments::jsonb) as anexos from email_replications "
        f"where application = '{base.EXPECTED_APPLICATION}' and variables->>'NOME' = '{nome}'"
    )
    check('[rajada] um registro em email_replications com um anexo por colaborador',
          len(rows) == 1 and rows[0]['anexos'] == n, ', '.join(f"{r['id']} ({r['anexos']} anexos)" for r in rows) or 'nenhum')
    statuses: dict = {}
    for r in pdf_reqs:
        statuses[r['httpRequest'].get('status')] = statuses.get(r['httpRequest'].get('status'), 0) + 1
    ok_pdfs = statuses.get(200, 0)
    check('[rajada] html-to-pdf gerou todos os PDFs', ok_pdfs >= n, f'{len(pdf_reqs)} chamadas, status {statuses}')
    lat = sorted(latency_s(r) for r in pdf_reqs)
    check('[rajada] latência dos PDFs', bool(lat), f'p50 {lat[len(lat) // 2]:.1f}s, máx {lat[-1]:.1f}s' if lat else 'sem chamadas')
    late = [message(e)[:200] for e in logs(project, (
        f'resource.type="cloud_run_revision" resource.labels.service_name="{EMAIL_SVC}" severity>=ERROR '
        f'timestamp>="{since}" timestamp<="{until}"'
    ), 50)]
    check('[rajada] nenhum log ERROR na janela', not late, ' | '.join(late[:2]))


def cmd_dev(cases: list[str], employees: int, timeout: int, out_dir: str) -> None:
    env = cmd_config('dev')
    run_id = os.path.basename(out_dir)
    if 'feliz' in cases:
        print('\n== feliz (E2E do vault)', flush=True)
        saved = sys.argv
        sys.argv = ['e2e_holerite_dev.py', '--to', CONTATO_TESTE, '--out', out_dir, '--timeout', str(timeout)]
        try:
            base.report = lambda d: 0  # the combined report is written at the end
            base.main()
        finally:
            sys.argv = saved
    if 'rajada' in cases:
        print('\n== rajada', flush=True)
        case_rajada(run_id, employees, env, timeout)
    if 'dlq' in cases:
        print('\n== dlq (E2E do vault)', flush=True)
        import e2e_holerite_sub_dlq_dev as subdlq
        subdlq.case_dlq(CONTATO_TESTE, run_id, 30000, 5400)


# ---------------------------------------------------------------- prd (read-only)

def cmd_prd(since: str) -> None:
    project = PROJECTS['prd']
    env = cmd_config('prd')
    until = now()
    timeout = int(service(project, EMAIL_SVC)['spec']['template']['spec'].get('timeoutSeconds') or 0)
    reqs = requests(project, EMAIL_SVC, since, until, '/rhc/folha/notificar')
    statuses: dict = {}
    for r in reqs:
        statuses[r['httpRequest'].get('status')] = statuses.get(r['httpRequest'].get('status'), 0) + 1
    lat = sorted(latency_s(r) for r in reqs)
    lat_txt = f'p50 {lat[len(lat) // 2]:.1f}s, p90 {lat[int(len(lat) * .9)]:.1f}s, máx {lat[-1]:.1f}s' if lat else 'sem requisições'
    check('[prd] requisições desde o deploy', True, f'{len(reqs)} requisições, status {statuses}; {lat_txt}')
    check('[prd] nenhum 504 (corte do Cloud Run)', statuses.get(504, 0) == 0, str(statuses.get(504, 0)))
    near = [r for r in reqs if timeout and latency_s(r) > timeout * 0.95]
    check('[prd] nenhuma requisição encostando no timeout', not near, f'{len(near)} acima de {timeout * .95:.0f} s')
    deadline_s = int(env.get('HOLERITE_DEADLINE_MS') or 0) / 1000
    over = [r for r in reqs if latency_s(r) > deadline_s + 30]
    check('[prd] tentativas terminam até o prazo (+30 s de envio)', not over, f'{len(over)} acima de {deadline_s + 30:.0f} s')
    errors = logs(project, (
        f'resource.type="cloud_run_revision" resource.labels.service_name="{EMAIL_SVC}" severity>=ERROR '
        f'timestamp>="{since}" timestamp<="{until}"'
    ), 200)
    kinds = {'pdf': 0, 'prazo': 0, 'email-service': 0, 'outros': 0}
    for e in errors:
        m = message(e)
        kind = 'prazo' if 'Deadline exceeded' in m else 'pdf' if 'Falha ao gerar o PDF' in m else 'email-service' if 'Holerites por email' in m else 'outros'
        kinds[kind] += 1
    check('[prd] logs ERROR da function por tipo', True, str(kinds))
    sent = logs(project, (
        f'resource.type="cloud_run_revision" resource.labels.service_name="{EMAIL_SVC}" '
        f'timestamp>="{since}" timestamp<="{until}" SEARCH("Holerites enviados por email")'
    ), 1000)
    check('[prd] folhas enviadas (log "Holerites enviados")', True, str(len(sent)))
    pdf_reqs = requests(project, PDF_SVC, since, until)
    pdf_5xx = [r for r in pdf_reqs if int(r['httpRequest'].get('status') or 0) >= 500]
    check('[prd] html-to-pdf sem 5xx', not pdf_5xx, f'{len(pdf_5xx)} de {len(pdf_reqs)} chamadas')
    if pdf_reqs:
        check('[prd] pico de PDFs simultâneos', max_overlap(pdf_reqs) <= int(env.get('HTML_TO_PDF_MAX_CONCURRENCY') or 10) * max(1, len(reqs)),
              f'pico {max_overlap(pdf_reqs)} (soma das folhas em paralelo)')
    dlq_detail = run(['gcloud', 'pubsub', 'subscriptions', 'describe', DLQ_SUB, f'--project={project}', '--format=value(name)']).strip()
    check('[prd] DLQ existe (backlog no alerta email_holerites_dlq)', bool(dlq_detail), dlq_detail.split('/')[-1])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='cmd', required=True)
    p_config = sub.add_parser('config')
    p_config.add_argument('--env', choices=['dev', 'prd'], required=True)
    p_dev = sub.add_parser('dev')
    p_dev.add_argument('--cases', default='feliz')
    p_dev.add_argument('--permitir-oom-dev', action='store_true', help='needed for rajada: it crashes the dev html-to-pdf (see SKILL.md)')
    p_dev.add_argument('--employees', type=int, default=12)
    p_dev.add_argument('--timeout', type=int, default=600)
    p_prd = sub.add_parser('prd')
    p_prd.add_argument('--desde', required=True, help='ISO UTC, e.g. the deploy time 2026-12-01T14:55:00Z')
    for p in (p_config, p_dev, p_prd):
        p.add_argument('--out', default=os.path.expanduser('~/Downloads/skills/test-payslip-email'))
    args = parser.parse_args()

    run_id = datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')
    out_dir = os.path.join(args.out, f'{args.cmd}-{run_id}')
    os.makedirs(out_dir, exist_ok=True)
    if args.cmd == 'config':
        cmd_config(args.env)
    elif args.cmd == 'dev':
        if 'rajada' in args.cases.split(',') and not args.permitir_oom_dev:
            parser.error('rajada derruba o function-html-to-pdf de dev (OOM e 504 por ~15 min ou mais); passe --permitir-oom-dev com o aval do usuário')
        cmd_dev(args.cases.split(','), args.employees, args.timeout, out_dir)
    else:
        cmd_prd(args.desde)
    return report(out_dir)


def report(out_dir: str) -> int:
    results = base.results
    failed = [r for r in results if not r[1]]
    lines = [f'# Regressão e-mail de holerite — {os.path.basename(out_dir)}', '',
             '| Passo | Resultado | Detalhe |', '|---|---|---|']
    lines += [f"| {s} | {'OK' if ok else 'FALHA'} | {d.replace('|', '/')} |" for s, ok, d in results]
    with open(os.path.join(out_dir, 'report.md'), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'\n{len(results) - len(failed)}/{len(results)} OK. Relatório em {out_dir}/report.md', flush=True)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
