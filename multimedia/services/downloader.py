"""
UtilitsX 2.0 - Miroute
Motor de download e conversao de midias autorizadas.
"""

import logging
import json
import unicodedata
import os
import signal
import subprocess
import sys

from pathlib import Path

from .validators import (
    validate_media_url,
    validate_output_format,
)

from .storage import (
    MAX_FILE_SIZE,
    get_processing_root,
    ensure_available_space,
    validate_file_size,
)

from .ffprobe import get_media_info

from .ffmpeg import (
    convert_media,
    AUDIO_BITRATES,
    VIDEO_RESOLUTIONS,
)


logger = logging.getLogger(__name__)

DOWNLOAD_TIMEOUT = 300
MAX_DURATION = 1800


class MediaDownloadError(RuntimeError):
    """Erro durante a obtencao de midia."""


def sanitize_media_filename(title, extension):
    """
    Gera um nome de arquivo seguro e compativel
    com Windows, Linux e macOS.
    """

    if not isinstance(title, str):
        title = ""

    title = unicodedata.normalize("NFC", title)

    forbidden = '<>:"/\\|?*'

    title = "".join(
        "_" if char in forbidden
        or unicodedata.category(char).startswith("C")
        else char
        for char in title
    )

    title = " ".join(title.split())
    title = title.strip(" .")

    # Limita o tamanho sem quebrar caracteres Unicode.
    title = title.encode("utf-8")[:180].decode(
        "utf-8", errors="ignore"
    ).rstrip(" .")

    if not title:
        title = "utilitsx_media"

    reserved_names = {
        "CON", "PRN", "AUX", "NUL",
        "CONIN$", "CONOUT$",
        *{f"COM{i}" for i in range(1, 10)},
        *{f"LPT{i}" for i in range(1, 10)},
        "COM¹", "COM²", "COM³",
        "LPT¹", "LPT²", "LPT³",
    }

    if title.split(".", 1)[0].rstrip().upper() in reserved_names:
        title = f"_{title}"

    return f"{title}.{extension}"


def get_deno_path():
    """Localiza o runtime compartilhado do yt-dlp."""

    deno_path = os.environ.get("UTILITSX_DENO_PATH") or str(
        Path.home()
        / ".local/opt/utilitsx-runtime/node_modules/.bin/deno"
    )

    if not os.path.isfile(deno_path) or not os.access(deno_path, os.X_OK):
        raise MediaDownloadError(
            "Runtime Deno nao localizado ou sem permissao de execucao."
        )

    return deno_path


def inspect_media(url):
    """
    Consulta os metadados sem baixar o arquivo de midia.
    """

    url = validate_media_url(url)

    video_id = url.rsplit("=", 1)[-1]

    command = [
        sys.executable,
        "-m", "yt_dlp",

        "--ignore-config",
        "--js-runtimes",
        f"deno:{get_deno_path()}",

        "--no-playlist",
        "--no-cache-dir",
        "--simulate",
        "--no-progress",

        "--socket-timeout", "10",
        "--retries", "1",
        "--extractor-retries", "1",

        "--format", "bestvideo*+bestaudio/best",

        "--print",
        "%(.{id,title,channel,uploader,duration,width,height,is_live,live_status})j",

        "--",
        url,
    ]

    try:
        with subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            start_new_session=True,
            shell=False,
        ) as process:

            try:
                stdout, stderr = process.communicate(timeout=45)

            except subprocess.TimeoutExpired:

                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

                process.communicate()

                raise MediaDownloadError(
                    "Tempo limite de consulta excedido."
                )

            if process.returncode != 0:
                raise MediaDownloadError(
                    "Nao foi possivel consultar a midia."
                )

    except OSError as exc:

        raise MediaDownloadError(
            "Motor de consulta indisponivel."
        ) from exc

    try:
        metadata = json.loads(stdout.strip())

        if not isinstance(metadata, dict):
            raise ValueError("Metadados invalidos.")

        if metadata.get("id") != video_id:
            raise ValueError("Identificador invalido.")

    except (ValueError, TypeError) as exc:

        raise MediaDownloadError(
            "Metadados da midia indisponiveis."
        ) from exc

    if metadata.get("is_live") or metadata.get("live_status") in {
        "is_live", "is_upcoming", "post_live"
    }:
        raise MediaDownloadError(
            "Transmissoes ao vivo nao sao suportadas."
        )

    duration = metadata.get("duration")

    if (
        not isinstance(duration, (int, float))
        or not 0 < duration <= MAX_DURATION
    ):
        raise MediaDownloadError(
            "Duracao invalida ou superior ao limite permitido."
        )

    duration_seconds = int(duration)

    minutes, seconds = divmod(duration_seconds, 60)

    width = metadata.get("width")
    height = metadata.get("height")

    orientation = "Indisponivel"
    resolution = None

    if (
        isinstance(width, int)
        and isinstance(height, int)
        and width > 0
        and height > 0
    ):

        resolution = f"{width} x {height}"

        if height > width:
            orientation = "Vertical"
        elif width > height:
            orientation = "Horizontal"
        else:
            orientation = "Quadrado"

    return {
        "id": video_id,
        "title": metadata.get("title") or "Midia sem titulo",
        "channel": (
            metadata.get("channel")
            or metadata.get("uploader")
            or "Canal indisponivel"
        ),
        "duration": duration_seconds,
        "duration_formatted": f"{minutes:02d}:{seconds:02d}",
        "thumbnail": (
            f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
        ),
        "width": width,
        "height": height,
        "resolution": resolution,
        "orientation": orientation,
        "source": "YouTube",
    }


