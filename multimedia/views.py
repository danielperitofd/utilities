from django.shortcuts import render

# Create your views here.

# ==========================================
# UTILITSX 2.0 - MEDIA DOWNLOADER
# ==========================================

import logging

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import FileResponse, Http404
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from django.views.decorators.cache import never_cache

from .forms import MediaDownloaderForm
from .services.downloader import download_media
from .services.storage import temporary_workspace


logger = logging.getLogger(__name__)


@never_cache
@require_http_methods(["GET", "POST"])
def media_downloader(request):
    """
    Interface de download e conversao de midias autorizadas.
    Implementacao inicial exclusiva para desenvolvimento.
    """

    if settings.SETTINGS_MODULE != "config.settings_dev":
        raise Http404()

    form = MediaDownloaderForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():

        data = form.cleaned_data

        try:

            with temporary_workspace() as workspace:

                result = download_media(
                    url=data["url"],
                    workspace=workspace,
                    media_type=data["media_type"],
                    output_format=data["output_format"],
                    audio_bitrate=data["audio_bitrate"],
                    video_resolution=data["video_resolution"],
                    authorized=data["authorized"],
                )

                response = FileResponse(
                    result["file_path"].open("rb"),
                    as_attachment=True,
                    filename=(
                        f"utilitsx_media."
                        f"{result['output_format']}"
                    ),
                )

                response["X-Content-Type-Options"] = "nosniff"
                response["Cache-Control"] = "no-store, private"

                return response

        except (RuntimeError, ValidationError, OSError, ValueError):

            logger.exception(
                "Falha no processamento multimidia."
            )

            form.add_error(
                None,
                "Não foi possível processar a mídia. "
                "Verifique o endereço, a disponibilidade "
                "e o formato selecionado."
            )

    context = {
        "form": form,
        "tool_name": "Media Downloader",
        "tool_icon": "download",
        "tool_color": "#ef4444",
        "tool_description": (
            "Baixe e converta mídias autorizadas "
            "nos formatos de áudio e vídeo disponíveis."
        ),
    }

    return render(
        request,
        "multimedia/media_downloader.html",
        context,
    )

