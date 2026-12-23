#!/usr/bin/env bash
# Install openWakeWord for 32-bit Raspberry Pi OS (armv7l, Python 3.11).
#
# openwakeword 0.5.1 declares onnxruntime unconditionally, and onnxruntime has
# no linux-armv7l wheels. It is therefore installed with --no-deps, while
# tflite-runtime provides the inference backend.

set -euo pipefail

PYTHON="${1:-python3}"
PIP_INDEX="--extra-index-url https://www.piwheels.org/simple"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"$PYTHON" -m pip install $PIP_INDEX "numpy<2" "tflite-runtime==2.14.0" "scipy" "tqdm" "requests" "scikit-learn"
"$PYTHON" -m pip install --no-deps "openwakeword==0.5.1"
"$PYTHON" "$SCRIPT_DIR/patch_openwakeword_tflite.py"
"$PYTHON" -c "import openwakeword; from openwakeword.model import Model; import tflite_runtime.interpreter; print('openWakeWord TFLite runtime ready')"
