---
name: vpn-forticlient-cookie-deslocado
description: VPN FortiClient SSL (GUI 4.0.2333, de 2017) não conecta mesmo com o certificado certo - o cookie de sessão sai num campo deslocado (cookie=(null), 302 para /remote/login) por bug de parse; quando conecta ou não é sorte. Como diagnosticar pelo log e como contornar
metadata:
  type: reference
tags:
  - vpn
  - forticlient
  - maquina
---

# VPN FortiClient: conecta "às vezes", mesmo com o certificado certo

Visto em 27/11/2026. Cliente: `/opt/forticlient-sslvpn` (FortiClient SSL VPN 4.0.2333, binários de 17/03/2017), servidor `vpn.contabilizei.com.br:443`, autenticação só por certificado (`.pfx`). O script `~/dotfiles/ctbz/vpn` usa o `forticlientsslvpn_cli` do mesmo pacote.

## Sintoma

Clica em Conectar, escolhe o certificado certo e a conexão cai em 1 segundo. Sem `ppp0`, o stg responde 403 (pelo IPv4 público, ex: 160.238.147.180).

## Onde olhar

- `/opt/forticlient-sslvpn/64bit/helper/forticlientsslvpn.log` e `pppd.log` (o cliente trunca os dois a cada tentativa; o que sobra é a última).
- `ps -eo pid,lstart,cmd | grep -E "forti|pppd"` e `ip -br link | grep ppp`.
- Contém o `SVPNCOOKIE` de sessão: não colar o log em lugar nenhum.

## Causa (bug do cliente)

A autenticação funciona: o log mostra `Got the cookie by a cert only user`. O problema é a linha seguinte, em que o helper devolve os campos separados por `|` (`0|"|<campo>|1||<cookie>`):

- Quando funciona (26/11), o 3º campo veio com lixo de memória (`0|"|0�T��|1||W4H…`), e o túnel recebe `version=1 … cookie=W4H…`.
- Quando falha (27/11), o 3º campo veio vazio (`0|"||1||vPfc…`). O parser junta os `||` e desloca tudo: `port=1 version=<cookie> tunnel=0 cookie=(null)`. Sem cookie, o `GET /remote/fortisslvpn_xml` volta `302 Location: /remote/login`, seguido de `ssl read failed … EVP lib`, e o túnel para.

Ou seja, o resultado depende de memória não inicializada: tentar de novo às vezes funciona. Outra linha que aparece é `ssl ctx == NULL` / `SSL Error.` / `setup tunnel failed`. Essa é diferente: o `.pfx` não abriu (senha do PKCS#12 errada ou arquivo errado escolhido na tela).

## Segundo problema: túnel sobe, mas nada passa (DNS com 2 IPs)

Também em 27/11/2026: o `ppp0` sobe e vira a rota padrão, mas tudo dá timeout. O `ip -s link show ppp0` mostra muito TX e quase nenhum RX, e depois de alguns minutos o log registra `ssl_write error return -1` e o túnel cai.

Causa: `vpn.contabilizei.com.br` resolve para **dois IPs**, `168.194.8.250` e `177.92.109.110`. O cliente cria a rota direta pelo gateway da Wi-Fi para um IP só (ex: `177.92.109.110 via 192.168.18.1`), mas a conexão de dados do túnel pode ir para o outro (`ss -tnp | grep forticlient` mostra `ESTAB … 168.194.8.250:443` com Send-Q alto). Sem rota própria, esse IP segue a rota padrão, que agora é o `ppp0`: o túnel tenta passar por dentro de si mesmo.

Diagnóstico: `getent hosts vpn.contabilizei.com.br`, `ip route` (qual IP tem rota `via <gateway da Wi-Fi>`) e `ss -tnp | grep -E "168.194.8.250|177.92.109.110"`.

Correção na hora (sudo): `sudo ip route add <IP sem rota> via <gateway da Wi-Fi> dev <interface Wi-Fi>`, ex: `sudo ip route add 168.194.8.250 via 192.168.18.1 dev wlp0s20f3`. Para não se repetir, fixar o host num IP só no `/etc/hosts` (ex: `168.194.8.250 vpn.contabilizei.com.br`), assim autenticação, túnel e rota usam o mesmo IP.

## Como contornar

1. Fechar a GUI de vez (`pkill -f forticlientsslvpn`, ou `vpn-off` para o CLI, e conferir que não sobrou `pppd`) e tentar de novo algumas vezes. É sorte.
2. Tentar pelo CLI (`vpn` no terminal, script `~/dotfiles/ctbz/vpn`), que usa o mesmo pacote. Pode ter o mesmo bug.
3. Solução definitiva: trocar pelo `openfortivpn` (open source, mantido, no apt `1.21.0`), com o certificado convertido para PEM (`openssl pkcs12 -in cert.pfx -clcerts -nokeys -out user.crt` e `-nocerts -nodes -out user.key`, guardados com `chmod 600` fora de repositório) e `sudo openfortivpn vpn.contabilizei.com.br:443 --user-cert user.crt --user-key user.key`. Ainda não testado aqui: confirmar com o time de infra se o FortiGate aceita.

Tarefa relacionada: [[task-alias-fechar-processo-vpn]].
