"""Local document extraction with explicit provenance and gaps."""

from .engine import MAX_MEGABYTES, MAX_PAGES, DocumentError, convert

__version__ = "0.1.0a4"
__all__ = ["MAX_MEGABYTES", "MAX_PAGES", "DocumentError", "convert"]
