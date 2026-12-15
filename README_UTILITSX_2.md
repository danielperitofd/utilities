# UtilitsX 2.0 - Miroute

Plataforma modular de ferramentas digitais e multimidia.

## Versao

- Versao: 2.0.0-alpha.1
- Branch: utilitsx-2.0-dev
- Ambiente: desenvolvimento

## Stack tecnologica

- Ubuntu 24.04
- Python 3.12
- Django 5.0.1
- Pillow 11.0.0
- Gunicorn 25.0.3
- yt-dlp 2026.12.12
- Deno 2.9.9
- FFmpeg
- FFprobe
- SQLite em desenvolvimento
- PostgreSQL na configuracao legada
- HTML5, CSS3 e JavaScript
- Lucide Icons 0.456.0

## Instalacao das dependencias

### Dependencias do Ubuntu

    sudo apt update
    sudo apt install ffmpeg

### Ambiente virtual Python

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements_django.txt

### Runtime JavaScript isolado

    npm install --prefix "$HOME/.local/opt/utilitsx-runtime" --no-audit --no-fund deno@2

### Variavel de ambiente opcional

    export UTILITSX_DENO_PATH="$HOME/.local/opt/utilitsx-runtime/node_modules/.bin/deno"

## Configuracao Django

    python manage.py migrate --settings=config.settings_dev
    python manage.py check --settings=config.settings_dev

## Executar em desenvolvimento

    python manage.py runserver 127.0.0.1:8096 --settings=config.settings_dev

Dashboard:

    http://127.0.0.1:8096/

Media Downloader:

    http://127.0.0.1:8096/tools/media-downloader/

## Arquitetura multimidia

    multimedia/
        forms.py
        views.py
        urls.py
        models.py
        services/
            validators.py
            storage.py
            downloader.py
            ffmpeg.py
            ffprobe.py

## Ferramentas

### Multimedia Tools

- Media Downloader - prototipo funcional
- Audio Converter - planejado
- Video Converter - planejado
- Media Cutter - planejado
- Video Compressor - planejado
- Subtitle Extractor - planejado
- Thumbnail Extractor - planejado
- Audio Transcriber - planejado
- Audio Normalizer - planejado

### Image Tools

- BMP Converter - legado preservado
- Image Resizer - planejado
- Image Renamer - planejado

## Limites iniciais

- Duracao maxima: 30 minutos
- Tamanho maximo pretendido por arquivo: 500 MiB
- Resolucao vertical maxima: 1080 pixels
- Download: timeout de 300 segundos
- Conversao: timeout de 600 segundos
- Espaco livre minimo: 2 GiB

## Testes realizados

- Django System Check
- Validacao de sintaxe JavaScript
- Renderizacao do dashboard
- Download e conversao MP3
- Download e conversao MP4
- Analise de metadados com FFprobe
- Decodificacao integral do MP4 com FFmpeg

## Roadmap

- Nome original da midia nos arquivos
- Preview com thumbnail e metadados
- Celery e Redis
- Processamento assincrono
- Progresso em tempo real
- Cancelamento de tarefas
- Controle de concorrencia
- Limites efetivos de recursos
- Isolamento de processos e rede
- Testes automatizados
- Revisao de seguranca e dependencias
- Homologacao para producao

## Seguranca

Esta versao e experimental e exclusiva para desenvolvimento.

Nao utilizar o servidor Django runserver em producao.

Nao versionar credenciais, arquivos de ambiente, bancos de
dados de desenvolvimento ou arquivos temporarios.

Utilizar somente midias cujo download e processamento
sejam autorizados.

A publicacao depende de revisao de seguranca, controle
de recursos e homologacao.

## Desenvolvimento

Miroute - Solucoes Digitais
