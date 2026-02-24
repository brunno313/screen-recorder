#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Utilitários do Screen Recorder
"""

from pathlib import Path
from typing import Optional


def get_xdg_user_dir(dir_type: str) -> Optional[Path]:
    """
    Obtém o diretório XDG do usuário (respeita localização do sistema)

    Args:
        dir_type: Tipo do diretório (VIDEOS, DOWNLOAD, DOCUMENTS, etc.)

    Returns:
        Path do diretório ou None se não encontrado
    """
    user_dirs_file = Path.home() / ".config" / "user-dirs.dirs"

    if user_dirs_file.exists():
        try:
            content = user_dirs_file.read_text()
            for line in content.split('\n'):
                if line.startswith(f'XDG_{dir_type}_DIR='):
                    path_str = line.split('=', 1)[1].strip().strip('"')
                    path_str = path_str.replace('$HOME', str(Path.home()))
                    path = Path(path_str)
                    if path.exists():
                        return path
        except Exception:
            pass

    fallbacks = {
        'VIDEOS': ['Videos', 'Vídeos', 'videos'],
        'DOWNLOAD': ['Downloads', 'downloads'],
        'DOCUMENTS': ['Documents', 'Documentos', 'documents'],
        'PICTURES': ['Pictures', 'Imagens', 'pictures'],
    }

    for name in fallbacks.get(dir_type, []):
        path = Path.home() / name
        if path.exists():
            return path

    return None
