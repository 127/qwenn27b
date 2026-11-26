#!/bin/bash
# Qwen 3.8 27B (UD-Q4_K_M, ~16.6 GB) on llama.cpp b12774.
# First run downloads the model into ./models (resumable); later runs start right away.
# Chat UI + OpenAI-compatible API: http://127.0.0.1:12345
cd "$(dirname "$0")"
source ./preflight.sh
xattr -dr com.apple.quarantine engine 2>/dev/null
export LLAMA_CACHE="$PWD/models"
exec ./engine/llama-b12774/llama-server \
  -hf unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M \
  --no-mmproj \
  -c 65536 -ctk q8_0 -ctv q8_0 -np 1 \
  -ngl 99 \
  --temp 0.6 --top-p 0.95 --top-k 20 \
  --host 127.0.0.1 --port 12345
