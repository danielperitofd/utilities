"""
UtilitsX 2.0 - Miroute
Catalogo centralizado de ferramentas.
"""

from django.conf import settings
from django.shortcuts import render
from converter import views as converter_views


TOOL_GROUPS = [
    {
        "title": "Multimedia Tools",
        "icon": "clapperboard",
        "tools": [
            {
                "name": "Media Downloader",
                "slug": "media-downloader",
                "icon": "download",
                "color": "#ef4444",
                "description": "Baixe audio e video de fontes autorizadas.",
                "route": ("multimedia:media_downloader" if getattr(settings, "UTILITSX_MEDIA_ENABLED", False) else None),
            },
            {
                "name": "Audio Converter",
                "slug": "audio-converter",
                "icon": "music",
                "color": "#a855f7",
                "description": "Converta MP3, WAV, FLAC, AAC e M4A.",
                "route": None,
            },
            {
                "name": "Video Converter",
                "slug": "video-converter",
                "icon": "film",
                "color": "#3b82f6",
                "description": "Converta videos em diferentes formatos.",
                "route": None,
            },
            {
                "name": "Media Cutter",
                "slug": "media-cutter",
                "icon": "scissors",
                "color": "#06b6d4",
                "description": "Recorte trechos de audio e video.",
                "route": None,
            },
            {
                "name": "Video Compressor",
                "slug": "video-compressor",
                "icon": "file-archive",
                "color": "#f97316",
                "description": "Reduza o tamanho dos seus videos.",
                "route": None,
            },
            {
                "name": "Subtitle Extractor",
                "slug": "subtitle-extractor",
                "icon": "captions",
                "color": "#22c55e",
                "description": "Extraia legendas em SRT, VTT e TXT.",
                "route": None,
            },
            {
                "name": "Thumbnail Extractor",
                "slug": "thumbnail-extractor",
                "icon": "image",
                "color": "#ec4899",
                "description": "Extraia imagens e quadros de videos.",
                "route": None,
            },
            {
                "name": "Audio Transcriber",
                "slug": "audio-transcriber",
                "icon": "mic",
                "color": "#94a3b8",
                "description": "Transforme audio em texto com IA.",
                "route": None,
            },
            {
                "name": "Audio Normalizer",
                "slug": "audio-normalizer",
                "icon": "audio-lines",
                "color": "#14b8a6",
                "description": "Padronize o volume dos seus audios.",
                "route": None,
            },
        ],
    },
    {
        "title": "Image Tools",
        "icon": "images",
        "tools": [
            {
                "name": "BMP Converter",
                "slug": "bmp-converter",
                "icon": "file-image",
                "color": "#eab308",
                "description": "Converta e organize imagens BMP em lote.",
                "route": "index",
            },
            {
                "name": "Image Resizer",
                "slug": "image-resizer",
                "icon": "scan",
                "color": "#818cf8",
                "description": "Redimensione imagens individualmente ou em lote.",
                "route": None,
            },
            {
                "name": "Image Renamer",
                "slug": "image-renamer",
                "icon": "file-pen",
                "color": "#10b981",
                "description": "Renomeie e organize arquivos em lote.",
                "route": None,
            },
        ],
    },
]


def dashboard(request):
    """
    Exibe o dashboard e preserva a compatibilidade
    com as antigas URLs compartilhadas do conversor BMP.
    """

    if "session" in request.GET or request.method == "POST":
        return converter_views.index(request)

    context = {
        "tool_groups": TOOL_GROUPS,
        "total_tools": sum(
            len(group["tools"]) for group in TOOL_GROUPS
        ),
        "active_tools": sum(
            bool(tool["route"])
            for group in TOOL_GROUPS
            for tool in group["tools"]
        ),
    }

    return render(request, "dashboard.html", context)
