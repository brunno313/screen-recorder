#!/usr/bin/env python3
"""
Area Selector - Seletor de área de gravação
Janela transparente para selecionar região da tela
"""

import subprocess
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from .monitors import MonitorInfo, SelectedArea, get_monitors


def _check_slop() -> bool:
    """Verifica se slop está instalado"""
    try:
        result = subprocess.run(["which", "slop"], capture_output=True, text=True)
        return result.returncode == 0
    except Exception:
        return False


def select_area_with_slop() -> Optional[SelectedArea]:
    """Usa slop para seleção de área (transparente nativo)"""
    try:
        result = subprocess.run(
            ["slop", "-f", "%x %y %w %h", "-b", "3", "-c", "0,1,0,0.4"],
            capture_output=True,
            text=True,
        )

        if result.returncode == 0 and result.stdout.strip():
            parts = result.stdout.strip().split()
            if len(parts) == 4:
                x, y, w, h = map(int, parts)
                if w >= 50 and h >= 50:
                    return SelectedArea(x=x, y=y, width=w, height=h)
    except Exception:
        pass

    return None


class AreaSelectorDialog:
    """Diálogo para seleção manual de área (fallback)"""

    def __init__(self, parent):
        self.parent = parent
        self.result: Optional[SelectedArea] = None
        self.monitors = get_monitors()

    def show(self) -> Optional[SelectedArea]:
        """Mostra o diálogo e retorna a área selecionada"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Selecionar Área de Gravação")
        self.dialog.geometry("450x350")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - 450) // 2
        y = (self.dialog.winfo_screenheight() - 350) // 2
        self.dialog.geometry(f"+{x}+{y}")

        main_frame = ttk.Frame(self.dialog, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="Definir Área de Gravação", font=("Helvetica", 12, "bold")).pack(
            pady=(0, 15)
        )

        info_frame = ttk.LabelFrame(main_frame, text="Dica", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(
            info_frame,
            text="Para seleção visual com o mouse, instale 'slop':\nsudo apt install slop",
            foreground="gray",
            font=("Helvetica", 9),
        ).pack()

        preset_frame = ttk.LabelFrame(main_frame, text="Presets de Monitor", padding="10")
        preset_frame.pack(fill=tk.X, pady=(0, 15))

        for m in self.monitors:
            btn_text = f"{m.name}: {m.width}x{m.height}"
            if m.is_primary:
                btn_text += " (Principal)"

            btn = ttk.Button(
                preset_frame,
                text=btn_text,
                command=lambda mon=m: self._set_from_monitor(mon),  # type: ignore[misc]
            )
            btn.pack(fill=tk.X, pady=2)

        manual_frame = ttk.LabelFrame(main_frame, text="Coordenadas Manuais", padding="10")
        manual_frame.pack(fill=tk.X, pady=(0, 15))

        coords_frame = ttk.Frame(manual_frame)
        coords_frame.pack(fill=tk.X)

        ttk.Label(coords_frame, text="X:").grid(row=0, column=0, padx=5, pady=5)
        self.x_var = tk.StringVar(value="0")
        ttk.Entry(coords_frame, textvariable=self.x_var, width=8).grid(
            row=0, column=1, padx=5, pady=5
        )

        ttk.Label(coords_frame, text="Y:").grid(row=0, column=2, padx=5, pady=5)
        self.y_var = tk.StringVar(value="0")
        ttk.Entry(coords_frame, textvariable=self.y_var, width=8).grid(
            row=0, column=3, padx=5, pady=5
        )

        ttk.Label(coords_frame, text="Largura:").grid(row=1, column=0, padx=5, pady=5)
        self.w_var = tk.StringVar(value="800")
        ttk.Entry(coords_frame, textvariable=self.w_var, width=8).grid(
            row=1, column=1, padx=5, pady=5
        )

        ttk.Label(coords_frame, text="Altura:").grid(row=1, column=2, padx=5, pady=5)
        self.h_var = tk.StringVar(value="600")
        ttk.Entry(coords_frame, textvariable=self.h_var, width=8).grid(
            row=1, column=3, padx=5, pady=5
        )

        primary = next(
            (m for m in self.monitors if m.is_primary), self.monitors[0] if self.monitors else None
        )
        if primary:
            self._set_from_monitor(primary)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X)

        ttk.Button(btn_frame, text="Cancelar", command=self._on_cancel).pack(
            side=tk.RIGHT, padx=(5, 0)
        )
        ttk.Button(btn_frame, text="Confirmar", command=self._on_confirm).pack(side=tk.RIGHT)

        self.dialog.bind("<Escape>", lambda e: self._on_cancel())
        self.dialog.bind("<Return>", lambda e: self._on_confirm())

        self.dialog.wait_window()
        return self.result

    def _set_from_monitor(self, monitor: MonitorInfo):
        """Preenche campos com dados do monitor"""
        self.x_var.set(str(monitor.x))
        self.y_var.set(str(monitor.y))
        self.w_var.set(str(monitor.width))
        self.h_var.set(str(monitor.height))

    def _on_confirm(self):
        """Confirma a seleção"""
        try:
            x = int(self.x_var.get())
            y = int(self.y_var.get())
            w = int(self.w_var.get())
            h = int(self.h_var.get())

            if w < 50 or h < 50:
                messagebox.showwarning("Aviso", "Tamanho mínimo: 50x50", parent=self.dialog)
                return

            self.result = SelectedArea(x=x, y=y, width=w, height=h)
            self.dialog.destroy()
        except ValueError:
            messagebox.showwarning("Aviso", "Digite valores numéricos válidos", parent=self.dialog)

    def _on_cancel(self):
        """Cancela a seleção"""
        self.result = None
        self.dialog.destroy()


class AreaSelector:
    """Seletor de área - usa slop se disponível, senão diálogo manual"""

    def __init__(self, parent):
        self.parent = parent
        self.result: Optional[SelectedArea] = None
        self.has_slop = _check_slop()

    def select(self) -> Optional[SelectedArea]:
        """
        Abre o seletor de área e retorna a área selecionada

        Returns:
            SelectedArea ou None se cancelado
        """
        if self.has_slop:
            return select_area_with_slop()
        else:
            dialog = AreaSelectorDialog(self.parent)
            return dialog.show()
