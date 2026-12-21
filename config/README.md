# Configuração das ferramentas (CTBZ)

Cópia portátil da configuração do Bruno e do DBeaver da máquina CTBZ, para restaurar num notebook novo. O código é o mesmo do dotfiles (`~/dotfiles/.config/bruno/sync.py` e `~/dotfiles/.config/dbeaver/sync.py`): cada `sync.sh` daqui só aponta o script para esta pasta (`BRUNO_SAVED_DIR` / `DBEAVER_SAVED_DIR`). Detalhes do que entra, do que fica de fora e das opções nos READMEs do dotfiles (`~/dotfiles/.config/bruno/README.md`, `~/dotfiles/.config/dbeaver/README.md`).

```bash
./config/bruno/sync.sh export      # salva o Bruno (~/.config/bruno) em config/bruno/
./config/dbeaver/sync.sh export    # salva o DBeaver (~/.local/share/DBeaverData) em config/dbeaver/data/
./config/<app>/sync.sh status      # o que foi detectado e o que está salvo
./config/<app>/sync.sh import      # restaura (feche o app antes; backup em config/<app>/.backups/)
```

- Funciona no Linux nativo (a máquina CTBZ) e no Windows/WSL.
- Não vão para o git: `secrets.json`/cookies do Bruno e `credentials-config.json` do DBeaver. Usuários e senhas das conexões ficam no cofre de cada app e no `~/.pgpass` (gerado por `~/dotfiles/ctbz/dbeaver-to-pgservice`); em máquina nova, preencher de novo.
- Os caminhos das collections ficam como `~/...`; no `preferences.json` do Bruno os caminhos de "últimas collections" ficam absolutos (mesmo usuário de domínio).
- Requer o `~/dotfiles` clonado e o PyYAML (`python3-yaml`) para o Bruno.
