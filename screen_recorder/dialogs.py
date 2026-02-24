#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Diálogos do Screen Recorder
SaveDialog e CountdownWindow
"""

import os
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Optional

from .utils import get_xdg_user_dir


class SaveDialog:
    """Diálogo aprimorado para salvar gravação"""

    FORMATS = [
        ("gif", "GIF - Animação", "Animação sem áudio, compatível com qualquer lugar"),
        ("mp4", "MP4 - Vídeo (melhor qualidade)", "Formato de vídeo universal, melhor qualidade"),
    ]

    MEDIA_EXTENSIONS = {'.mp4', '.webm', '.gif', '.mkv', '.avi', '.mov'}

    def __init__(self, parent, default_name: str, default_dir: Path, recording_duration: str = ""):
        self.parent = parent
        self.result: Optional[dict] = None
        self.recording_duration = recording_duration

        self.videos_dir = get_xdg_user_dir('VIDEOS')
        self.downloads_dir = get_xdg_user_dir('DOWNLOAD')
        self.documents_dir = get_xdg_user_dir('DOCUMENTS')

        self.default_dir = self.downloads_dir if self.downloads_dir else default_dir

        self._create_dialog(default_name)

    def _create_dialog(self, default_name: str):
        """Cria o diálogo de salvamento"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Salvar Gravação")
        self.dialog.geometry("600x750")
        self.dialog.resizable(True, True)
        self.dialog.minsize(500, 600)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - 600) // 2
        y = (self.dialog.winfo_screenheight() - 750) // 2
        self.dialog.geometry(f"+{x}+{y}")

        main_frame = ttk.Frame(self.dialog, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            title_frame,
            text="Salvar Gravação",
            font=("Helvetica", 14, "bold")
        ).pack(side=tk.LEFT)

        if self.recording_duration:
            ttk.Label(
                title_frame,
                text=f"Duração: {self.recording_duration}",
                foreground="gray"
            ).pack(side=tk.RIGHT)

        location_frame = ttk.LabelFrame(main_frame, text="Salvar em", padding="10")
        location_frame.pack(fill=tk.X, pady=(0, 10))

        shortcuts_frame = ttk.Frame(location_frame)
        shortcuts_frame.pack(fill=tk.X, pady=(0, 8))

        folder_shortcuts = [
            ("Downloads", self.downloads_dir),
            ("Vídeos", self.videos_dir),
            ("Home", Path.home()),
            ("Documentos", self.documents_dir),
        ]

        for label, path in folder_shortcuts:
            if path and path.exists():
                btn = ttk.Button(
                    shortcuts_frame,
                    text=label,
                    command=lambda p=path: self._set_directory(p),
                    width=12
                )
                btn.pack(side=tk.LEFT, padx=(0, 5))

        dir_frame = ttk.Frame(location_frame)
        dir_frame.pack(fill=tk.X)

        self.dir_var = tk.StringVar(value=str(self.default_dir))
        self.dir_entry = ttk.Entry(dir_frame, textvariable=self.dir_var)
        self.dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Button(
            dir_frame,
            text="Procurar...",
            command=self._browse_directory
        ).pack(side=tk.LEFT, padx=(5, 0))

        files_frame = ttk.LabelFrame(
            main_frame,
            text="Arquivos existentes (clique para usar o nome)",
            padding="10"
        )
        files_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        list_container = ttk.Frame(files_frame)
        list_container.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.files_listbox = tk.Listbox(
            list_container,
            yscrollcommand=scrollbar.set,
            font=("Helvetica", 10),
            selectmode=tk.SINGLE,
            height=8
        )
        self.files_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.files_listbox.yview)

        self.files_listbox.bind('<<ListboxSelect>>', self._on_file_selected)
        self.files_listbox.bind('<Double-Button-1>', self._on_file_double_click)

        self.dir_var.trace_add('write', lambda *args: self._update_files_list())
        self._update_files_list()

        name_frame = ttk.LabelFrame(main_frame, text="Nome do arquivo", padding="10")
        name_frame.pack(fill=tk.X, pady=(0, 10))

        self.name_var = tk.StringVar(value=default_name)
        self.name_entry = ttk.Entry(name_frame, textvariable=self.name_var, font=("Helvetica", 11))
        self.name_entry.pack(fill=tk.X)
        self.name_entry.select_range(0, tk.END)
        self.name_entry.focus()

        format_frame = ttk.LabelFrame(main_frame, text="Formato", padding="10")
        format_frame.pack(fill=tk.X, pady=(0, 10))

        self.format_var = tk.StringVar(value="gif")
        formats_container = ttk.Frame(format_frame)
        formats_container.pack(fill=tk.X)

        for fmt, label, desc in self.FORMATS:
            rb = ttk.Radiobutton(
                formats_container,
                text=label,
                variable=self.format_var,
                value=fmt,
                command=self._update_preview
            )
            rb.pack(side=tk.LEFT, padx=(0, 15))

        preview_frame = ttk.LabelFrame(main_frame, text="Caminho final", padding="10")
        preview_frame.pack(fill=tk.X, pady=(0, 10))

        self.preview_label = ttk.Label(preview_frame, text="", foreground="gray")
        self.preview_label.pack(fill=tk.X)

        self.name_var.trace_add('write', lambda *args: self._update_preview())
        self._update_preview()

        options_frame = ttk.Frame(main_frame)
        options_frame.pack(fill=tk.X, pady=(0, 10))

        self.open_folder_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            options_frame,
            text="Abrir pasta após salvar",
            variable=self.open_folder_var
        ).pack(anchor=tk.W)

        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X)

        ttk.Button(
            btn_frame,
            text="Cancelar",
            command=self._on_cancel
        ).pack(side=tk.RIGHT, padx=(5, 0))

        ttk.Button(
            btn_frame,
            text="Salvar",
            command=self._on_save
        ).pack(side=tk.RIGHT)

        self.dialog.bind('<Escape>', lambda e: self._on_cancel())
        self.dialog.bind('<Return>', lambda e: self._on_save())

    def _set_directory(self, path: Path):
        """Define o diretório de destino"""
        self.dir_var.set(str(path))

    def _browse_directory(self):
        """Abre diálogo para selecionar pasta"""
        directory = filedialog.askdirectory(
            parent=self.dialog,
            initialdir=self.dir_var.get(),
            title="Selecionar pasta de destino"
        )
        if directory:
            self.dir_var.set(directory)

    def _update_files_list(self):
        """Atualiza a lista de arquivos existentes no diretório"""
        self.files_listbox.delete(0, tk.END)

        directory = self.dir_var.get().strip()
        if not directory:
            return

        dir_path = Path(directory)
        if not dir_path.exists():
            return

        try:
            files = []
            for f in dir_path.iterdir():
                if f.is_file() and f.suffix.lower() in self.MEDIA_EXTENSIONS:
                    files.append(f)

            files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

            for f in files:
                size = f.stat().st_size
                if size >= 1024 * 1024:
                    size_str = f"{size / (1024 * 1024):.1f} MB"
                elif size >= 1024:
                    size_str = f"{size / 1024:.1f} KB"
                else:
                    size_str = f"{size} B"

                self.files_listbox.insert(tk.END, f"{f.name}  ({size_str})")
        except Exception:
            pass

    def _on_file_selected(self, event):
        """Callback quando um arquivo é selecionado na lista"""
        selection = self.files_listbox.curselection()
        if not selection:
            return

        item = self.files_listbox.get(selection[0])
        filename = item.split("  (")[0]

        name_without_ext = Path(filename).stem
        self.name_var.set(name_without_ext)

    def _on_file_double_click(self, event):
        """Callback para duplo clique - usa nome e formato do arquivo"""
        selection = self.files_listbox.curselection()
        if not selection:
            return

        item = self.files_listbox.get(selection[0])
        filename = item.split("  (")[0]

        file_path = Path(filename)
        name_without_ext = file_path.stem
        ext = file_path.suffix.lower().lstrip('.')

        self.name_var.set(name_without_ext)

        if ext in ['mp4', 'gif']:
            self.format_var.set(ext)
            self._update_preview()

    def _update_preview(self):
        """Atualiza o preview do caminho final"""
        name = self.name_var.get().strip()
        directory = self.dir_var.get().strip()
        fmt = self.format_var.get()

        if name and directory:
            if not name.endswith(f'.{fmt}'):
                name = f"{name}.{fmt}"
            full_path = Path(directory) / name
            self.preview_label.config(text=str(full_path))
        else:
            self.preview_label.config(text="")

    def _on_save(self):
        """Callback do botão salvar"""
        name = self.name_var.get().strip()
        directory = self.dir_var.get().strip()
        fmt = self.format_var.get()

        if not name:
            messagebox.showwarning("Aviso", "Digite um nome para o arquivo", parent=self.dialog)
            return

        if not directory:
            messagebox.showwarning("Aviso", "Selecione uma pasta de destino", parent=self.dialog)
            return

        dir_path = Path(directory)
        if not dir_path.exists():
            messagebox.showwarning("Aviso", "A pasta selecionada não existe", parent=self.dialog)
            return

        if not name.endswith(f'.{fmt}'):
            name = f"{name}.{fmt}"

        full_path = dir_path / name

        if full_path.exists():
            if not messagebox.askyesno(
                "Arquivo existe",
                f"O arquivo '{name}' já existe.\nDeseja substituí-lo?",
                parent=self.dialog
            ):
                return

        self.result = {
            'path': str(full_path),
            'format': fmt,
            'open_folder': self.open_folder_var.get()
        }
        self.dialog.destroy()

    def _on_cancel(self):
        """Callback do botão cancelar"""
        self.result = None
        self.dialog.destroy()

    def show(self) -> Optional[dict]:
        """Mostra o diálogo e retorna o resultado"""
        self.dialog.wait_window()
        return self.result


