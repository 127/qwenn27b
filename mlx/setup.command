#!/bin/bash
# One-time setup: creates a Python environment in ./mlx/.venv and installs mlx-lm.
# Uses uv if it is installed, otherwise a Homebrew Python 3.10+.
set -e
cd "$(dirname "$0")"
if command -v uv >/dev/null 2>&1; then
  uv venv --python 3.12 .venv
  uv pip install --python .venv/bin/python -U mlx-lm
else
  PY=""
  for c in python3 python3.14 python3.13 python3.12 python3.11 python3.10; do
    if command -v "$c" >/dev/null 2>&1 && \
       "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
      PY="$c"; break
    fi
  done
  if [ -z "$PY" ]; then
    echo "No uv and no Python 3.10+ found. Install one of them first:"
    echo "  brew install uv"
    exit 1
  fi
  "$PY" -m venv .venv
  .venv/bin/pip install -U pip mlx-lm
fi
echo
echo "Done. mlx-lm version:"
.venv/bin/python -c "import mlx_lm; print(mlx_lm.__version__)"
