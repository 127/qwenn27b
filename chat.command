#!/bin/bash
# Console chat with Qwen 3.8 27B. Stop the server (start.command) first:
# two copies of the model do not fit in 24 GB.
cd "$(dirname "$0")"
source ./preflight.sh   # also refuses to start while a server is running
xattr -dr com.apple.quarantine engine 2>/dev/null
export LLAMA_CACHE="$PWD/models"
exec ./engine/llama-b12774/llama-cli \
  -hf unsloth/Qwen3.8-27B-GGUF:UD-Q4_K_M \
  --no-mmproj \
  -c 65536 -ctk q8_0 -ctv q8_0 \
  -ngl 99 \
  --temp 0.6 --top-p 0.95 --top-k 20
