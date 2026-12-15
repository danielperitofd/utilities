"""
UtilitsX 2.0 - Miroute
Configuracao central de rotas.
"""

from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

from converter import views
from config.dashboard import dashboard


urlpatterns = [

    # UTILITSX - DASHBOARD
    path('', dashboard, name='dashboard'),

    # IMAGE TOOLS - BMP CONVERTER
    path('tools/bmp-converter/', views.index, name='index'),

    # LEGACY - ROTAS PRESERVADAS
    path('confirm-name/<int:image_id>/', views.confirm_name, name='confirm_name'),
    path('view-image/<int:image_id>/', views.view_image, name='view_image'),
    path('download-image/<int:image_id>/', views.download_image, name='download_image'),
    path('download-selected/', views.download_selected, name='download_selected'),
    path('download-all/', views.download_all, name='download_all'),
    path('delete-image/<int:image_id>/', views.delete_image, name='delete_image'),
    path('clear-images/', views.clear_images, name='clear_images'),

]


# UtilitsX 2.0 - Multimedia Tools
if getattr(settings, "UTILITSX_MEDIA_ENABLED", False):
    urlpatterns += [
        path("tools/", include("multimedia.urls")),
    ]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )

    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATIC_ROOT
    )
