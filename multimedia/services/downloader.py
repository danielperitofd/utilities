"""
UtilitsX 2.0 - Miroute
Motor de download e conversao de midias autorizadas.
"""

import logging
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

    deno_path = os.environ.get("UTILITSX_DENO_PATH") or str(
        Path.home()
        / ".local/opt/utilitsx-runtime/node_modules/.bin/deno"
    )

    if not os.path.isfile(deno_path) or not os.access(deno_path, os.X_OK):
        raise MediaDownloadError(
            "Runtime Deno nao localizado ou sem permissao de execucao."
        )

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

        "--print", "after_move:filepath",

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

    source = Path(paths[0]).resolve()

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
        "filename": output.name,
        "media_type": media_type,
        "output_format": output_format,
        "source_info": source_info,
        "output_info": output_info,
        "size": output_info["size"],
        "size_formatted": output_info["size_formatted"],
    }

