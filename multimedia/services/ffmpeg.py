"""
UtilitsX 2.0 - Miroute
Motor compartilhado de processamento multimidia.
"""

import shutil
import subprocess

from pathlib import Path

from .validators import validate_output_format
from .storage import (
    MAX_FILE_SIZE,
    get_processing_root,
    ensure_available_space,
    validate_file_size,
)


PROCESS_TIMEOUT = 600

AUDIO_BITRATES = {128, 192, 256, 320}
VIDEO_RESOLUTIONS = {360, 480, 720, 1080}


AUDIO_PROFILES = {
    "mp3": ["-c:a", "libmp3lame"],
    "wav": ["-c:a", "pcm_s16le"],
    "m4a": ["-c:a", "aac"],
    "flac": ["-c:a", "flac"],
    "aac": ["-c:a", "aac"],
    "ogg": ["-c:a", "libvorbis"],
}


VIDEO_PROFILES = {
    "mp4": [
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
    ],
    "webm": [
        "-c:v", "libvpx-vp9",
        "-crf", "32",
        "-b:v", "0",
        "-deadline", "good",
        "-cpu-used", "4",
        "-c:a", "libopus",
        "-b:a", "128k",
    ],
}


class MediaProcessingError(RuntimeError):
    """Erro durante o processamento multimidia."""


def get_ffmpeg_path():
    """Localiza o executavel FFmpeg."""

    executable = shutil.which("ffmpeg")

    if not executable:
        raise MediaProcessingError(
            "FFmpeg nao localizado no servidor."
        )

    return executable


def convert_media(
    input_path,
    media_type,
    output_format,
    audio_bitrate=192,
    video_resolution=720,
):
    """
    Converte um arquivo dentro de um workspace privado.
    Retorna o caminho do arquivo processado.
    """

    validate_output_format(media_type, output_format)
    ensure_available_space()

    source = Path(input_path).resolve()
    root = get_processing_root()

    if (
        source.parent.parent != root
        or not source.parent.name.startswith("job_")
    ):
        raise MediaProcessingError(
            "Diretorio de processamento invalido."
        )

    validate_file_size(source)

    output = source.parent / f"converted.{output_format}"

    if output.exists() or output.is_symlink():
        raise MediaProcessingError(
            "Arquivo de destino ja existe."
        )

    command = [
        get_ffmpeg_path(),
        "-hide_banner",
        "-loglevel", "error",
        "-nostdin",
        "-n",
        "-protocol_whitelist", "file",
        "-threads", "2",
        "-i", str(source),
        "-map_metadata", "-1",
        "-map_chapters", "-1",
        "-filter_threads", "2",
    ]

    if media_type == "audio":

        if audio_bitrate not in AUDIO_BITRATES:
            raise MediaProcessingError(
                "Bitrate de audio invalido."
            )

        command += [
            "-map", "0:a:0",
            "-vn",
        ]

        command += AUDIO_PROFILES[output_format]

        if output_format not in {"wav", "flac"}:
            command += [
                "-b:a", f"{audio_bitrate}k"
            ]

    elif media_type == "video":

        if video_resolution not in VIDEO_RESOLUTIONS:
            raise MediaProcessingError(
                "Resolucao de video invalida."
            )

        scale = (
            f"scale=-2:"
            f"trunc(min(ih\\,{video_resolution})/2)*2"
        )

        command += [
            "-map", "0:V:0",
            "-map", "0:a:0?",
            "-vf", scale,
        ]

        command += VIDEO_PROFILES[output_format]

    command += [
        "-threads", "2",
        "-fs", str(MAX_FILE_SIZE),
        str(output),
    ]

    try:
        subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=PROCESS_TIMEOUT,
            check=True,
            shell=False,
        )

        size = validate_file_size(output)

        if size >= MAX_FILE_SIZE - (2 * 1024 * 1024):
            raise MediaProcessingError(
                "O arquivo atingiu o limite de processamento."
            )

        return output

    except subprocess.TimeoutExpired as exc:

        output.unlink(missing_ok=True)

        raise MediaProcessingError(
            "Tempo limite de processamento excedido."
        ) from exc

    except subprocess.CalledProcessError as exc:

        output.unlink(missing_ok=True)

        raise MediaProcessingError(
            "Nao foi possivel converter a midia."
        ) from exc

    except Exception:

        output.unlink(missing_ok=True)
        raise

