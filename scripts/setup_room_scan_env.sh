#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_NAME="${1:-magician-roomscan}"
PY_VER="${PY_VER:-3.12}"
REQ_FILE="$ROOT_DIR/tiago_integration/requirements_room_scan.txt"

if ! command -v conda >/dev/null 2>&1; then
  echo "[ERROR] conda is not available in this shell."
  echo "Load your conda first, for example:"
  echo "  source ~/miniforge3/etc/profile.d/conda.sh"
  exit 1
fi

if [ ! -f "$REQ_FILE" ]; then
  echo "[ERROR] Missing requirements file: $REQ_FILE"
  exit 1
fi

echo "[1/5] Creating/updating conda env '$ENV_NAME' (python=$PY_VER)..."
conda create -y -n "$ENV_NAME" "python=$PY_VER" pip >/dev/null

echo "[2/5] Upgrading pip tooling..."
conda run -n "$ENV_NAME" python -m pip install --upgrade pip setuptools wheel >/dev/null

echo "[3/5] Installing pinned dependencies..."
conda run -n "$ENV_NAME" python -m pip install -r "$REQ_FILE"

echo "[4/5] Verifying key imports..."
conda run -n "$ENV_NAME" python - <<'PY'
import numpy, scipy, sklearn, open3d, cv2, torch, torchvision, tabulate, lmdb, trimesh, paramiko
print("numpy", numpy.__version__)
print("scipy", scipy.__version__)
print("sklearn", sklearn.__version__)
print("torch", torch.__version__)
print("torchvision", torchvision.__version__)
print("open3d ok")
print("opencv", cv2.__version__)
print("tabulate", tabulate.__version__)
print("lmdb", lmdb.__version__)
print("trimesh", trimesh.__version__)
print("paramiko", paramiko.__version__)
PY

echo "[5/5] Done."
echo
echo "Use this environment with:"
echo "  conda activate $ENV_NAME"
echo "  python tiago_integration/room_scan_manual.py --help"
