#!/usr/bin/env python3
"""Make openwakeword 0.5.1 importable without onnxruntime.

openwakeword 0.5.1 imports onnxruntime unconditionally in ``openwakeword/vad.py``
(for its optional Silero VAD). On 32-bit ARM only ``tflite-runtime`` is
available, so the import is made optional. The TFLite inference path does not
use the VAD module.

Run this with the same Python interpreter as the Billy virtual environment,
after installing openwakeword 0.5.1 with ``--no-deps``.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

MARKER = b"TFLite-only installs"
NEEDLE = b"import onnxruntime as ort"


def main() -> int:
    spec = importlib.util.find_spec("openwakeword")
    if spec is None or not spec.submodule_search_locations:
        raise SystemExit("openwakeword is not installed in this Python environment")
    package_dir = Path(next(iter(spec.submodule_search_locations)))
    vad_path = package_dir / "vad.py"
    data = vad_path.read_bytes()
    if MARKER in data:
        print(f"openwakeword vad.py already patched: {vad_path}")
        return 0
    if NEEDLE not in data:
        raise SystemExit(f"Unexpected openwakeword vad.py content, not patched: {vad_path}")
    newline = b"\r\n" if b"\r\n" in data else b"\n"
    replacement = newline.join(
        [
            b"try:",
            b"    import onnxruntime as ort",
            b"except ImportError:  # TFLite-only installs (for example 32-bit ARM)",
            b"    ort = None",
        ]
    )
    vad_path.write_bytes(data.replace(NEEDLE, replacement, 1))
    print(f"Patched {vad_path}: onnxruntime import is now optional")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
