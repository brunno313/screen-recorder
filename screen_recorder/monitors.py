#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Detecção e gerenciamento de monitores
"""

import subprocess
import tkinter as tk
from dataclasses import dataclass
from typing import List


@dataclass
class SelectedArea:
    """Representa a área selecionada"""
    x: int
    y: int
    width: int
    height: int


@dataclass
class MonitorInfo:
    """Informações de um monitor"""
    name: str
    x: int
    y: int
    width: int
    height: int
    is_primary: bool = False

    def __str__(self):
        primary = " (Principal)" if self.is_primary else ""
        return f"{self.name}: {self.width}x{self.height}{primary}"


def get_monitors() -> List[MonitorInfo]:
    """Detecta os monitores disponíveis usando xrandr"""
    monitors = []

    try:
        result = subprocess.run(
            ['xrandr', '--query'],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return monitors

        for line in result.stdout.split('\n'):
            if ' connected' in line:
                parts = line.split()
                name = parts[0]
                is_primary = 'primary' in line

                for part in parts:
                    if 'x' in part and '+' in part:
                        try:
                            res_pos = part.split('+')
                            res = res_pos[0].split('x')
                            width = int(res[0])
                            height = int(res[1])
                            x = int(res_pos[1])
                            y = int(res_pos[2])

                            monitors.append(MonitorInfo(
                                name=name,
                                x=x,
                                y=y,
                                width=width,
                                height=height,
                                is_primary=is_primary
                            ))
                            break
                        except (ValueError, IndexError):
                            continue
    except Exception:
        pass

    if not monitors:
        try:
            root = tk.Tk()
            root.withdraw()
            width = root.winfo_screenwidth()
            height = root.winfo_screenheight()
            root.destroy()

            monitors.append(MonitorInfo(
                name="Default",
                x=0,
                y=0,
                width=width,
                height=height,
                is_primary=True
            ))
        except Exception:
            monitors.append(MonitorInfo(
                name="Default",
                x=0,
                y=0,
                width=1920,
                height=1080,
                is_primary=True
            ))

    return monitors
