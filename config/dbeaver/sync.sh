#!/usr/bin/env bash
# Salva/restaura a configuração do DBeaver do ambiente CTBZ nesta pasta, usando o script do dotfiles.
# Uso: ./sync.sh export | import [--replace] [--force] | status  (detalhes no README.md)
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DBEAVER_SAVED_DIR="$here" exec python3 "$HOME/dotfiles/.config/dbeaver/sync.py" "$@"
