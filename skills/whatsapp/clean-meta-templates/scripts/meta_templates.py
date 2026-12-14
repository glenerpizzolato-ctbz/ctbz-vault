#!/usr/bin/env python3
"""Limpeza de templates de WhatsApp na WABA da Meta (dev e prd dividem a WABA 200488796490155).

Subcomandos (saída em ~/Downloads/skills/clean-meta-templates/<data>/):
  plan    --scope dev-only|prd-inactive   cruza Meta x bancos e grava plan.json (candidatos a remover)
  backup  --plan plan.json                grava backup.json com components de cada candidato (assert de cobertura)
  publish --plan plan.json --only-inactive|--ids a,b --from N --to M --yes
                                          publica {id,name,publishedAt} no tópico do projeto do escopo
  sunshine-delete --plan plan.json --from N --to M --yes
                                          remove por nome pela Sunshine (sem worker) e marca ativo=false/is_deleted_in_meta no banco
  verify  --plan plan.json                quantos ainda estão na Meta, total da WABA e is_deleted_in_meta no banco

Listagem pela Graph API (TESTE_META_API_KEY do .env do atendimento-zendesk); se ela falhar, pela Sunshine
(APP_SERVICES_SUNSHINE_APP_KEY/SECRET, mesma WABA). Credenciais nunca são impressas.
Bancos pelos serviços psql dev_crm_atendimento_zendesk / prd_crm_atendimento_zendesk (proxies sql_crm_dev/sql_crm_prd).
"""
import argparse, base64, csv, io, json, os, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

WABA = "200488796490155"
GRAPH = "https://graph.facebook.com/v25.0"
ENV_FILE = os.path.expanduser("~/repositories/atendimento-zendesk/.env")
SUNSHINE_APP, SUNSHINE_INTEG = "648338400217fa020b39ea31", "65d3529d445e0f21a6125f6b"
TOPIC = "atendimento-zendesk.p2p.whatsapp-template-inativado"
PROJECT = {"dev-only": "contabilizei-crm-dev", "prd-inactive": "contabilizei-crm"}
DB = {"dev": "dev_crm_atendimento_zendesk", "prd": "prd_crm_atendimento_zendesk"}
OUT = os.path.expanduser(f"~/Downloads/skills/clean-meta-templates/{datetime.now():%Y-%m-%d}")


def env(name):
    for line in open(ENV_FILE):
        if line.startswith(f"{name}="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit(f"{name} ausente no .env do atendimento-zendesk")


def get_pages(url, hdr, items_key, next_of):
    out = []
    while url:
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=60) as r:
            page = json.load(r)
        out += page.get(items_key, [])
        url = next_of(page)
    return out


SUNSHINE_URL = f"https://api.smooch.io/v1.1/apps/{SUNSHINE_APP}/integrations/{SUNSHINE_INTEG}/messageTemplates"


def sunshine_auth():
    return {"Authorization": "Basic " + base64.b64encode(f"{env('APP_SERVICES_SUNSHINE_APP_KEY')}:{env('APP_SERVICES_SUNSHINE_SECRET')}".encode()).decode()}


def sunshine_list():
    # Mesma WABA pela integração Main do app Sunshine de dev; traz components. Cache: fica minutos atrasada depois de um DELETE.
    url = SUNSHINE_URL + "?limit=1000"
    nxt = lambda p: p.get("after") and url + "&after=" + urllib.parse.quote(p["after"])
    return get_pages(url, sunshine_auth(), "messageTemplates", nxt)


def sunshine_delete(name):
    # DELETE por NOME: remove todas as línguas desse nome na WABA. 400 "not found" = já removido (idempotente).
    req = urllib.request.Request(f"{SUNSHINE_URL}/{urllib.parse.quote(name)}", method="DELETE", headers=sunshine_auth())
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return "DELETED", r.status
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        return ("NOT_FOUND" if e.code == 400 and "not found" in body.lower() else f"ERRO {body[:200]}"), e.code


