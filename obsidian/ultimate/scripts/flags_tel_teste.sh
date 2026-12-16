#!/usr/bin/env bash
# Uso: flags_tel_teste.sh CNPJ [CNPJ...]  (sem argumentos = remove todos) — troca os vínculos do telefone de teste do Glener na flags_telefone_internacional (prd), numa transação só, com rollback se o estado final divergir. Escrita em prd: só com autorização do Glener.
set -euo pipefail
ss -ltn | grep -q ':5444' || { zsh -ic '_sql_proxy_start_alias sql_crm_prd' >/dev/null 2>&1 & for i in $(seq 1 20); do ss -ltn | grep -q ':5444' && break; sleep 1; done; }
vals=""; for c in "$@"; do vals+="('$c','+5555996981032'),('$c','+555596981032'),"; done; vals=${vals%,}
expected=$(( $# * 2 ))
sql="BEGIN;
DELETE FROM flags_telefone_internacional WHERE telefone IN ('+5555996981032','+555596981032');
$( [ -n "$vals" ] && echo "INSERT INTO flags_telefone_internacional (cnpj, telefone) VALUES $vals;" || true)
SELECT count(*) = $expected AS ok FROM flags_telefone_internacional WHERE telefone IN ('+5555996981032','+555596981032') \\gset
\\if :ok
COMMIT;
\\echo COMMITTED
\\else
ROLLBACK;
\\echo ROLLED_BACK
\\endif"
echo "$sql" | psql -w service=prd_crm_atendimento_zendesk_rw -v ON_ERROR_STOP=1
psql -w service=prd_crm_atendimento_zendesk -At -c "select cnpj||' '||telefone from flags_telefone_internacional where telefone in ('+5555996981032','+555596981032') order by 1"
