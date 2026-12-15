"""
Protecao temporaria das ferramentas multimidia.
"""

import base64
import binascii
import fcntl
import secrets

from django.conf import settings
from django.http import HttpResponse


class MediaDownloaderAccessMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def unauthorized(self):
        response = HttpResponse(
            "Autenticacao necessaria.",
            status=401,
        )

        response["WWW-Authenticate"] = (
            'Basic realm="UtilitsX Media", charset="UTF-8"'
        )

        response["Cache-Control"] = "no-store"

        return response

    def __call__(self, request):

        path = request.path_info.rstrip("/")

        prefix = "/tools/media-downloader"

        if path != prefix and not path.startswith(prefix + "/"):
            return self.get_response(request)

        if not request.is_secure():
            return HttpResponse(
                "Utilize uma conexao HTTPS.",
                status=403,
            )

        authorization = request.META.get(
            "HTTP_AUTHORIZATION", ""
        )

        scheme, _, encoded = authorization.partition(" ")

        if scheme.lower() != "basic" or len(encoded) > 4096:
            return self.unauthorized()

        try:
            decoded = base64.b64decode(
                encoded, validate=True
            ).decode("utf-8")

            username, password = decoded.split(":", 1)

        except (ValueError, UnicodeError, binascii.Error):
            return self.unauthorized()

        valid_user = secrets.compare_digest(
            username.encode("utf-8"),
            settings.UTILITSX_MEDIA_USER.encode("utf-8"),
        )

        valid_password = secrets.compare_digest(
            password.encode("utf-8"),
            settings.UTILITSX_MEDIA_PASSWORD.encode("utf-8"),
        )

        if not (valid_user and valid_password):
            return self.unauthorized()

        if request.method != "POST":
            return self.get_response(request)

        lock_path = (
            settings.MULTIMEDIA_TEMP_ROOT
            / ".download.lock"
        )

        with lock_path.open("a+b") as lock:

            try:
                fcntl.flock(
                    lock.fileno(),
                    fcntl.LOCK_EX | fcntl.LOCK_NB,
                )

            except BlockingIOError:

                response = HttpResponse(
                    "Existe outra midia em processamento. "
                    "Tente novamente apos sua conclusao.",
                    status=429,
                )

                response["Retry-After"] = "30"

                return response

            return self.get_response(request)