def meta_list(fields):
    # Listagem paginada da WABA; evita GET /{id} em massa (403 depois de ~230 chamadas).
    url = f"{GRAPH}/{WABA}/message_templates?" + urllib.parse.urlencode({"fields": fields, "limit": 250})
    try:
        return get_pages(url, {"Authorization": f"Bearer {env('TESTE_META_API_KEY')}"}, "data", lambda p: p.get("paging", {}).get("next"))
    except urllib.error.HTTPError as e:
        print(f"Graph API {e.code}: {e.read()[:200]!r}; usando a listagem da Sunshine", file=sys.stderr)
        return sunshine_list()


def db(env, sql):
    res = subprocess.run(["psql", "-w", f"service={DB[env]}", "--csv", "-c", sql], capture_output=True, text=True)
    if res.returncode:
        sys.exit(f"psql {env}: {res.stderr.strip()}")
    return list(csv.DictReader(io.StringIO(res.stdout)))


COLS = "id, nome, linguagem, status, categoria, squad, ativo, is_deleted_in_meta"


def plan(scope):
    meta = {t["id"]: t for t in meta_list("id,name,status,language,category")}
    prd = db("prd", f"select {COLS} from mensagem_ativa_template")
    if scope == "dev-only":
        dev = db("dev", f"select {COLS} from mensagem_ativa_template")
        prd_ids, prd_names = {r["id"] for r in prd}, {r["nome"] for r in prd}
        rows = [r for r in dev if r["id"] not in prd_ids and r["nome"] not in prd_names]
    else:
        rows = [r for r in prd if r["ativo"] == "f"]
    cands = [{**r, "meta_status": meta[r["id"]]["status"], "meta_name": meta[r["id"]]["name"]} for r in rows if r["id"] in meta]
    # Ordem de remoção: REJECTED -> PENDING -> APPROVED, por nome.
    order = {"REJECTED": 0, "PENDING": 1}
    cands.sort(key=lambda c: (order.get(c["meta_status"], 2), c["nome"]))
    return {"scope": scope, "waba": WABA, "gerado_em": datetime.now(timezone.utc).isoformat(), "meta_total": len(meta),
            "fora_da_meta": len(rows) - len(cands), "total": len(cands), "templates": cands}


def guard_dev_only(ids):
    # Trava: nenhum id/nome compartilhado com prd pode sair pelo escopo dev-only (apagaria o template de prd).
    prd = db("prd", "select id, nome from mensagem_ativa_template")
    bad = {r["id"] for r in prd} & set(ids)
    if bad:
        sys.exit(f"ABORTADO: {len(bad)} ids existem no banco de prd: {sorted(bad)[:10]}")


