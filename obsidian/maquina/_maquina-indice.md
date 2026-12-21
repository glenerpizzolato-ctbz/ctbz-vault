---
name: maquina-indice
description: Índice de notas sobre a máquina local (hardware, drivers, SO)
metadata:
  type: reference
---

# Máquina

- [[hdmi-nvidia-driver-kernel]] — HDMI não reconhecido quando o kernel atualiza e o módulo NVIDIA não acompanha; ⚠️ troca 570 → 580 em andamento, com plano de recuperação (recovery mode)
- [[freezes-bitdefender-io-pressure]] — freezes com PSI de I/O alto e disco ocioso; suspeita no Bitdefender (`bdsecd` módulo `ctc`), diagnóstico diferencial pelo Vitals (Read/Write rate x PSI) e script de log
- [[teclado-us-intl-dead-keys]] — teclado US (CK103 Motorspeed) no Ubuntu/GNOME com acentos iguais ao US-International do Windows: layout `us+intl`, `.XCompose` para o `ç` e armadilhas (`us+altgr-intl`, `.Xmodmap`)
- [[glab-credential-helper-caminho-velho]] — push/fetch no GitLab falha com `/usr/bin/glab: not found` (helper do `~/.gitconfig` no caminho velho do glab); contorna com `git -c credential…helper=` e correção definitiva
- [[vpn-forticlient-cookie-deslocado]] — VPN FortiClient (GUI 2017) com dois defeitos: (1) bug de parse desloca o cookie (`cookie=(null)`, 302 para `/remote/login`), (2) túnel sobe mas nada passa porque `vpn.contabilizei.com.br` tem 2 IPs e só um ganha rota pela Wi-Fi (loop no `ppp0`); diagnóstico, `ip route add` e `/etc/hosts`
- [[backup-bruno-dbeaver]] — backup/restauração da config do Bruno e do DBeaver no `ctbz-vault/config/` (`sync.sh export|import|status`), com o script do dotfiles
