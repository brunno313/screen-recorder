#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Screen Recorder - Gravador de Tela para Linux

Aplicativo para gravar a tela do computador e salvar como GIF ou vídeo (MP4).
"""

__version__ = "1.0.0"
__author__ = "Screen Recorder Contributors"

from .app import ScreenRecorderGUI
from .recorder import RecordingArea, ScreenRecorder

__all__ = [
    "ScreenRecorderGUI",
    "ScreenRecorder",
    "RecordingArea",
    "main",
]


def main():
    """Função principal - inicia a aplicação"""
    import tkinter as tk

    root = tk.Tk()
    ScreenRecorderGUI(root)
    root.mainloop()