def load(path):
    return json.load(open(path))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan"); p.add_argument("--scope", choices=PROJECT, required=True)
    for name in ("backup", "verify"):
        sub.add_parser(name).add_argument("--plan", required=True)
    pb = sub.add_parser("publish"); pb.add_argument("--plan", required=True)
    pb.add_argument("--ids", help="ids separados por vírgula (padrão: todos do plano)")
    pb.add_argument("--only-inactive", action="store_true", help="só os que já estão inativos no banco")
    pb.add_argument("--from", dest="start", type=int, default=0); pb.add_argument("--to", dest="end", type=int)
    pb.add_argument("--yes", action="store_true", help="sem isso, só mostra o que publicaria")
    sd = sub.add_parser("sunshine-delete"); sd.add_argument("--plan", required=True)
    sd.add_argument("--from", dest="start", type=int, default=0); sd.add_argument("--to", dest="end", type=int)
    sd.add_argument("--yes", action="store_true", help="sem isso, só mostra o que removeria")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)

    if a.cmd == "plan":
        res = plan(a.scope)
        path = f"{OUT}/plan-{a.scope}.json"
        json.dump(res, open(path, "w"), ensure_ascii=False, indent=2)
        ts = res["templates"]
        by = lambda k: dict(sorted({v: sum(1 for t in ts if t[k] == v) for v in {t[k] for t in ts}}.items()))
        print(json.dumps({"arquivo": path, "meta_total": res["meta_total"], "candidatos": res["total"], "fora_da_meta": res["fora_da_meta"],
                          "meta_status": by("meta_status"), "ativo_no_banco": by("ativo")}, ensure_ascii=False))
        return

    pl = load(a.plan)
    ids = [t["id"] for t in pl["templates"]]

    if a.cmd == "backup":
        full = {t["id"]: t for t in meta_list("id,name,status,language,category,parameter_format,components")}
        missing = [i for i in ids if i not in full]
        assert not missing, f"ids fora da Meta: {missing}"
        bk = {"waba": WABA, "scope": pl["scope"], "gerado_em": datetime.now(timezone.utc).isoformat(), "total": len(ids),
              "templates": sorted((full[i] for i in ids), key=lambda t: t["name"])}
        path = f"{OUT}/backup-{pl['scope']}.json"
        json.dump(bk, open(path, "w"), ensure_ascii=False, indent=2)
        print(json.dumps({"arquivo": path, "total": len(ids)}))

    elif a.cmd == "publish":
        ts = pl["templates"]
        if a.ids:
            want = set(a.ids.split(",")); ts = [t for t in ts if t["id"] in want]
        if a.only_inactive:
            ts = [t for t in ts if t["ativo"] == "f"]
        ts = ts[a.start:a.end]
        if pl["scope"] == "dev-only":
            guard_dev_only([t["id"] for t in ts])
        for t in ts:
            msg = json.dumps({"id": t["id"], "name": t["nome"], "publishedAt": datetime.now(timezone.utc).isoformat()})
            if not a.yes:
                print("DRY", msg); continue
            subprocess.run(["gcloud", "pubsub", "topics", "publish", TOPIC, "--project", PROJECT[pl["scope"]], "--message", msg],
                           check=True, capture_output=True)
            print("OK", t["id"], t["nome"])
        print(f"{len(ts)} {'publicados' if a.yes else 'a publicar (dry run)'} em {PROJECT[pl['scope']]}")

    elif a.cmd == "sunshine-delete":
        ts = pl["templates"][a.start:a.end]
        env_db = "dev" if pl["scope"] == "dev-only" else "prd"
        if pl["scope"] == "dev-only":
            guard_dev_only([t["id"] for t in ts])
            prd_names = {r["nome"] for r in db("prd", "select nome from mensagem_ativa_template")}
            bad = prd_names & {t["nome"] for t in ts}
            if bad:  # o DELETE é por nome: um nome de prd apagaria o template de prd
                sys.exit(f"ABORTADO: nomes existem no banco de prd: {sorted(bad)}")
        log = open(f"{OUT}/sunshine-delete-{pl['scope']}.jsonl", "a")
        for t in ts:
            if not a.yes:
                print("DRY", t["id"], t["nome"]); continue
            res, code = sunshine_delete(t["nome"])
            if res in ("DELETED", "NOT_FOUND") and env_db == "dev":  # prd é só leitura: lá o UPDATE fica com o usuário
                db("dev", f"update mensagem_ativa_template set ativo = false, is_deleted_in_meta = true where id = '{t['id'].replace(chr(39), '')}' returning id")
            rec = {"em": datetime.now(timezone.utc).isoformat(), "id": t["id"], "nome": t["nome"], "resultado": res, "http": code}
            log.write(json.dumps(rec, ensure_ascii=False) + "\n"); log.flush()
            print(res, code, t["id"], t["nome"])
            time.sleep(1)  # rate limit da Sunshine
        print(f"{len(ts)} {'processados' if a.yes else 'a remover (dry run)'}")

    elif a.cmd == "verify":
        meta = {t["id"] for t in meta_list("id")}
        env = "dev" if pl["scope"] == "dev-only" else "prd"
        quoted = ",".join("'" + i.replace("'", "") + "'" for i in ids)
        rows = {r["id"]: r for r in db(env, f"select id, ativo, is_deleted_in_meta from mensagem_ativa_template where id in ({quoted})")}
        still = [i for i in ids if i in meta]
        flag_false = [i for i in ids if i not in meta and rows.get(i, {}).get("is_deleted_in_meta") != "t"]
        print(json.dumps({"meta_total": len(meta), "plano": len(ids), "ainda_na_meta": still,
                          "removidos": len(ids) - len(still), "removidos_sem_flag_no_banco": flag_false}, ensure_ascii=False))


if __name__ == "__main__":
    main()
