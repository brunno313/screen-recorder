#!/usr/bin/env python3
"""
Screen Recorder - Módulo de gravação
Encapsula a lógica de gravação de tela usando FFmpeg
"""

import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from typing import Callable, Optional, Tuple


@dataclass
class RecordingArea:
    """Representa a área de gravação"""

    x: int
    y: int
    width: int
    height: int

    def __str__(self):
        return f"{self.width}x{self.height}+{self.x},{self.y}"


class ScreenRecorder:
    """Classe principal para gravação de tela usando FFmpeg"""

    def __init__(self):
        self.process: Optional[subprocess.Popen] = None
        self.is_recording = False
        self.temp_file: Optional[str] = None
        self.display = os.environ.get("DISPLAY", ":0")

        self.ffmpeg_available = self._check_ffmpeg()

    def _check_ffmpeg(self) -> bool:
        """Verifica se o FFmpeg está instalado"""
        try:
            result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
            return result.returncode == 0
        except FileNotFoundError:
            return False

    def get_screen_size(self) -> Tuple[int, int]:
        """Obtém o tamanho da tela"""
        try:
            result = subprocess.run(["xdpyinfo"], capture_output=True, text=True)
            for line in result.stdout.split("\n"):
                if "dimensions:" in line:
                    dims = line.split()[1]
                    width, height = dims.split("x")
                    return int(width), int(height)
        except Exception:
            pass
        return 1920, 1080

    def start_recording(
        self, area: RecordingArea, fps: int = 30, output_format: str = "mp4"
    ) -> Tuple[bool, str]:
        """
        Inicia a gravação da tela

        Args:
            area: Área de gravação
            fps: Frames por segundo
            output_format: Formato temporário (sempre mp4 para melhor qualidade)

        Returns:
            Tupla (sucesso, mensagem)
        """
        if self.is_recording:
            return False, "Já existe uma gravação em andamento"

        if not self.ffmpeg_available:
            return False, "FFmpeg não está instalado"

        width = area.width if area.width % 2 == 0 else area.width - 1
        height = area.height if area.height % 2 == 0 else area.height - 1

        self.temp_file = tempfile.mktemp(suffix=".mp4")

        cmd = [
            "ffmpeg",
            "-y",
            "-f",
            "x11grab",
            "-framerate",
            str(fps),
            "-video_size",
            f"{width}x{height}",
            "-i",
            f"{self.display}+{area.x},{area.y}",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "23",
            "-pix_fmt",
            "yuv420p",
            self.temp_file,
        ]

        try:
            self.process = subprocess.Popen(
                cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            self.is_recording = True
            return True, "Gravação iniciada"
        except Exception as e:
            return False, f"Erro ao iniciar gravação: {str(e)}"

    def stop_recording(self) -> Tuple[bool, str, Optional[str]]:
        """
        Para a gravação

        Returns:
            Tupla (sucesso, mensagem, caminho_arquivo_temp)
        """
        if not self.is_recording or self.process is None:
            return False, "Nenhuma gravação em andamento", None

        try:
            if self.process.stdin is not None:
                self.process.stdin.write(b"q")
                self.process.stdin.flush()

            self.process.wait(timeout=10)

            self.is_recording = False
            temp_path = self.temp_file

            if temp_path and os.path.exists(temp_path):
                return True, "Gravação finalizada", temp_path
            else:
                return False, "Arquivo de gravação não encontrado", None

        except subprocess.TimeoutExpired:
            self.process.kill()
            self.is_recording = False
            return False, "Timeout ao parar gravação", None
        except Exception as e:
            self.is_recording = False
            return False, f"Erro ao parar gravação: {str(e)}", None

    def save_recording(
        self,
        temp_path: str,
        output_path: str,
        output_format: str = "gif",
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> Tuple[bool, str]:
        """
        Salva a gravação no formato e local desejado

        Args:
            temp_path: Caminho do arquivo temporário
            output_path: Caminho de destino
            output_format: Formato de saída (mp4, gif)
            progress_callback: Callback para progresso

        Returns:
            Tupla (sucesso, mensagem)
        """
        if not os.path.exists(temp_path):
            return False, "Arquivo temporário não encontrado"

        try:
            if output_format == "gif":
                return self._convert_to_gif(temp_path, output_path, progress_callback)
            else:
                shutil.copy2(temp_path, output_path)
                if progress_callback:
                    progress_callback(100)
                return True, f"Arquivo salvo em: {output_path}"
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def _convert_to_gif(
        self,
        input_path: str,
        output_path: str,
        progress_callback: Optional[Callable[[int], None]] = None,
    ) -> Tuple[bool, str]:
        """
        Converte vídeo para GIF com alta qualidade usando duas passagens.

        Baseado nas recomendações do criador dos filtros palettegen/paletteuse:
        https://blog.pkh.me/p/21-high-quality-gif-with-ffmpeg.html
        """

        palette_path = tempfile.mktemp(suffix=".png")

        try:
            if progress_callback:
                progress_callback(10)

            filters = "fps=15"

            cmd_palette = [
                "ffmpeg",
                "-y",
                "-i",
                input_path,
                "-vf",
                f"{filters},palettegen=stats_mode=diff",
                palette_path,
            ]

            result = subprocess.run(cmd_palette, capture_output=True, text=True)
            if result.returncode != 0:
                return False, f"Erro ao gerar paleta: {result.stderr}"

            if progress_callback:
                progress_callback(50)

            cmd_gif = [
                "ffmpeg",
                "-y",
                "-i",
                input_path,
                "-i",
                palette_path,
                "-lavfi",
                f"{filters} [x]; [x][1:v] paletteuse=dither=sierra2_4a:diff_mode=rectangle",
                output_path,
            ]

            result = subprocess.run(cmd_gif, capture_output=True, text=True)
            if result.returncode != 0:
                return False, f"Erro ao converter para GIF: {result.stderr}"

            if progress_callback:
                progress_callback(100)

            return True, f"GIF salvo em: {output_path}"

        finally:
            if os.path.exists(palette_path):
                os.remove(palette_path)
