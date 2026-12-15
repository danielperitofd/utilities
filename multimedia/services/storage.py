"""
UtilitsX 2.0 - Miroute
Gerenciamento de arquivos temporarios.
"""

from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

from django.conf import settings


MAX_FILE_SIZE = 500 * 1024 * 1024
MIN_FREE_SPACE = 2 * 1024 * 1024 * 1024


def get_processing_root():
    """
    Retorna o diretorio privado de processamento.
    """

    root = Path(
        getattr(
            settings,
            "MULTIMEDIA_TEMP_ROOT",
            settings.BASE_DIR / "processing_temp"
        )
    ).resolve()

    root.mkdir(
        parents=True,
        exist_ok=True,
        mode=0o700
    )

    return root


def get_available_space():
    """
    Retorna o espaco disponivel em bytes.
    """

    root = get_processing_root()

    return shutil.disk_usage(root).free


def ensure_available_space():
    """
    Verifica a disponibilidade de armazenamento.
    """

    if get_available_space() < MIN_FREE_SPACE:
        raise RuntimeError(
            "Espaco insuficiente no servidor."
        )


@contextmanager
def temporary_workspace():
    """
    Cria um diretorio exclusivo para cada operacao
    e remove seus arquivos ao finalizar o contexto.
    """

    ensure_available_space()

    with TemporaryDirectory(
        prefix="job_",
        dir=get_processing_root()
    ) as directory:

        yield Path(directory)


def validate_file_size(file_path):
    """
    Valida a existencia e o tamanho do arquivo.
    """

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            "Arquivo nao encontrado."
        )

    size = path.stat().st_size

    if size <= 0:
        raise ValueError("Arquivo vazio.")

    if size > MAX_FILE_SIZE:
        raise ValueError(
            "O arquivo excede o limite de 500 MB."
        )

    return size


def format_file_size(size):
    """
    Converte bytes para uma unidade legivel.
    """

    value = float(size)

    for unit in ("B", "KB", "MB", "GB", "TB"):

        if value < 1024 or unit == "TB":
            return f"{value:.2f} {unit}"

        value /= 1024

