#!/bin/bash
# Script para executar o Gravador de Tela

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

python3 -m screen_recorder "$@"