class CountdownWindow:
    """Janela de countdown antes de iniciar a gravação"""

    def __init__(self, parent, seconds: int = 3):
        self.parent = parent
        self.seconds = seconds
        self.cancelled = False
        self.window = None

    def show(self) -> bool:
        """
        Mostra countdown e retorna True se completou
        """
        self.window = tk.Toplevel(self.parent)
        self.window.title("Iniciando...")
        self.window.geometry("200x150")
        self.window.resizable(False, False)
        self.window.attributes('-topmost', True)
        self.window.overrideredirect(True)

        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() - 200) // 2
        y = (self.window.winfo_screenheight() - 150) // 2
        self.window.geometry(f"+{x}+{y}")

        self.window.configure(bg='#2d2d2d')

        self.label = tk.Label(
            self.window,
            text=str(self.seconds),
            font=('Helvetica', 60, 'bold'),
            fg='#00ff00',
            bg='#2d2d2d'
        )
        self.label.pack(expand=True)

        tk.Label(
            self.window,
            text="Pressione ESC para cancelar",
            font=('Helvetica', 10),
            fg='gray',
            bg='#2d2d2d'
        ).pack(pady=(0, 10))

        self.window.bind('<Escape>', self._cancel)
        self.window.focus_force()

        self._countdown()

        self.window.wait_window()
        return not self.cancelled

    def _countdown(self):
        """Executa o countdown"""
        if self.cancelled:
            return

        if self.seconds > 0:
            self.label.config(text=str(self.seconds))
            self.seconds -= 1
            self.window.after(1000, self._countdown)
        else:
            self.window.destroy()

    def _cancel(self, event=None):
        """Cancela o countdown"""
        self.cancelled = True
        self.window.destroy()