def download_media(
    url,
    workspace,
    media_type="audio",
    output_format="mp3",
    audio_bitrate=192,
    video_resolution=720,
    authorized=False,
):
    """
    Obtem uma midia autorizada, analisa suas
    propriedades e realiza a conversao.
    """

    if authorized is not True:
        raise MediaDownloadError(
            "Confirme que possui autorizacao para baixar a midia."
        )

    url = validate_media_url(url)

    validate_output_format(
        media_type,
        output_format,
    )

    ensure_available_space()

    directory = Path(workspace).resolve()

    if (
        not directory.is_dir()
        or directory.parent != get_processing_root()
        or not directory.name.startswith("job_")
        or any(directory.iterdir())
    ):
        raise MediaDownloadError(
            "Diretorio de processamento invalido."
        )

    if media_type == "audio":

        if audio_bitrate not in AUDIO_BITRATES:
            raise MediaDownloadError(
                "Bitrate de audio invalido."
            )

        format_selector = "bestaudio/best"

    else:

        if video_resolution not in VIDEO_RESOLUTIONS:
            raise MediaDownloadError(
                "Resolucao invalida."
            )

        format_selector = (
            f"bestvideo[height<={video_resolution}]"
            f"+bestaudio/"
            f"best[height<={video_resolution}]"
        )

    deno_path = get_deno_path()

    command = [
        sys.executable,
        "-m", "yt_dlp",

        "--ignore-config",
        "--js-runtimes",
        f"deno:{deno_path}",
        "--no-playlist",
        "--no-cache-dir",
        "--no-overwrites",
        "--no-progress",
        "--no-simulate",

        "--socket-timeout", "20",
        "--retries", "2",
        "--fragment-retries", "2",
        "--concurrent-fragments", "1",

        "--max-filesize", str(MAX_FILE_SIZE),

        "--match-filter",
        f"duration <= {MAX_DURATION} & !is_live",

        "--ffmpeg-location", "/usr/bin/ffmpeg",

        "--format", format_selector,
        "--merge-output-format", "mkv",

        "--output",
        str(directory / "source.%(ext)s"),

        "--print", "after_move:%(.{filepath,title})j",

        "--",
        url,
    ]

    try:

        with subprocess.Popen(
            command,
            cwd=directory,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            start_new_session=True,
            shell=False,
        ) as process:

            try:

                stdout, stderr = process.communicate(
                    timeout=DOWNLOAD_TIMEOUT
                )

            except subprocess.TimeoutExpired:

                try:
                    os.killpg(
                        process.pid,
                        signal.SIGKILL,
                    )
                except ProcessLookupError:
                    pass

                process.communicate()

                raise MediaDownloadError(
                    "Tempo limite de download excedido."
                )

            if process.returncode != 0:

                logger.warning(
                    "Media download failed: %s",
                    stderr[-2000:],
                )

                raise MediaDownloadError(
                    "Nao foi possivel obter a midia."
                )

    except OSError as exc:

        raise MediaDownloadError(
            "Motor de download indisponivel."
        ) from exc

    paths = [
        line.strip()
        for line in stdout.splitlines()
        if line.strip()
    ]

    if len(paths) != 1:
        logger.warning(
            "yt-dlp sem arquivo: stdout=%r stderr=%r",
            stdout[-2000:],
            stderr[-4000:],
        )
        raise MediaDownloadError(
            "Nenhum arquivo valido foi disponibilizado."
        )

    try:
        metadata = json.loads(paths[0])

        if not isinstance(metadata, dict):
            raise ValueError("Metadados invalidos.")

        downloaded_path = metadata.get("filepath")

        if not isinstance(downloaded_path, str) or not downloaded_path:
            raise ValueError("Caminho de arquivo invalido.")

    except (ValueError, TypeError) as exc:

        raise MediaDownloadError(
            "Nao foi possivel interpretar os metadados da midia."
        ) from exc

    media_title = metadata.get("title")

    source = Path(downloaded_path).resolve()

    if (
        source.parent != directory
        or not source.name.startswith("source.")
    ):
        raise MediaDownloadError(
            "Arquivo de origem invalido."
        )

    validate_file_size(source)

    source_info = get_media_info(source)

    if not 0 < source_info["duration"] <= MAX_DURATION:
        raise MediaDownloadError(
            "Duracao da midia invalida ou superior ao limite."
        )

    if media_type == "audio" and not source_info["has_audio"]:
        raise MediaDownloadError(
            "A midia nao possui uma faixa de audio."
        )

    if media_type == "video" and not source_info["has_video"]:
        raise MediaDownloadError(
            "A midia nao possui uma faixa de video."
        )

    output = convert_media(
        input_path=source,
        media_type=media_type,
        output_format=output_format,
        audio_bitrate=audio_bitrate,
        video_resolution=video_resolution,
    )

    output_info = get_media_info(output)

    return {
        "file_path": output,
        "filename": sanitize_media_filename(
            media_title, output_format
        ),
        "title": media_title,
        "media_type": media_type,
        "output_format": output_format,
        "source_info": source_info,
        "output_info": output_info,
        "size": output_info["size"],
        "size_formatted": output_info["size_formatted"],
    }

