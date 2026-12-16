#!/usr/bin/env python3
"""Fecha um ticket de teste do usuário de teste (REQUESTER_ID da skill clean-zendesk-test-tickets) com as tags anti-CSAT e ticket_teste. Sem ticketId, fecha o mais recente acima de --after. Uso: zd_fechar_teste.py [ticketId] [--after ID]"""
import sys, time, urllib.error
sys.path.insert(0, "/home/glener.pizzolato@CONTABILIZEI.COM.BR/ctbz-vault/skills/zendesk/ops/clean-zendesk-test-tickets/scripts")
import fechar_tickets as f
a = f.load_auth()
args = sys.argv[1:]
after = int(args[args.index("--after") + 1]) if "--after" in args else 0
tid = next((x for x in args if x.isdigit() and str(after) != x), None)
if not tid:
    for _ in range(12):
        ts = [t for t in f.request(a, "GET", f"/api/v2/users/{f.REQUESTER_ID}/tickets/requested.json?sort_by=created_at&sort_order=desc&per_page=3")["tickets"] if t["id"] > after]
        if ts: break
        time.sleep(6)
    else:
        sys.exit("nenhum ticket novo")
    tid = ts[0]["id"]
t = f.request(a, "GET", f"/api/v2/tickets/{tid}.json")["ticket"]
assert t["requester_id"] == f.REQUESTER_ID, "requester não é o usuário de teste"
g = f.request(a, "GET", f"/api/v2/groups/{t['group_id']}.json")["group"]["name"] if t.get("group_id") else None
print("ticket", tid, t["status"], g, [x for x in t["tags"] if x.startswith(("cnpj", "metric", "sys_flag", "journey", "aida"))])
f.request(a, "PUT", f"/api/v2/tickets/{tid}/tags.json", {"tags": ["sys_csat_survey_sent", "sys_csat_response_exp", "sys_nao_oferecer_csat", "ticket_teste"]})
try:
    f.request(a, "PUT", f"/api/v2/tickets/{tid}.json", {"ticket": {"status": "closed"}})
except urllib.error.HTTPError as e:
    print("PUT close ->", e.code, "(conferindo)")
time.sleep(3)
t = f.request(a, "GET", f"/api/v2/tickets/{tid}.json")["ticket"]
print("depois:", t["status"], [x for x in t["tags"] if x.startswith(("sys_csat", "sys_nao", "ticket_teste"))])
