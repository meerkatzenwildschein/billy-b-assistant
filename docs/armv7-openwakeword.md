# 32-bit Raspberry Pi OS (armv7l) fork – v2.9.2 with TFLite openWakeWord

This fork ports upstream Billy **v2.9.2** to 32-bit Raspberry Pi OS
(`armv7l`, Python 3.11, tested on a Raspberry Pi 2 Model B Rev 1.1) by keeping
openWakeWord on **TFLite** instead of ONNX Runtime.

## Dependency check against v2.9.2

All 83 packages pinned in `dependencies/legacy-constraints.txt` have a
`cp311`/`abi3` armv7l or pure-Python wheel on piwheels/PyPI **except**:

- `onnxruntime==1.30.0` – no linux-armv7l wheels (PyPI ships `aarch64` only,
  piwheels has no builds). Replaced by `tflite-runtime==2.14.0` on armv7l.
- `ai-edge-litert==2.2.0` – no armv7l wheels. Not installed; `openwakeword`
  0.5.1 uses `tflite_runtime` instead of `ai-edge-litert`.

`aec-audio-processing==1.0.1` and `webrtcvad-wheels==2.0.14` do have
`cp311-linux_armv7l` wheels on piwheels. `numpy` is pinned to `<2` on armv7l
because `tflite-runtime 2.14.0` is built against the NumPy 1.x C API
(`numpy 1.26.4` has an armv7l wheel; SciPy 1.17.1 supports `numpy>=1.26,<2.x`
per its metadata; if not, use SciPy from the lock as resolved).

What is skipped or changed for armv7l in this fork:

| Upstream v2.9.2 | armv7l fork |
|---|---|
| `openwakeword==0.6.0` + `ai-edge-litert` or ONNX | `openwakeword==0.5.1` (`--no-deps` + `vad.py` patch) + `tflite-runtime==2.14.0` |
| `onnxruntime==1.30.0` constraint | excluded from constraints on armv7l |
| `numpy==2.4.6` constraint | excluded; `requirements.txt` installs `numpy<2` |
| openWakeWord 0.6.0 migration at core startup (`billy_runtime/legacy_dependencies.py`) | skipped on `armv7l` (keeps 0.5.1) |
| Managed release environments/updater (`billy_runtime/environments.py`) | still requires 64-bit aarch64 locks and ≥ 3 GiB free; not available on armv7l |

## openWakeWord backend changes

- `application/core/wakeword/openwakeword.py` accepts `.onnx` **and**
  `.tflite` models; the inference framework follows the file extension.
  `ncpu` is passed to `openwakeword.Model` (`WAKE_WORD_OPENWAKEWORD_NCPU`,
  default `min(4, CPU count)`).
- `application/core/wakeword/listener.py` and `application/core/button.py`
  pass `WAKE_WORD_OPENWAKEWORD_NCPU` through.
- Web UI (`application/webconfig`) lists `.onnx`/`.tflite` models and uploads
  accept `.ppn`, `.onnx` and `.tflite`; configuration schema allows
  `WAKE_WORD_OPENWAKEWORD_NCPU` (1–16).

## Bundled TFLite models

| File | Purpose |
|---|---|
| `wakewords/hey-billy.tflite` | „Hey Billy“ wake-word model (416 KB), converted from `hey-billy.onnx` via a `Transpose` wrapper + `onnx2tf`; input `[1,16,96]` float32, max diff to ONNX `6e-8` |
| `wakewords/hey-billy.onnx` | Original ONNX wake-word model (64-bit platforms) |
| `wakewords/openwakeword/melspectrogram.tflite` | TFLite mel-spectrogram preprocessor |
| `wakewords/openwakeword/embedding_model.tflite` | INT8-quantized embedding model (391 KB, float32 in/out); cosine to float32 embeddings on held-out TTS speech windows: min `0.981`, mean `0.995` |
| `wakewords/openwakeword/*.onnx` | Original ONNX support models |

The INT8 embedding model is a load-bearing part of the armv7l port: on the
Pi 2 the float32 embedding model needs ~162 ms/frame (1 thread) or ~101 ms
(4 threads), while the INT8 build needs ~48 ms with 4 threads; the full
TFLite pipeline takes ~55–60 ms per 80 ms frame. Validation: “Hey Billy” TTS
clips scored `0.998/0.982/0.983` vs `0.998/0.987/0.984` float32.

## Install on the armv7l Pi

```bash
cd ~/billy-b-assistant
source ./venv/bin/activate
pip install -r ./requirements.txt
bash setup/install_armv7_wakeword.sh ./venv/bin/python
```

`requirements.txt` installs everything from the v2.9.2 legacy lock (piwheels
`--extra-index-url` suggested if not already in `/etc/pip.conf`) except the
three armv7l exclusions above; `setup/install_armv7_wakeword.sh` installs
`openwakeword==0.5.1` with `--no-deps`, its pure-Python runtime dependencies
(`scikit-learn`, `tqdm`, `requests`, `scipy`), runs
`setup/patch_openwakeword_tflite.py` (makes the unused Silero-VAD
`onnxruntime` import optional) and verifies imports.

## Configure `.env`

```ini
WAKE_WORD_ENABLED=false
WAKE_WORD_BACKEND=openwakeword
WAKE_WORD_OPENWAKEWORD_MODEL_PATH=hey-billy.tflite
WAKE_WORD_OPENWAKEWORD_THRESHOLD=0.50
WAKE_WORD_OPENWAKEWORD_NCPU=4
```

On the Pi 2 wake-word was tested and left **disabled** (`WAKE_WORD_ENABLED=false`):
even with the INT8 embedding model and 4 threads it saturates ~70 % of all
four cores and produced `Wake-word stream status: input overflow` warnings,
so detection was unreliable. On a Pi 3B+/Pi 4/Pi 5 it should have ample
headroom. `hey-billy.tflite` is the default openWakeWord model in this fork.

## Notes

- Upstream v2.9.2 features (GPT-Live, xAI, Home Assistant Assist satellite,
  Bluetooth audio/calls, recovery/release UI, etc.) are present in the source
  tree; `cryptography`, `dbus-next`, `aec-audio-processing` and
  `webrtcvad-wheels` wheels exist for armv7l. Hardware-dependent features
  (Bluetooth/PipeWire calls, camera, system components) still depend on the
  installed OS packages.
- `billy_runtime/environments.py` intentionally still rejects `armv7l` for
  managed updates (the upstream locks are aarch64-only and require ≥ 3 GiB
  free space). On this Pi 2, updates are done by checking out a fork branch
  and installing into the legacy `venv` as above.
- No root-only build dependencies are needed; all wheels above are
  prebuilt armv7l wheels on piwheels/PyPI for Python 3.11.
