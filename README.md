# qwenn27b — Qwen 3.8 27B locally on an Apple Silicon Mac

Run Qwen 3.8 27B offline on the Mac GPU with two engines, llama.cpp and MLX,
and compare their speed and answer quality on the same model.

Tested on a MacBook with an M5 chip and 24 GB of memory.

| Engine | Start with | Model | Size |
|---|---|---|---|
| llama.cpp (build b12774) | `./start.command` | `unsloth/Qwen3.8-27B-GGUF`, UD-Q4_K_M | 16.6 GB |
| MLX (mlx-lm) | `./mlx/start.command` | `mlx-community/Qwen3.8-27B-4bit` | 16.1 GB |

Both serve an OpenAI-compatible API on http://127.0.0.1:12345/v1.
Run only one at a time: two copies of the model do not fit in 24 GB.

## Results

Speed on M5 / 24 GB, median of 3 runs, 256 output tokens
(`results/compare-llamacpp-vs-mlx.txt`):

| Engine | Prompt | Prompt tokens | First token, s | Prompt reading, tok/s | Generation, tok/s |
|---|---|---:|---:|---:|---:|
| llama.cpp | short | 137 | 0.50 | 276 | 16.0 |
| llama.cpp | long | 3118 | 8.11 | 384 | 16.0 |
| MLX | short | 138 | 0.42 | 330 | 17.7 |
| MLX | long | 3118 | 5.84 | 534 | 17.5 |

MLX generates about 10% faster and reads long prompts 39% faster.

## Requirements

- Apple Silicon Mac with at least 24 GB of memory.
- About 35 GB of free disk space for both models, 17 GB for one.
- Python 3.10+ for the benchmark scripts (standard library only).
- For MLX: `uv` (`brew install uv`) or Homebrew Python 3.10+.

## Setup

```bash
git clone <this repository> qwenn27b
cd qwenn27b
```

**llama.cpp.** Download the prebuilt macOS build into `engine/`:

```bash
mkdir -p engine
curl -L -o engine/llama.tar.gz \
  https://github.com/ggml-org/llama.cpp/releases/download/b12774/llama-b12774-bin-macos-arm64.tar.gz
tar xzf engine/llama.tar.gz -C engine
```

The first `./start.command` downloads the model from Hugging Face into `models/`
(16.6 GB, resumes if interrupted).

**MLX.** Nothing to do in advance. The first `./mlx/start.command` runs
`mlx/setup.command`, which installs mlx-lm into `mlx/.venv`, and then downloads the
model into `mlx/models/` (16.1 GB).

**Before every session.** Raise the GPU memory limit once after each reboot and close
heavy apps:

```bash
sudo sysctl iogpu.wired_limit_mb=20480
```

Without it the model fails with `Insufficient Memory`. The start scripts refuse to run
until the limit is raised.

## Repository contents

| Item | Purpose |
|---|---|
| `start.command` | llama.cpp server: browser chat and API on port 12345 |
| `chat.command` | llama.cpp chat in the terminal (no server) |
| `mlx/start.command` | MLX server on port 12345, with memory limits and guard |
| `mlx/setup.command` | One-time install of mlx-lm into `mlx/.venv` |
| `mlx/server_limited.py` | Caps MLX memory before the server loads the model |
| `mlx/guard.sh` | Kills the MLX server if the system runs out of memory |
| `preflight.sh` | Checks done by every start script (port free, GPU limit raised) |
| `bench.py` | Speed benchmark, works against either engine |
| `quality.py` | Quality check: 10 coding tasks graded by unit tests |
| `night.py` | Runs the quality check on both engines unattended |
| `check_servers.py` | Starts each engine, sends one request, stops it |
| `tasks/` | The 10 coding tasks (see `tasks/SOURCE.md`) |
| `results/` | Saved benchmark results |

Created locally and not stored in the repository: `engine/` (llama.cpp programs),
`models/` and `mlx/models/` (model files), `mlx/.venv/` (Python environment).

## Comparing speed

```bash
# 1. llama.cpp: start ./start.command in another window, then
python3 bench.py run --label llamacpp

# 2. Stop llama.cpp (Ctrl+C), start ./mlx/start.command, wait for the model, then
python3 bench.py run --label mlx

# 3. Side by side
python3 bench.py compare results/llamacpp.json results/mlx.json
```

What the benchmark measures, identically for both engines:

- Two prompts: short (about 140 tokens) and long (about 3100 tokens).
- One warm-up run is discarded, then 3 runs; the median is reported.
- Prompt reading speed = prompt tokens / time to first token.
- Generation speed = tokens after the first / time from first to last token.
- 256 output tokens, temperature 0, a unique prompt each run so caches do not help.

