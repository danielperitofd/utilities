"""
UtilitsX 2.0 - Miroute
Validacao e normalizacao de URLs de midia.
"""

import re
from urllib.parse import urlsplit, parse_qs

from django.core.exceptions import ValidationError


ALLOWED_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "youtu.be",
}

VIDEO_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{11}$")


def validate_media_url(url):
    """
    Valida uma URL individual do YouTube e retorna
    seu endereco canonico.
    """

    if not isinstance(url, str):
        raise ValidationError("URL invalida.")

    url = url.strip()

    if not url or len(url) > 2048:
        raise ValidationError("Informe uma URL valida.")

    if any(ord(char) < 32 for char in url):
        raise ValidationError("URL invalida.")

    try:
        parsed = urlsplit(url)
    except ValueError:
        raise ValidationError("URL invalida.")

    if parsed.scheme not in {"http", "https"}:
        raise ValidationError(
            "Utilize um endereco HTTP ou HTTPS."
        )

    host = parsed.netloc.lower()

    if host not in ALLOWED_HOSTS:
        raise ValidationError(
            "Plataforma nao suportada."
        )

    video_id = None

    if host == "youtu.be":
        video_id = parsed.path.strip("/")

    elif parsed.path == "/watch":
        query = parse_qs(parsed.query)
        values = query.get("v", [])

        if len(values) == 1:
            video_id = values[0]

    elif parsed.path.startswith("/shorts/"):
        video_id = parsed.path.removeprefix(
            "/shorts/"
        ).rstrip("/")

    if not video_id or not VIDEO_ID_PATTERN.fullmatch(video_id):
        raise ValidationError(
            "Informe o endereco de um video individual."
        )

    return f"https://www.youtube.com/watch?v={video_id}"


def validate_output_format(media_type, output_format):
    """
    Valida os formatos permitidos para conversao.
    """

    allowed_formats = {
        "audio": {"mp3", "wav", "m4a", "flac", "aac", "ogg"},
        "video": {"mp4", "webm"},
    }

    if media_type not in allowed_formats:
        raise ValidationError("Tipo de midia invalido.")

    if output_format not in allowed_formats[media_type]:
        raise ValidationError("Formato nao suportado.")

    return output_format
