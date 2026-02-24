# Screen Recorder - Gravador de Tela

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

Aplicativo para gravar a tela do computador e salvar como GIF ou vídeo (MP4).

![Screenshot](docs/screenshot.png)

## Funcionalidades

- **Seleção de área**: Tela inteira (com seleção de monitor) ou região personalizada
- **Múltiplos formatos**: MP4 e GIF
- **FPS configurável**: De 10 a 60 FPS
- **Countdown**: Contagem regressiva antes de iniciar
- **Hotkey**: Pressione F9 para iniciar/parar gravação
- **Escolha de nome**: Defina o nome e local do arquivo antes de salvar

## Requisitos

- Python 3.8+
- FFmpeg com suporte a x11grab
- Tkinter (python3-tk)
- slop (opcional, para seleção visual de área)

## Instalação

### Instalação das dependências (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3 python3-tk ffmpeg slop
```

**Nota:** `slop` é opcional mas altamente recomendado para seleção visual de área com o mouse. Sem ele, a seleção de região usa um diálogo manual.

### Instalação global do aplicativo

```bash
sudo ./install_global.sh
```

## Uso

### Executar localmente

```bash
./run.sh
# ou
python3 -m screen_recorder
# ou
python3 main.py
```

### Executar após instalação global

```bash
screen-recorder
```

Ou procure por "Gravador de Tela" no menu de aplicações.

## Como usar

1. Selecione o modo de captura (Tela Inteira ou Região)
2. Configure FPS e formato de saída desejado
3. Clique em "Gravar" ou pressione F9
4. Aguarde o countdown de 3 segundos
5. Realize a gravação
6. Clique em "Parar" ou pressione F9 novamente
7. Escolha o nome e local para salvar o arquivo

## Estrutura do Projeto

```
screen-recorder/
├── screen_recorder/          # Pacote principal
│   ├── __init__.py           # Entry point e exports
│   ├── __main__.py           # Suporte a python -m
│   ├── app.py                # Interface gráfica principal
│   ├── recorder.py           # Lógica de gravação (FFmpeg)
│   ├── area_selector.py      # Seleção de área de gravação
│   ├── monitors.py           # Detecção de monitores
│   ├── dialogs.py            # Diálogos (salvar, countdown)
│   └── utils.py              # Utilitários
├── main.py                   # Entry point alternativo
├── install_global.sh         # Script de instalação
├── uninstall.sh              # Script de desinstalação
├── run.sh                    # Script para execução local
├── pyproject.toml            # Configuração do projeto
└── README.md
```

## Desenvolvimento

### Configurar ambiente

```bash
# Clone o repositório
git clone https://github.com/brunosantana/screen-recorder.git
cd screen-recorder

# Crie um ambiente virtual (opcional, mas recomendado)
python3 -m venv .venv
source .venv/bin/activate

# Instale as dependências de desenvolvimento
pip install -e ".[dev]"
```

### Comandos úteis

```bash
# Executar o aplicativo
python3 -m screen_recorder

# Verificar código com linter
ruff check .

# Formatar código
ruff format .

# Verificar tipos (opcional)
mypy screen_recorder/
```

### Convenções

- Código em Python 3.8+
- Formatação com [Ruff](https://docs.astral.sh/ruff/)
- Docstrings em português
- Commits em português ou inglês

## Contribuindo

Contribuições são bem-vindas! Veja [CONTRIBUTING.md](CONTRIBUTING.md) para detalhes sobre como contribuir.

## Desinstalação

```bash
sudo /opt/screen-recorder/uninstall.sh
```

## Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.
