#!/usr/bin/env python3
"""Cadastra (ou só consulta) o telefone internacional de uma empresa em prd, pela API do atendimento-zendesk.

Uso: telefone_internacional.py <cnpj> [+<DDI><número>]
Sem o telefone, só lista os cadastrados. Com ele: consulta, cadastra se faltar e confere. Não remove nada.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ENV = Path.home() / "repositories/atendimento-canais-admin/.env"
BASE = "https://api.contabilizei.com.br/zendesk"
ROTA = f"{BASE}/api/v1/bots/whatsapp/fluxos/experts/flags/tel-internacional"


def limpar_cnpj(valor):
    """O create da API não limpa nem valida o CNPJ: um errado viraria um cadastro órfão."""
    cnpj = re.sub(r"[.\-/\s]", "", valor).upper()
    if not re.fullmatch(r"[0-9A-Z]{12}\d{2}", cnpj) or len(set(cnpj)) == 1:
        raise ValueError(f"CNPJ inválido: {valor}")
    for n in (12, 13):
        pesos = [(n - 1 - i) % 8 + 2 for i in range(n)]
        resto = sum((ord(c) - 48) * p for c, p in zip(cnpj, pesos)) % 11
        if int(cnpj[n]) != (0 if resto < 2 else 11 - resto):
            raise ValueError(f"CNPJ com dígito verificador errado: {valor}")
    return cnpj


def limpar_telefone(valor):
    tel = re.sub(r"[()\-.\s]", "", valor)
    if not re.fullmatch(r"\+[1-9]\d{6,15}", tel):
        raise ValueError(f"telefone deve vir como +<DDI><número>: {valor}")
    if tel.startswith("+55"):
        raise ValueError("telefone brasileiro (+55) é cadastrado na plataforma, não aqui")
    return tel


def chave_prd(texto):
    """O .env tem um bloco por ambiente: vale a chave que vem depois da URL de prd."""
    prd = False
    for linha in texto.splitlines():
        nome, _, valor = linha.partition("=")
        valor = valor.strip().strip("\"'")
        if nome == "ATENDIMENTO_ZENDESK_BASE_URL":
            prd = valor.rstrip("/") == BASE
        elif nome == "ATENDIMENTO_ZENDESK_API_KEY" and prd and valor:
            return valor
    raise ValueError(f"sem a ATENDIMENTO_ZENDESK_API_KEY de prd em {ENV}")


def chamar(chave, metodo, url, corpo=None):
    req = urllib.request.Request(
        url,
        method=metodo,
        data=json.dumps(corpo).encode() if corpo else None,
        headers={"x-ctbz-api-gateway-token": chave, "Content-Type": "application/json", "User-Agent": "curl/8"},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["data"]


def main(args):
    if len(args) not in (1, 2):
        sys.exit(__doc__)
    cnpj = limpar_cnpj(args[0])
    tel = limpar_telefone(args[1]) if len(args) == 2 else None
    chave = chave_prd(ENV.read_text())
    listar = lambda: chamar(chave, "GET", f"{ROTA}/empresa/{cnpj}")["listaTelefones"]

    antes = listar()
    if tel is None or tel in antes:
        print(json.dumps({"cnpj": cnpj, "status": "consulta" if tel is None else "ja_cadastrado", "telefones": antes}))
        return
    # a API normaliza o número (ex: tira o 0 do prefixo nacional): conferir pelo que ela gravou
    gravado = chamar(chave, "POST", ROTA, {"cnpj": cnpj, "telefone": tel})["telefone"]
    depois = listar()
    ok = gravado in depois
    print(json.dumps({"cnpj": cnpj, "status": "cadastrado" if ok else "nao_confirmado", "telefone": gravado, "telefones": depois}))
    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode(errors='replace')[:500]}")
    except (ValueError, OSError) as e:
        sys.exit(str(e))
