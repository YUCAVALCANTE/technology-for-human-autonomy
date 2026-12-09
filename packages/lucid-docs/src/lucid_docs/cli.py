"""CLI with content-free diagnostics."""

import argparse
import sys

from .engine import MAX_MEGABYTES, MAX_PAGES, DocumentError, convert


def main() -> int:
    parser = argparse.ArgumentParser(description="Extrai PDF/DOCX localmente para HTML e JSON.")
    parser.add_argument("source", help="Documento PDF ou DOCX")
    parser.add_argument("destination", help="Pasta nova para o relatório")
    parser.add_argument("--lang", default="pt-BR", help="Idioma do documento (padrão: pt-BR)")
    parser.add_argument(
        "--max-mb",
        type=float,
        default=MAX_MEGABYTES,
        help=f"Tamanho máximo do arquivo em MB (padrão: {MAX_MEGABYTES})",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=MAX_PAGES,
        help=f"Número máximo de páginas de um PDF (padrão: {MAX_PAGES})",
    )
    args = parser.parse_args()
    try:
        convert(
            args.source,
            args.destination,
            language=args.lang,
            max_megabytes=args.max_mb,
            max_pages=args.max_pages,
        )
    except DocumentError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except OSError:
        print("Não foi possível gravar a saída; verifique permissões e espaço.", file=sys.stderr)
        return 2
    print("Relatório criado: index.html, evidence.json e original preservado na pasta de saída.")
    return 0
