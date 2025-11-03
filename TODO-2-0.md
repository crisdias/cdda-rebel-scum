# TODO: Migração para v2.0 (TUI)

Este documento rastreia o progresso da migração do Rebel Scum para a versão 2.0 com Terminal User Interface (TUI) usando Textual.

## Status Geral
- **Branch**: `v2.0-tui`
- **Framework TUI**: Textual (https://textual.textualize.io/)
- **Estado Atual**: 🚧 Em desenvolvimento

## Fase 1: Estrutura do Projeto ✅

- [x] Criar branch `v2.0-tui`
- [x] Mover código v1.0 para `legacy/`
- [x] Criar estrutura de diretórios:
  - [x] `rebelscum/` (pacote principal)
  - [x] `rebelscum/core/` (lógica de negócio)
  - [x] `rebelscum/tui/` (interface TUI)

## Fase 2: Refatoração do Core (Lógica de Negócio) 🚧

### 2.1 Config Management
- [ ] Criar `rebelscum/core/config.py`
  - [ ] Classe `Config` para gerenciar configurações
  - [ ] Carregar/salvar YAML em `~/.rebelscum/config.yml`
  - [ ] Validação de paths (verificar se existem)
  - [ ] Gerar config padrão na primeira execução
  - [ ] Método para editar config via TUI

### 2.2 Backup Operations
- [ ] Criar `rebelscum/core/backup.py`
  - [ ] Classe `BackupManager`
  - [ ] Método `list_worlds()` - listar mundos no CDDA folder
  - [ ] Método `create_backup(world, name)` - criar ZIP
  - [ ] Método `list_backups()` - listar todos os backups
  - [ ] Método `find_backups_for_world(world)` - backups de um mundo específico
  - [ ] Método `restore_backup(backup, world)` - restaurar ZIP
  - [ ] Método `delete_backup(backup)` - remover backup (nova feature)
  - [ ] Suporte a callbacks para progress updates (para TUI)

### 2.3 Utilities
- [ ] Criar `rebelscum/core/utils.py`
  - [ ] Migrar `make_filesystem_safe()` de `legacy/utils.py`
  - [ ] Migrar `extract_world_name()` de `legacy/utils.py`
  - [ ] Adicionar `format_file_size()` - exibir tamanho humano-legível
  - [ ] Adicionar `format_timestamp()` - formatar datas dos backups

### 2.4 Models/Data Classes
- [ ] Criar `rebelscum/core/models.py`
  - [ ] `@dataclass World` - representa um mundo CDDA
  - [ ] `@dataclass Backup` - representa um backup (path, world, timestamp, size)
  - [ ] `@dataclass AppConfig` - representa configuração

## Fase 3: Interface TUI (Textual) 🔜

### 3.1 App Principal
- [ ] Criar `rebelscum/tui/app.py`
  - [ ] Classe `RebelScumApp(App)` - app principal Textual
  - [ ] Layout principal com header/footer
  - [ ] Navegação entre telas
  - [ ] Keybindings globais (q=quit, ?=help)
  - [ ] Tema customizado (cores cyberpunk/terminal)

### 3.2 Telas (Screens)
- [ ] Criar `rebelscum/tui/screens.py`
  - [ ] `MainMenuScreen` - menu principal (Backup / Restore / Config / Exit)
  - [ ] `BackupScreen` - selecionar mundo e criar backup
  - [ ] `RestoreScreen` - selecionar mundo e backup para restaurar
  - [ ] `ConfigScreen` - editar paths de config
  - [ ] `ConfirmDialog` - confirmação para ações destrutivas

### 3.3 Widgets Customizados
- [ ] Criar `rebelscum/tui/widgets.py`
  - [ ] `WorldList` - lista de mundos com metadata (última modificação)
  - [ ] `BackupList` - lista de backups com tamanho, data
  - [ ] `ProgressPanel` - painel de progresso para ZIP ops
  - [ ] `LogoHeader` - header com ASCII logo do Rebel Scum

### 3.4 Funcionalidades TUI
- [ ] Suporte a mouse e teclado
- [ ] Progress bars em tempo real durante ZIP
- [ ] Ordenação de listas (por data, nome, tamanho)
- [ ] Busca/filtro em listas
- [ ] Preview de informações do backup (hover/seleção)
- [ ] Mensagens de erro/sucesso com notificações

## Fase 4: Entry Point e CLI 🔜

- [ ] Criar `rebelscum/cli.py`
  - [ ] Entry point principal: `def main()`
  - [ ] Argparse para argumentos opcionais:
    - [ ] `--legacy` - rodar versão v1.0 (CLI simples)
    - [ ] `--config PATH` - usar config alternativo
    - [ ] `--version` - mostrar versão
  - [ ] Inicializar config
  - [ ] Lançar TUI app

- [ ] Criar `rebelscum.py` na raiz (compatibilidade)
  - [ ] Wrapper que chama `rebelscum.cli.main()`

## Fase 5: Testes e Qualidade 🔜

- [ ] Criar `tests/` directory
  - [ ] `test_config.py` - testar carregamento/salvamento config
  - [ ] `test_backup.py` - testar operações de backup/restore
  - [ ] `test_utils.py` - testar funções utilitárias
- [ ] Adicionar type hints em todo código
- [ ] Documentação docstrings (Google style)
- [ ] Testar em Linux/Windows/macOS

## Fase 6: Build e Deploy 🔜

- [ ] Atualizar `requirements.txt`
  - [ ] Adicionar `textual`
  - [ ] Remover `colorama` (não necessário com Textual)
  - [ ] Manter `ruamel.yaml`, `tqdm` (se usado em core)

- [ ] Atualizar/criar `pyproject.toml`
  - [ ] Configurar Poetry ou setuptools
  - [ ] Entry point: `rebelscum = rebelscum.cli:main`

- [ ] Criar novo script de build
  - [ ] `build.py` ou atualizar `compile.bat`
  - [ ] PyInstaller com Textual (testar bundling de recursos)
  - [ ] Testar executável standalone

- [ ] Atualizar `README.md`
  - [ ] Screenshots/GIFs da TUI
  - [ ] Instruções atualizadas
  - [ ] Mencionar versão v1.0 em legacy/

- [ ] Atualizar `CLAUDE.md`
  - [ ] Nova arquitetura v2.0
  - [ ] Comandos de desenvolvimento

## Fase 7: Features Extras (Nice to Have) 💡

- [ ] **Backup automático periódico** - monitor de mudanças no save folder
- [ ] **Compressão seletiva** - escolher o que incluir no backup
- [ ] **Tags/categorias** - organizar backups por tags
- [ ] **Diff viewer** - comparar dois backups
- [ ] **Cloud sync** - backup para Google Drive/Dropbox (opcional)
- [ ] **Multi-profile** - múltiplas configs (ex: CDDA stable vs experimental)
- [ ] **Backup notes** - adicionar notas a cada backup
- [ ] **Import v1.0 backups** - migrar backups antigos

## Notas de Desenvolvimento

### Decisões de Design
- **Por que Textual?** - Framework moderno, rico, boa documentação, async-ready
- **Separação core/tui** - Permite futura GUI (Qt/Tkinter) ou web interface
- **Manter v1.0** - Usuários podem preferir CLI simples, fallback se TUI quebrar

### Dependências Principais
```
textual>=0.47.0
ruamel.yaml>=0.18.0
```

### Comandos Úteis Durante Desenvolvimento
```bash
# Rodar app em modo dev (hot reload)
textual run --dev rebelscum/cli.py

# Rodar com console de debug
textual console
textual run --dev rebelscum/cli.py

# Instalar deps de dev
pip install textual-dev pytest
```

### Referências
- Textual docs: https://textual.textualize.io/
- Textual examples: https://github.com/Textualize/textual/tree/main/examples
- CDDA wiki: https://cddawiki.chezzo.com/

---

**Última atualização**: 2025-11-03
**Responsável**: Cristiano Dias + Claude Code