One full pass takes a few minutes per engine.

## Comparing answer quality

`quality.py` gives both engines the same 10 coding tasks and grades each answer by
running the task's unit tests.

```bash
python3 quality.py run --label llamacpp      # with ./start.command running
python3 quality.py run --label mlx           # with ./mlx/start.command running
python3 quality.py compare results/quality-llamacpp.json results/quality-mlx.json
```

- Expect roughly 1.5 to 2.5 hours per engine: the model thinks for several minutes per attempt.
- A run can be interrupted and restarted; finished tasks are skipped (`--force` redoes them).
- Grading runs the model's code on your Mac, in a temporary folder with a 60 s limit.
- Full answers are saved in `results/quality-<label>/`.
- Two attempts per task, as in the Aider benchmark: if the unit tests fail, the model sees
  the test output once and may fix its answer. The table shows `PASS try 1` or `PASS try 2`.
- Temperature 0.6, reasoning effort `medium`, up to 16384 output tokens per attempt.
  The model's default effort, `xhigh`, used up the whole limit on thinking in 19 of 20 runs.
- Results made with an older method are moved to `results/_archive/` automatically.

Ten tasks only reveal a large gap. A difference of one or two tasks is noise,
because answers are sampled and vary from run to run.

### Overnight, unattended

```bash
sudo sysctl iogpu.wired_limit_mb=20480      # once per boot
python3 night.py
```

`night.py` stops whatever holds port 12345, starts llama.cpp, runs the 10 tasks, stops it,
then does the same for MLX and saves `results/compare-quality-llamacpp-vs-mlx.txt`.
It keeps the Mac awake (plug in the charger, keep the lid open), restarts a server that
dies mid-run (that task counts as failed) and can be started again to resume.
Expect roughly 1.5 to 2.5 hours per engine. Log: `results/night.log`.

## Engine settings

llama.cpp (`start.command`):

- Context 64K tokens (`-c 65536`), context cache stored at 8 bits, one request at a time.
- All layers on the GPU (`-ngl 99`), image input off (`--no-mmproj`).
- Sampling: temperature 0.6, top-p 0.95, top-k 20.

MLX (`mlx/start.command`):

- Sampling: temperature 0.6, top-p 0.95, top-k 20; up to 32768 output tokens.
- Memory limit 18 GiB and buffer cache 0.5 GiB (`MLX_MEMORY_LIMIT_GB`, `MLX_CACHE_LIMIT_GB`).
- One request at a time; one saved prompt cache, capped at 2 GB.
- Prompt read in steps of 512 tokens; context cache stored at 8 bits after 5000 tokens.
- No built-in chat page: use the API or any OpenAI-compatible client.

## Memory safety

An MLX server without limits froze and rebooted a 24 GB Mac during a benchmark.
By default MLX may use 1.5x the recommended GPU memory, keeps freed buffers up to the
same size, and keeps up to 10 prompt caches.

What this repository does about it:

- `preflight.sh` refuses to start an engine while another one holds port 12345,
  or while the GPU limit is not raised.
- `mlx/server_limited.py` caps MLX memory and its buffer cache.
- `mlx/guard.sh` checks the system every second and kills the MLX server if memory
  pressure turns critical or swap grows by more than 3 GB (`SWAP_GROWTH_LIMIT_MB`).

The MLX memory limit is a target inside MLX, not a hard wall. Save your work before an
MLX run. llama.cpp reserves its memory at startup, so it needs no guard.

## Troubleshooting

- `Insufficient Memory`: the GPU limit was not raised, or too many apps are open.
  If it still fails, lower the context in `start.command` and `chat.command` to `-c 32768`.
- `error: --model or -hf is required`: `llama-cli` was started without parameters.
  Use `chat.command`.
- `mlx/setup.command` says no Python found: run `brew install uv` and try again.
- macOS blocks the llama.cpp programs as downloaded from the internet: the start scripts
  remove that mark themselves; if it persists, run `xattr -dr com.apple.quarantine engine`.

## License

[MIT](LICENSE), © 2026 Marat Mamiashev. You may use, change and redistribute this code,
including commercially, as long as you keep the copyright line and the license text
in every copy or substantial part of it.

## Credits

- [llama.cpp](https://github.com/ggml-org/llama.cpp) and [mlx-lm](https://github.com/ml-explore/mlx-lm).
- Model files: [unsloth](https://huggingface.co/unsloth/Qwen3.8-27B-GGUF) and
  [mlx-community](https://huggingface.co/mlx-community/Qwen3.8-27B-4bit).
- Coding tasks: [Exercism](https://github.com/exercism/python) (MIT License), selected by the
  [Aider Polyglot benchmark](https://github.com/Aider-AI/polyglot-benchmark).
