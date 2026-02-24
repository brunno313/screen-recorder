#!/bin/bash
# Script de desinstalação do Gravador de Tela

set -e

APP_NAME="screen-recorder"
INSTALL_DIR="/opt/screen-recorder"
DESKTOP_FILE="/usr/share/applications/screen-recorder.desktop"
BIN_LINK="/usr/local/bin/screen-recorder"

echo "==================================="
echo "  Desinstalação do Gravador de Tela"
echo "==================================="
echo ""

# Verifica se está rodando como root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Este script precisa ser executado como root (sudo)"
    echo "   Execute: sudo ./uninstall.sh"
    exit 1
fi

# Confirma desinstalação
read -p "Deseja realmente desinstalar o Gravador de Tela? [s/N] " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Ss]$ ]]; then
    echo "Desinstalação cancelada."
    exit 0
fi

echo ""
echo "Removendo arquivos..."

# Remove link simbólico
if [ -L "$BIN_LINK" ]; then
    rm -f "$BIN_LINK"
    echo "✅ Comando '$APP_NAME' removido"
fi

# Remove arquivo .desktop
if [ -f "$DESKTOP_FILE" ]; then
    rm -f "$DESKTOP_FILE"
    echo "✅ Entrada do menu removida"
fi

# Remove diretório de instalação
if [ -d "$INSTALL_DIR" ]; then
    rm -rf "$INSTALL_DIR"
    echo "✅ Arquivos do programa removidos"
fi

# Atualiza cache de aplicações desktop
update-desktop-database /usr/share/applications/ 2>/dev/null || true

echo ""
echo "==================================="
echo "  ✅ Desinstalação concluída!"
echo "==================================="
echo ""
echo "O Gravador de Tela foi removido do sistema."
echo ""
echo "Nota: As dependências (ffmpeg, python3-tk, xdotool)"
echo "não foram removidas pois podem ser usadas por outros programas."
echo ""
