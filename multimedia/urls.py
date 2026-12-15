"""
UtilitsX 2.0 - Miroute
Rotas das ferramentas multimidia.
"""

from django.urls import path

from . import views


app_name = "multimedia"


urlpatterns = [
    path(
        "media-downloader/",
        views.media_downloader,
        name="media_downloader",
    ),
]
