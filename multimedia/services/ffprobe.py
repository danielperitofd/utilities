"""
UtilitsX 2.0 - Miroute
Analise de propriedades de arquivos multimidia.
"""

import json
import math
import shutil
import subprocess

from pathlib import Path

from .storage import validate_file_size, format_file_size


class MediaProbeError(RuntimeError):
    """Erro durante a analise de midia."""


def safe_float(value, default=0.0):
    try:
        number = float(value)
        return number if math.isfinite(number) else default
    except (TypeError, ValueError):
        return default


def safe_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def format_duration(seconds):
    """Converte segundos para HH:MM:SS."""

    total = max(0, int(safe_float(seconds)))
    hours, remainder = divmod(total, 3600)
    minutes, seconds = divmod(remainder, 60)

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


def get_media_info(file_path):
    """
    Analisa um arquivo local e retorna suas
    propriedades tecnicas.
    """

    executable = shutil.which("ffprobe")

    if not executable:
        raise MediaProbeError(
            "FFprobe nao localizado no servidor."
        )

    path = Path(file_path).resolve()
    file_size = validate_file_size(path)

    command = [
        executable,
        "-v", "error",
        "-protocol_whitelist", "file",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        "-i", str(path),
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=True,
            shell=False,
        )

        data = json.loads(result.stdout)

    except subprocess.TimeoutExpired as exc:
        raise MediaProbeError(
            "Tempo limite de analise excedido."
        ) from exc

    except subprocess.CalledProcessError as exc:
        raise MediaProbeError(
            "Arquivo invalido ou formato nao suportado."
        ) from exc

    except (json.JSONDecodeError, OSError) as exc:
        raise MediaProbeError(
            "Nao foi possivel analisar o arquivo."
        ) from exc

    file_format = data.get("format", {})
    streams = data.get("streams", [])

    video_stream = next(
        (
            stream for stream in streams
            if stream.get("codec_type") == "video"
            and not stream.get(
                "disposition", {}
            ).get("attached_pic")
        ),
        {},
    )

    audio_stream = next(
        (
            stream for stream in streams
            if stream.get("codec_type") == "audio"
        ),
        {},
    )

    subtitle_streams = [
        stream for stream in streams
        if stream.get("codec_type") == "subtitle"
    ]

    duration = safe_float(file_format.get("duration"))
    bitrate = safe_int(file_format.get("bit_rate"))

    width = safe_int(video_stream.get("width"))
    height = safe_int(video_stream.get("height"))

    return {
        "filename": path.name,
        "extension": path.suffix.lower(),
        "format": file_format.get("format_name", ""),
        "size": file_size,
        "size_formatted": format_file_size(file_size),

        "duration": duration,
        "duration_formatted": format_duration(duration),

        "bitrate": bitrate,
        "bitrate_kbps": round(bitrate / 1000),

        "has_video": bool(video_stream),
        "has_audio": bool(audio_stream),
        "has_subtitles": bool(subtitle_streams),

        "video_codec": video_stream.get("codec_name", ""),
        "width": width,
        "height": height,
        "resolution": (
            f"{width}x{height}"
            if width and height else ""
        ),
        "frame_rate": video_stream.get("avg_frame_rate", ""),

        "audio_codec": audio_stream.get("codec_name", ""),
        "sample_rate": safe_int(audio_stream.get("sample_rate")),
        "channels": safe_int(audio_stream.get("channels")),
        "audio_bitrate": safe_int(audio_stream.get("bit_rate")),

        "subtitle_count": len(subtitle_streams),

        "subtitles": [
            {
                "index": stream.get("index"),
                "codec": stream.get("codec_name", ""),
                "language": stream.get(
                    "tags", {}
                ).get("language", "und"),
            }
            for stream in subtitle_streams
        ],
    }

