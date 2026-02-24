# Contribuindo para o Screen Recorder

Obrigado pelo interesse em contribuir! Este documento explica como você pode ajudar a melhorar o projeto.

## Como Contribuir

### Reportando Bugs

Se você encontrou um bug, por favor abra uma [issue](https://github.com/brunno313/screen-recorder/issues/new?template=bug_report.md) com:

- Descrição clara do problema
- Passos para reproduzir
- Comportamento esperado vs. atual
- Versão do Python e sistema operacional
- Screenshots se aplicável

### Sugerindo Funcionalidades

Tem uma ideia? Abra uma [issue](https://github.com/brunno313/screen-recorder/issues/new?template=feature_request.md) descrevendo:

- O problema que a funcionalidade resolve
- Como você imagina a solução
- Alternativas que você considerou

### Enviando Pull Requests

1. **Fork** o repositório
2. **Clone** seu fork:
   ```bash
   git clone https://github.com/seu-usuario/screen-recorder.git
   cd screen-recorder
   ```

3. **Crie uma branch** para sua feature/fix:
   ```bash
   git checkout -b feature/minha-feature
   # ou
   git checkout -b fix/correcao-bug
   ```

4. **Configure o ambiente de desenvolvimento**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```

5. **Faça suas alterações** seguindo as convenções do projeto

6. **Verifique o código**:
   ```bash
   ruff check .
   ruff format .
   ```

7. **Commit** suas alterações:
   ```bash
   git add .
   git commit -m "feat: adiciona nova funcionalidade X"
   ```

8. **Push** para seu fork:
   ```bash
   git push origin feature/minha-feature
   ```

9. **Abra um Pull Request** no repositório original

## Convenções de Código

### Estilo

- Python 3.8+ compatível
- Formatação com [Ruff](https://docs.astral.sh/ruff/)
- Linha máxima: 100 caracteres
- Indentação: 4 espaços
- Docstrings em português

### Estrutura de Commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` nova funcionalidade
- `fix:` correção de bug
- `docs:` alterações na documentação
- `style:` formatação, sem mudança de código
- `refactor:` refatoração de código
- `test:` adição ou correção de testes
- `chore:` manutenção, dependências, etc.

Exemplos:
```
feat: adiciona suporte a gravação de áudio
fix: corrige crash ao selecionar região inválida
docs: atualiza instruções de instalação
```

### Organização do Código

```
screen_recorder/
├── __init__.py      # Exports públicos
├── app.py           # Interface gráfica (ScreenRecorderGUI)
├── recorder.py      # Lógica de gravação (ScreenRecorder)
├── area_selector.py # Seleção de área
├── monitors.py      # Detecção de monitores
├── dialogs.py       # Diálogos auxiliares
└── utils.py         # Utilitários gerais
```

## Ambiente de Desenvolvimento

### Dependências de Sistema

```bash
sudo apt install python3 python3-tk python3-venv ffmpeg slop
```

### Dependências Python

```bash
pip install -e ".[dev]"
```

Isso instala:
- `ruff` - linter e formatter
- `mypy` - verificação de tipos (opcional)
- `pytest` - testes (quando houver)

### Comandos Úteis

```bash
# Executar aplicativo
python3 -m screen_recorder

# Verificar código
ruff check .

# Formatar código
ruff format .

# Verificar tipos
mypy screen_recorder/
```

## Dúvidas?

Se tiver dúvidas, abra uma issue com a tag `question` ou entre em contato com os mantenedores.

Obrigado por contribuir! 🎉
