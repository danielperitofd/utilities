/**
 * UtilitsX 2.0 - Miroute
 * Media Downloader Controller
 */

'use strict';

const MediaDownloader = {

    formats: {
        audio: ['mp3', 'wav', 'm4a', 'flac', 'aac', 'ogg'],
        video: ['mp4', 'webm']
    },

    losslessFormats: ['wav', 'flac'],

    preferences: {
        audio: 'mp3',
        video: 'mp4'
    },

    currentType: null,

    init() {

        this.form = document.getElementById(
            'media-downloader-form'
        );

        if (!this.form) return;

        this.elements = {

            mediaTypes: this.form.querySelectorAll(
                'input[name="media_type"]'
            ),

            outputFormat: document.getElementById(
                'id_output_format'
            ),

            audioBitrate: document.getElementById(
                'id_audio_bitrate'
            ),

            videoResolution: document.getElementById(
                'id_video_resolution'
            ),

            audioGroup: document.getElementById(
                'audio-quality-group'
            ),

            videoGroup: document.getElementById(
                'video-quality-group'
            ),

            audioHelp: document.getElementById(
                'audio-quality-help'
            ),

            processButton: document.getElementById(
                'process-button'
            ),

            processingStatus: document.getElementById(
                'processing-status'
            )

        };

        this.originalOptions = Array.from(
            this.elements.outputFormat.options
        ).map(option => option.cloneNode(true));

        const initialType = this.getMediaType();
        const initialFormat = this.elements.outputFormat.value;

        if (this.formats[initialType].includes(initialFormat)) {

            this.preferences[initialType] = initialFormat;

        }

        this.bindEvents();
        this.updateInterface();

        console.info(
            '[UtilitsX] Media Downloader inicializado.'
        );

    },

    getMediaType() {

        const selected = this.form.querySelector(
            'input[name="media_type"]:checked'
        );

        return selected?.value === 'video'
            ? 'video'
            : 'audio';

    },

    bindEvents() {

        this.elements.mediaTypes.forEach(radio => {

            radio.addEventListener('change', () => {

                this.updateInterface();
                this.resetStatus();

            });

        });

        this.elements.outputFormat.addEventListener(
            'change',
            () => {

                this.preferences[this.getMediaType()] =
                    this.elements.outputFormat.value;

                this.updateQualityOptions();
                this.resetStatus();

            }
        );

        this.form.addEventListener('input', () => {

            this.resetStatus();

        });

        this.form.addEventListener('submit', event => {

            this.handleSubmit(event);

        });

        window.addEventListener('pageshow', () => {

            this.updateInterface();
            this.resetStatus();

        });

    },

    updateInterface() {

        const type = this.getMediaType();

        if (this.currentType !== type) {

            this.updateFormats(type);
            this.currentType = type;

        }

        this.updateQualityOptions();

    },

    updateFormats(type) {

        const select = this.elements.outputFormat;
        const allowedFormats = this.formats[type];

        select.replaceChildren();

        this.originalOptions.forEach(option => {

            if (allowedFormats.includes(option.value)) {

                select.appendChild(
                    option.cloneNode(true)
                );

            }

        });

        const preferred = this.preferences[type];

        select.value = allowedFormats.includes(preferred)
            ? preferred
            : allowedFormats[0];

    },

    updateQualityOptions() {

        const type = this.getMediaType();
        const format = this.elements.outputFormat.value;

        const isAudio = type === 'audio';
        const isLossless = this.losslessFormats.includes(format);

        this.elements.audioGroup.hidden = !isAudio;
        this.elements.videoGroup.hidden = isAudio;

        this.elements.audioBitrate.disabled =
            !isAudio || isLossless;

        this.elements.videoResolution.disabled = isAudio;

        if (isAudio && isLossless) {

            this.elements.audioHelp.textContent =
                'Formato sem perdas adicionais. Bitrate não aplicável.';

        } else {

            this.elements.audioHelp.textContent =
                'Bitrate de saída. Não melhora a qualidade da fonte.';

        }

        const buttonText =
            this.elements.processButton.querySelector('span');

        if (buttonText) {

            buttonText.textContent = isAudio
                ? 'Baixar áudio'
                : 'Baixar vídeo';

        }

    },

    handleSubmit(event) {

        if (!this.form.checkValidity()) {

            event.preventDefault();
            this.form.reportValidity();

            return;

        }

        const status = this.elements.processingStatus;

        status.hidden = false;

        status.querySelector('strong').textContent =
            'Solicitação enviada.';

        status.querySelector('p').textContent =
            'Aguarde a resposta do servidor e acompanhe os downloads do navegador.';

        const icon = status.querySelector('svg');

        if (icon) {

            icon.style.animation = 'none';

        }

    },

    resetStatus() {

        this.elements.processingStatus.hidden = true;
        this.elements.processButton.disabled = false;

    }

};


document.addEventListener('DOMContentLoaded', () => {

    MediaDownloader.init();

});

