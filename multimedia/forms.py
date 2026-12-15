"""
UtilitsX 2.0 - Miroute
Formularios das ferramentas multimidia.
"""

from django import forms
from django.core.exceptions import ValidationError

from .services.validators import (
    validate_media_url,
    validate_output_format,
)

from .services.ffmpeg import (
    AUDIO_BITRATES,
    VIDEO_RESOLUTIONS,
)


class MediaDownloaderForm(forms.Form):

    MEDIA_TYPES = [
        ("audio", "Audio"),
        ("video", "Video"),
    ]

    OUTPUT_FORMATS = [
        ("mp3", "MP3"),
        ("wav", "WAV"),
        ("m4a", "M4A"),
        ("flac", "FLAC"),
        ("aac", "AAC"),
        ("ogg", "OGG"),
        ("mp4", "MP4"),
        ("webm", "WEBM"),
    ]

    url = forms.CharField(
        label="Endereco da midia",
        max_length=2048,
        widget=forms.URLInput(
            attrs={
                "class": "form-control",
                "placeholder": "https://www.youtube.com/watch?v=...",
                "autocomplete": "off",
                "spellcheck": "false",
            }
        ),
    )

    media_type = forms.ChoiceField(
        label="Tipo de midia",
        choices=MEDIA_TYPES,
        initial="audio",
        widget=forms.RadioSelect(),
    )

    output_format = forms.ChoiceField(
        label="Formato de saida",
        choices=OUTPUT_FORMATS,
        initial="mp3",
        widget=forms.Select(
            attrs={"class": "form-control"}
        ),
    )

    audio_bitrate = forms.TypedChoiceField(
        label="Qualidade do audio",
        choices=[
            (value, f"{value} kbps")
            for value in sorted(AUDIO_BITRATES)
        ],
        coerce=int,
        initial=192,
        required=False,
        empty_value=192,
        widget=forms.Select(
            attrs={"class": "form-control"}
        ),
    )

    video_resolution = forms.TypedChoiceField(
        label="Resolucao do video",
        choices=[
            (value, f"{value}p")
            for value in sorted(VIDEO_RESOLUTIONS)
        ],
        coerce=int,
        initial=720,
        required=False,
        empty_value=720,
        widget=forms.Select(
            attrs={"class": "form-control"}
        ),
    )

    authorized = forms.BooleanField(
        label=(
            "Confirmo que possuo autorizacao "
            "para baixar e converter esta midia."
        ),
        required=True,
        error_messages={
            "required": (
                "Confirme que possui autorizacao "
                "para processar esta midia."
            )
        },
    )

    def clean_url(self):

        return validate_media_url(
            self.cleaned_data["url"]
        )

    def clean(self):

        cleaned_data = super().clean()

        media_type = cleaned_data.get("media_type")
        output_format = cleaned_data.get("output_format")

        if media_type and output_format:

            try:

                validate_output_format(
                    media_type,
                    output_format,
                )

            except ValidationError as exc:

                self.add_error(
                    "output_format",
                    exc,
                )

        return cleaned_data

