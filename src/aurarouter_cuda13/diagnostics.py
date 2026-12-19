"""Diagnostics for the AuraRouter CUDA 13.1 backend."""

from __future__ import annotations

from typing import Any

from aurarouter.backend_runtime import run_cuda_diagnostic

from . import get_bin_dir


def run_diagnostic() -> dict[str, Any]:
    """Verify that the NVIDIA GPU and CUDA 13 runtime library are available."""
    return run_cuda_diagnostic(get_bin_dir(), cuda_major=13)
