#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Screen Recorder - Interface Gráfica Principal
"""

import os
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Optional

from .area_selector import AreaSelector
from .dialogs import CountdownWindow, SaveDialog
from .monitors import MonitorInfo, get_monitors
from .recorder import RecordingArea, ScreenRecorder
from .utils import get_xdg_user_dir


class ScreenRecorderGUI:
    """Interface gráfica principal do gravador de tela"""

    def __init__(self, root):
        self.root = root
        self.root.title("Gravador de Tela")
        self.root.geometry("520x600")
        self.root.resizable(True, True)
        self.root.minsize(450, 400)

        self.recorder = ScreenRecorder()
        self.monitors = get_monitors()

        self.is_recording = False
        self.selected_area: Optional[RecordingArea] = None
        self.temp_file: Optional[str] = None
        self.recording_start_time: Optional[datetime] = None

        self.timer_id = None
        self.saved_window_position: Optional[tuple] = None

        self._check_dependencies()
        self._create_widgets()

        self.root.bind('<F9>', self._toggle_recording)

    def _save_window_position(self):
        """Salva a posição atual da janela"""
        self.root.update_idletasks()
        self.saved_window_position = (
            self.root.winfo_x(),
            self.root.winfo_y(),
            self.root.winfo_width(),
            self.root.winfo_height()
        )

    def _restore_window_position(self):
        """Restaura a janela para a posição salva"""
        if self.saved_window_position:
            x, y, w, h = self.saved_window_position
            self.root.geometry(f"{w}x{h}+{x}+{y}")
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def _check_dependencies(self):
        """Verifica se as dependências estão instaladas"""
        if not self.recorder.ffmpeg_available:
            messagebox.showerror(
                "FFmpeg não encontrado",
                "FFmpeg não está instalado!\n\n"
                "Instale com:\n"
                "sudo apt install ffmpeg"
            )

    def _create_widgets(self):
        """Cria os widgets da interface"""
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame,
            text="Gravador de Tela",
            font=("Helvetica", 18, "bold")
        )
        title_label.pack(pady=(0, 20))

        capture_frame = ttk.LabelFrame(main_frame, text="Modo de Captura", padding="10")
        capture_frame.pack(fill=tk.X, pady=(0, 15))

        self.capture_mode = tk.StringVar(value="fullscreen")

        modes = [
            ("Tela Inteira / Monitor", "fullscreen"),
            ("Região Personalizada", "region")
        ]

        for text, value in modes:
            rb = ttk.Radiobutton(
                capture_frame,
                text=text,
                variable=self.capture_mode,
                value=value,
                command=self._on_mode_changed
            )
            rb.pack(anchor=tk.W, pady=2)

        monitor_frame = ttk.Frame(capture_frame)
        monitor_frame.pack(fill=tk.X, pady=(5, 0))

        ttk.Label(monitor_frame, text="Monitor:").pack(side=tk.LEFT)

        self.monitor_var = tk.StringVar()
        monitor_names = [
            f"{m.name} ({m.width}x{m.height})" + (" *" if m.is_primary else "")
            for m in self.monitors
        ]

        primary_idx = next((i for i, m in enumerate(self.monitors) if m.is_primary), 0)
        if monitor_names:
            self.monitor_var.set(monitor_names[primary_idx])

        self.monitor_combo = ttk.Combobox(
            monitor_frame,
            textvariable=self.monitor_var,
            values=monitor_names,
            state="readonly",
            width=30
        )
        self.monitor_combo.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)
        self.monitor_combo.bind('<<ComboboxSelected>>', self._on_monitor_changed)

        self.select_region_btn = ttk.Button(
            capture_frame,
            text="Selecionar Região...",
            command=self._select_region,
            state=tk.DISABLED
        )
        self.select_region_btn.pack(anchor=tk.W, pady=(10, 0))

        self.area_label = ttk.Label(
            capture_frame,
            text="",
            foreground="gray"
        )
        self.area_label.pack(anchor=tk.W, pady=(5, 0))

        self._on_mode_changed()

        config_frame = ttk.LabelFrame(main_frame, text="Configurações", padding="10")
        config_frame.pack(fill=tk.X, pady=(0, 15))

        fps_frame = ttk.Frame(config_frame)
        fps_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(fps_frame, text="FPS:").pack(side=tk.LEFT)

        self.fps_var = tk.IntVar(value=30)
        fps_spinbox = ttk.Spinbox(
            fps_frame,
            from_=10,
            to=60,
            textvariable=self.fps_var,
            width=5
        )
        fps_spinbox.pack(side=tk.LEFT, padx=(10, 0))

        ttk.Label(fps_frame, text="(10-60)", foreground="gray").pack(side=tk.LEFT, padx=(5, 0))

        countdown_frame = ttk.Frame(config_frame)
        countdown_frame.pack(fill=tk.X)

        self.countdown_var = tk.BooleanVar(value=True)
        countdown_check = ttk.Checkbutton(
            countdown_frame,
            text="Countdown de 3 segundos antes de gravar",
            variable=self.countdown_var
        )
        countdown_check.pack(anchor=tk.W)

        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 15))

        self.record_btn = ttk.Button(
            control_frame,
            text="Gravar",
            command=self._start_recording,
            width=15
        )
        self.record_btn.pack(side=tk.LEFT, padx=(0, 10))

        self.stop_btn = ttk.Button(
            control_frame,
            text="Parar",
            command=self._stop_recording,
            width=15,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT)

        self.recording_indicator = ttk.Label(
            main_frame,
            text="",
            font=("Helvetica", 12)
        )
        self.recording_indicator.pack(pady=(0, 10))

        self.timer_label = ttk.Label(
            main_frame,
            text="00:00:00",
            font=("Courier", 24, "bold")
        )
        self.timer_label.pack(pady=(0, 15))

        self.status_label = ttk.Label(
            main_frame,
            text="Pressione F9 para iniciar/parar gravação",
            foreground="gray"
        )
        self.status_label.pack()

        ttk.Label(
            main_frame,
            text="Atalho: F9",
            font=("Helvetica", 10),
            foreground="blue"
        ).pack(side=tk.BOTTOM)

    def _on_mode_changed(self, event=None):
        """Callback quando o modo de captura muda"""
        mode = self.capture_mode.get()

        if mode == "region":
            self.select_region_btn.config(state=tk.NORMAL)
            self.monitor_combo.config(state=tk.DISABLED)
            self.area_label.config(text="Clique em 'Selecionar Região' para definir a área")
            self.selected_area = None
        else:
            self.select_region_btn.config(state=tk.DISABLED)
            self.monitor_combo.config(state="readonly")
            self._update_monitor_label()
            self.selected_area = None

    def _on_monitor_changed(self, event=None):
        """Callback quando o monitor selecionado muda"""
        self._update_monitor_label()

    def _update_monitor_label(self):
        """Atualiza o label com informações do monitor selecionado"""
        monitor = self._get_selected_monitor()
        if monitor:
            self.area_label.config(
                text=f"Área: {monitor.name} ({monitor.width}x{monitor.height}) em ({monitor.x}, {monitor.y})"
            )

    def _get_selected_monitor(self) -> Optional[MonitorInfo]:
        """Retorna o monitor selecionado"""
        selected = self.monitor_var.get()
        for i, m in enumerate(self.monitors):
            name = f"{m.name} ({m.width}x{m.height})" + (" *" if m.is_primary else "")
            if name == selected:
                return m
        return self.monitors[0] if self.monitors else None

    def _select_region(self):
        """Abre o seletor de região"""
        self._save_window_position()
        self.root.withdraw()

        self.root.after(100, self._do_select_region)

    def _do_select_region(self):
        """Executa a seleção de região"""
        try:
            selector = AreaSelector(self.root)
            area = selector.select()

            if area:
                self.selected_area = RecordingArea(
                    x=area.x,
                    y=area.y,
                    width=area.width,
                    height=area.height
                )
                self.area_label.config(
                    text=f"Área: {area.width}x{area.height} em ({area.x}, {area.y})"
                )
            else:
                self.area_label.config(text="Área: Seleção cancelada")
        except Exception as e:
            self.area_label.config(text=f"Erro na seleção: {str(e)}")
        finally:
            self._restore_window_position()

    def _toggle_recording(self, event=None):
        """Alterna entre gravar e parar (hotkey F9)"""
        if self.is_recording:
            self._stop_recording()
        else:
            self._start_recording()

    def _start_recording(self):
        """Inicia a gravação"""
        if self.is_recording:
            return

        if not self.recorder.ffmpeg_available:
            messagebox.showerror("Erro", "FFmpeg não está instalado!")
            return

        mode = self.capture_mode.get()

        if mode == "fullscreen":
            monitor = self._get_selected_monitor()
            if monitor:
                area = RecordingArea(
                    x=monitor.x,
                    y=monitor.y,
                    width=monitor.width,
                    height=monitor.height
                )
            else:
                screen_w, screen_h = self.recorder.get_screen_size()
                area = RecordingArea(x=0, y=0, width=screen_w, height=screen_h)
        else:
            if not self.selected_area:
                messagebox.showwarning("Aviso", "Selecione uma região primeiro!")
                return
            area = self.selected_area

        self._save_window_position()

        if self.countdown_var.get():
            countdown = CountdownWindow(self.root)
            if not countdown.show():
                self._update_status("Gravação cancelada")
                return

        self._do_start_recording(area)

    def _do_start_recording(self, area: RecordingArea):
        """Executa o início da gravação"""
        fps = self.fps_var.get()

        success, message = self.recorder.start_recording(area, fps)

        if success:
            self.is_recording = True
            self.recording_start_time = datetime.now()

            self.record_btn.config(state=tk.DISABLED)
            self.stop_btn.config(state=tk.NORMAL)
            self.recording_indicator.config(text="GRAVANDO", foreground="red")
            self._update_status("Gravando... Pressione F9 para parar")

            self._update_timer()
        else:
            messagebox.showerror("Erro", message)

    def _stop_recording(self):
        """Para a gravação"""
        if not self.is_recording:
            return

        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

        self._update_status("Finalizando gravação...")

        success, message, temp_path = self.recorder.stop_recording()

        self.is_recording = False
        self.record_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.recording_indicator.config(text="")

        if success and temp_path:
            duration = self.timer_label.cget("text")
            self._show_save_dialog(temp_path, duration)
        else:
            messagebox.showerror("Erro", message)

        self.timer_label.config(text="00:00:00")
        self._update_status("Pressione F9 para iniciar/parar gravação")

    def _show_save_dialog(self, temp_path: str, duration: str):
        """Mostra o diálogo de salvamento"""
        default_name = f"gravacao_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        default_dir = get_xdg_user_dir('DOWNLOAD') or Path.home()

        dialog = SaveDialog(self.root, default_name, default_dir, duration)
        result = dialog.show()

        if result:
            self._update_status("Salvando...")
            self.root.update()

            success, message = self.recorder.save_recording(
                temp_path,
                result['path'],
                result['format']
            )

            if success:
                self._update_status(f"Salvo: {result['path']}")

                if result.get('open_folder'):
                    folder = str(Path(result['path']).parent)
                    os.system(f'xdg-open "{folder}" &')

                messagebox.showinfo("Sucesso", f"Gravação salva em:\n{result['path']}")
            else:
                messagebox.showerror("Erro ao salvar", message)
        else:
            try:
                os.remove(temp_path)
            except Exception:
                pass
            self._update_status("Salvamento cancelado")

    def _update_timer(self):
        """Atualiza o timer de gravação"""
        if not self.is_recording or not self.recording_start_time:
            return

        elapsed = datetime.now() - self.recording_start_time
        hours, remainder = divmod(int(elapsed.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)

        self.timer_label.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")

        self.timer_id = self.root.after(1000, self._update_timer)

    def _update_status(self, message: str):
        """Atualiza a mensagem de status"""
        self.status_label.config(text=message)
