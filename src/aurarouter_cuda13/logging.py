"""Logging helper for the AuraRouter CUDA 13.1 backend."""

from __future__ import annotations

import logging

from aurarouter.backend_runtime import get_backend_logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a logger prefixed with the AuraRouter backend CUDA13 namespace."""
    suffix = f"CUDA13.{name}" if name else "CUDA13"
    return get_backend_logger(suffix)
