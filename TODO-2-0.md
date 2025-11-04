# TODO: Migração para v2.0 (TUI)

Este documento rastreia o progresso da migração do Rebel Scum para a versão 2.0 com Terminal User Interface (TUI) usando Textual.

## Status Geral
- **Branch**: `v2.0-tui`
- **Framework TUI**: Textual (https://textual.textualize.io/)
- **Estado Atual**: ✅ Fase 5 concluída - Testes implementados com 84% coverage
- **Última Atualização**: 2025-11-04
- **Progresso**: ████████████████████ 90% (Fases 1, 2, 3, 4, 5 completas)

## Fase 1: Estrutura do Projeto ✅

- [x] Criar branch `v2.0-tui`
- [x] Mover código v1.0 para `legacy/`
- [x] Criar estrutura de diretórios:
  - [x] `rebelscum/` (pacote principal)
  - [x] `rebelscum/core/` (lógica de negócio)
  - [x] `rebelscum/tui/` (interface TUI)

## Fase 2: Refatoração do Core (Lógica de Negócio) ✅

### 2.1 Config Management
- [x] Criar `rebelscum/core/config.py`
  - [x] Classe `ConfigManager` para gerenciar configurações
  - [x] Carregar/salvar YAML em `~/.rebelscum/config.yml`
  - [x] Validação de paths (verificar se existem)
  - [x] Gerar config padrão na primeira execução
  - [x] Método para editar config (`update_paths()`)

### 2.2 Backup Operations
- [x] Criar `rebelscum/core/backup.py`
  - [x] Classe `BackupManager`
  - [x] Método `list_worlds()` - listar mundos no CDDA folder
  - [x] Método `create_backup(world, name)` - criar ZIP
  - [x] Método `list_backups()` - listar todos os backups
  - [x] Método `list_backups(world_name)` - backups de um mundo específico
  - [x] Método `restore_backup(backup)` - restaurar ZIP
  - [x] Método `delete_backup(backup)` - remover backup (nova feature)
  - [x] Suporte a callbacks para progress updates (para TUI)

### 2.3 Utilities
- [x] Criar `rebelscum/core/utils.py`
  - [x] Migrar `make_filesystem_safe()` de `legacy/utils.py`
  - [x] Migrar `extract_world_name()` de `legacy/utils.py`
  - [x] Adicionar `format_file_size()` - exibir tamanho humano-legível
  - [x] Adicionar `format_timestamp()` - formatar datas dos backups
  - [x] Adicionar `extract_backup_timestamp()` - extrair timestamp de filename
  - [x] Adicionar `extract_custom_name()` - extrair nome customizado
  - [x] Adicionar `get_directory_size()` - calcular tamanho de diretório

### 2.4 Models/Data Classes
- [x] Criar `rebelscum/core/models.py`
  - [x] `@dataclass World` - representa um mundo CDDA
  - [x] `@dataclass Backup` - representa um backup (path, world, timestamp, size)
  - [x] `@dataclass AppConfig` - representa configuração

## Fase 3: Interface TUI (Textual) ✅

### 3.1 App Principal
- [x] Criar `rebelscum/tui/app.py`
  - [x] Classe `RebelScumApp(App)` - app principal Textual
  - [x] Layout principal com header/footer
  - [x] Keybindings globais (q=quit, b=backup, r=restore, c=config)
  - [x] ASCII logo do Rebel Scum (dinamicamente importado de logo.py)
  - [x] Menu principal com botões (Backup/Restore/Config/Exit)
  - [x] Status bar para mensagens
  - [x] Navegação entre telas usando push_screen()
  - [x] Tema vintage/retro amber monochrome (80 colunas fixas)

### 3.2 Telas (Screens)
- [x] Criar `rebelscum/tui/screens.py`
  - [x] `BackupScreen` - selecionar mundo e criar backup
    - [x] ListView com mundos disponíveis
    - [x] Campo para nome opcional do backup
    - [x] Navegação por teclado (arrow keys, enter, esc)
  - [x] `RestoreScreen` - selecionar backup para restaurar
    - [x] ListView com backups disponíveis
    - [x] Botões Restore/Delete/Cancel
    - [x] Navegação por teclado (arrow keys, enter, delete, esc)
  - [x] `ConfigScreen` - editar paths de config
    - [x] Input fields para CDDA folder e Backup folder
    - [x] Validação de paths
    - [x] Save/Cancel com Ctrl+S e ESC

### 3.3 Widgets Customizados
- [x] Usar Textual ListView com ListItem nativo (suficiente para MVP)
- [ ] `ProgressPanel` - painel de progresso para ZIP ops (TODO: futuro)
- [ ] `ConfirmDialog` - confirmação para ações destrutivas (TODO: futuro)

### 3.4 Funcionalidades TUI
- [x] Suporte completo a teclado (100% navegável)
- [x] Suporte a mouse (nice to have)
- [x] Mensagens de status com formato [OK], [ERROR], [INFO], [!]
- [x] Listagem de worlds com tamanho
- [x] Listagem de backups com timestamp, nome customizado e tamanho
- [x] Delete backup direto da RestoreScreen
- [ ] Progress bars em tempo real durante ZIP (TODO: requer threading)
- [ ] Ordenação de listas (por data, nome, tamanho) (TODO: futuro)
- [ ] Busca/filtro em listas (TODO: futuro)

## Fase 4: Entry Point e CLI ✅

- [x] Criar `rebelscum/cli.py`
  - [x] Entry point principal: `def main()`
  - [x] Argparse para argumentos opcionais:
    - [x] `--legacy` - rodar versão v1.0 (CLI simples)
    - [x] `--config PATH` - usar config alternativo
    - [x] `--version` - mostrar versão
  - [x] Inicializar config
  - [x] Lançar TUI app

- [x] Criar `rebelscum.py` na raiz (compatibilidade)
  - [x] Wrapper que chama `rebelscum.cli.main()`

## Fase 5: Testes e Qualidade ✅

- [x] Criar `tests/` directory
  - [x] `test_config.py` - testar carregamento/salvamento config
  - [x] `test_backup.py` - testar operações de backup/restore
  - [x] `test_utils.py` - testar funções utilitárias
- [x] Adicionar type hints em todo código
- [x] Documentação docstrings (Google style)
- [x] Testar em Linux (80 testes, 84% coverage)
- [ ] Testar em Windows/macOS (TODO: manual testing required)

## Fase 6: Build e Deploy 🚧

- [x] Atualizar `requirements.txt`
  - [x] Adicionar `textual`
  - [x] Remover `colorama` (não necessário com Textual)
  - [x] Comentar `tqdm` (Textual tem progress bars próprias)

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

- [x] Atualizar `CLAUDE.md`
  - [x] Nova arquitetura v2.0
  - [x] Comandos de desenvolvimento
  - [x] Referência ao TODO-2-0.md

- [x] Criar `DEVELOPMENT.md`
  - [x] Guia de desenvolvimento completo
  - [x] Estrutura do projeto
  - [x] Comandos úteis
  - [x] Troubleshooting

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

## Resumo de Progresso

### ✅ Completado
- **Fase 1**: Estrutura do Projeto (branch, diretórios, migração de v1.0)
- **Fase 2**: Core Business Logic (models, config, backup, utils)
- **Fase 3**: Interface TUI (app, screens, navigation, keyboard support)
- **Fase 4**: CLI Entry Point (argparse, wrappers, flags)
- **Fase 5**: Testes e Qualidade (80 testes, 84% coverage, type hints, docstrings)
- **Documentação**: CLAUDE.md, DEVELOPMENT.md, TODO-2-0.md

### 🚧 Em Andamento
- **Fase 6**: Build e Deploy (pyproject.toml, PyInstaller, README)

### 🔜 Próximos Passos
1. Criar `pyproject.toml` com Poetry/setuptools
2. Testar build com PyInstaller (incluir Textual resources)
3. Atualizar README.md com screenshots e instruções
4. Testar em Windows e macOS
5. Considerar features extras da Fase 7

---

**Última atualização**: 2025-11-04
**Responsável**: Cristiano Dias + Claude Code
