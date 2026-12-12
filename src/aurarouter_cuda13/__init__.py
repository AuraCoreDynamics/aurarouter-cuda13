"""AuraRouter CUDA 13.5 Backend Package."""

import io
import os
import sys
import platform
import tarfile
from pathlib import Path
from .logging import get_logger

logger = get_logger()


def _ensure_extracted(bin_dir: Path, plat: str) -> Path:
    """Extract payload.tar.gz (or chunked payload.tar.gz.00, .01, ...) lazily on first use."""
    binary_name = "llama-server.exe" if sys.platform == "win32" else "llama-server"
    if (bin_dir / binary_name).exists():
        return bin_dir

    single_archive = bin_dir / "payload.tar.gz"
    chunks = sorted(bin_dir.glob("payload.tar.gz.[0-9][0-9]"))
    if not single_archive.exists() and not chunks:
        return bin_dir

    target_dir = bin_dir
    try:
        test_file = bin_dir / ".write_test"
        test_file.touch()
        test_file.unlink()
    except OSError:
        target_dir = Path.home() / ".auracore" / "aurarouter" / "bin" / "aurarouter-cuda13" / plat
        target_dir.mkdir(parents=True, exist_ok=True)
        if (target_dir / binary_name).exists():
            return target_dir

    if single_archive.exists():
        logger.info(f"Extracting {single_archive.name} to {target_dir}...")
        with tarfile.open(single_archive, "r:gz") as tf:
            tf.extractall(target_dir, filter="data")
    else:
        logger.info(f"Extracting {len(chunks)} payload chunks to {target_dir}...")
        buf = io.BytesIO()
        for chunk in chunks:
            buf.write(chunk.read_bytes())
        buf.seek(0)
        with tarfile.open(fileobj=buf, mode="r:gz") as tf:
            tf.extractall(target_dir, filter="data")

    return target_dir


def get_bin_dir() -> Path:
    """Return the absolute path to the bundled binaries directory for the current platform."""
    machine = platform.machine().lower()

    if sys.platform == "win32" and machine in ("amd64", "x86_64"):
        plat = "win-x64"
    elif sys.platform == "linux" and machine == "x86_64":
        plat = "linux-x64"
    elif sys.platform == "darwin" and machine in ("x86_64", "arm64"):
        plat = "macos-x64"
    else:
        raise RuntimeError(f"Unsupported platform for this backend package: {sys.platform}/{machine}")

    return _ensure_extracted(Path(__file__).parent / "bin" / plat, plat)


def setup_runtime_environment():
    """Configure the environment (like PATH/DLL search paths) to ensure binaries can load their dependencies."""
    try:
        bin_dir = get_bin_dir()
        if sys.platform == "win32" and hasattr(os, "add_dll_directory"):
            logger.debug(f"Adding DLL directory: {bin_dir}")
            os.add_dll_directory(str(bin_dir))

        logger.debug(f"Prepending to PATH: {bin_dir}")
        os.environ["PATH"] = str(bin_dir) + os.pathsep + os.environ.get("PATH", "")
    except Exception as e:
        logger.error(f"Failed to setup runtime environment: {e}")
