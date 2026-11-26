#!/bin/bash
# Qwen 3.8 27B (MLX 4-bit, ~16.1 GB) on mlx-lm, with memory limits and a memory guard.
# Same model as ../start.command, different engine. Only one engine at a time.
# First run downloads the model into ./mlx/models (resumable).
# OpenAI-compatible API: http://127.0.0.1:12345/v1  (no built-in chat page)
cd "$(dirname "$0")"
source ../preflight.sh
source ./guard.sh
if [ ! -x .venv/bin/python ]; then
  ./setup.command || exit 1
fi
export HF_HOME="$PWD/models"
export MLX_MEMORY_LIMIT_GB="${MLX_MEMORY_LIMIT_GB:-18}"
export MLX_CACHE_LIMIT_GB="${MLX_CACHE_LIMIT_GB:-0.5}"

# Memory-related server settings:
#   one request at a time, one stored prompt cache capped at 2 GB,
#   prompt read in smaller steps, context cache compressed to 8 bits.
.venv/bin/python server_limited.py \
  --model mlx-community/Qwen3.8-27B-4bit \
  --host 127.0.0.1 --port 12345 \
  --temp 0.6 --top-p 0.95 --top-k 20 \
  --max-tokens 32768 \
  --prompt-concurrency 1 --decode-concurrency 1 \
  --prompt-cache-size 1 --prompt-cache-bytes 2GB \
  --prefill-step-size 512 \
  --kv-bits 8 &
SERVER_PID=$!
trap 'kill "$SERVER_PID" 2>/dev/null' INT TERM EXIT
guard_watch "$SERVER_PID"
wait "$SERVER_PID" 2>/dev/null
