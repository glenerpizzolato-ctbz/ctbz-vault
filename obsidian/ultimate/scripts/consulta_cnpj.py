#!/usr/bin/env python3
"""Status, plano e motivo de CNPJs pela consulta CNPJ do bot (plataforma-crm-web via gateway, prd). Uso: consulta_cnpj.py CNPJ [CNPJ...]"""
import sys
sys.path.insert(0, "/home/glener.pizzolato@CONTABILIZEI.COM.BR/ctbz-vault/skills/empresas/find-companies-by-phone/scripts")
import bots_api as b
base, tok = b.credentials("prd")
for c in sys.argv[1:]:
    st, r = b.http("GET", f"{base}{b.PLATAFORMA_PATH}/experts/cnpj/{c}", b.gateway_headers(tok))
    d = r.get("data", {}) if isinstance(r, dict) else {}
    e = d.get("empresaLogada") or {}
    print(c, st, e.get("status"), e.get("motivoStatus"), e.get("categoriaPlano"), "inativa=%s" % d.get("empresaInativa"), "abertura=%s jira=%s" % (e.get("aberturaEmpresa", e.get("abertura")), e.get("jiraFinalizado")))
