#!/bin/bash
# Script de instalação global do Gravador de Tela

set -e

APP_NAME="screen-recorder"
INSTALL_DIR="/opt/screen-recorder"
DESKTOP_FILE="/usr/share/applications/screen-recorder.desktop"
BIN_LINK="/usr/local/bin/screen-recorder"

echo "==================================="
echo "  Instalação do Gravador de Tela"
echo "==================================="
echo ""

# Verifica se está rodando como root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Este script precisa ser executado como root (sudo)"
    echo "   Execute: sudo ./install_global.sh"
    exit 1
fi

# Verifica dependências
echo "Verificando dependências..."

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 não encontrado. Instalando..."
    apt update && apt install -y python3
fi

if ! python3 -c "import tkinter" 2>/dev/null; then
    echo "❌ Tkinter não encontrado. Instalando..."
    apt update && apt install -y python3-tk
fi

if ! command -v ffmpeg &> /dev/null; then
    echo "❌ FFmpeg não encontrado. Instalando..."
    apt update && apt install -y ffmpeg
fi

if ! command -v xdpyinfo &> /dev/null; then
    echo "⚠️  xdpyinfo não encontrado. Instalando..."
    apt update && apt install -y x11-utils
fi

if ! command -v slop &> /dev/null; then
    echo "⚠️  slop não encontrado. Instalando (para seleção visual de área)..."
    apt update && apt install -y slop
fi

echo "✅ Todas as dependências estão instaladas"
echo ""

# Cria diretório de instalação
echo "Instalando em $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"

# Copia arquivos
cp -r "$(dirname "$0")"/* "$INSTALL_DIR/"

# Torna os scripts executáveis
chmod +x "$INSTALL_DIR/main.py"
chmod +x "$INSTALL_DIR/run.sh" 2>/dev/null || true

# Cria link simbólico para execução via terminal
echo "Criando comando '$APP_NAME'..."
cat > "$BIN_LINK" << 'EOF'
#!/bin/bash
cd /opt/screen-recorder
python3 -m screen_recorder "$@"
EOF
chmod +x "$BIN_LINK"

# Cria arquivo .desktop para o menu de aplicações
echo "Criando entrada no menu de aplicações..."
cat > "$DESKTOP_FILE" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Gravador de Tela
GenericName=Screen Recorder
Comment=Grava a tela e salva como GIF ou vídeo
Exec=/usr/local/bin/screen-recorder
Icon=camera-video
Terminal=false
Categories=AudioVideo;Video;Recorder;GTK;
Keywords=screen;recorder;gif;video;capture;gravador;tela;
StartupNotify=true
EOF

# Atualiza cache de aplicações desktop
update-desktop-database /usr/share/applications/ 2>/dev/null || true

echo ""
echo "==================================="
echo "  ✅ Instalação concluída!"
echo "==================================="
echo ""
echo "Você pode iniciar o programa de duas formas:"
echo ""
echo "  1. Pelo terminal: screen-recorder"
echo ""
echo "  2. Pelo menu de aplicações:"
echo "     Procure por 'Gravador de Tela'"
echo ""
echo "Atalho: F9 para iniciar/parar gravação"
echo ""
echo "Para desinstalar, execute: sudo /opt/screen-recorder/uninstall.sh"
echo ""
