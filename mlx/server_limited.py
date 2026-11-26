"""Starts mlx_lm.server with memory limits.

By default MLX may use up to 1.5x the recommended GPU memory and keeps freed
buffers in a cache of the same size. On a 24 GB Mac that is more than the
machine has, and the system can freeze. This wrapper caps both before the
server loads the model. All command-line arguments go to mlx_lm.server as is.

  MLX_MEMORY_LIMIT_GB  total memory MLX should use      (default 18)
  MLX_CACHE_LIMIT_GB   cache of freed buffers           (default 0.5)
"""
import os
import sys

import mlx.core as mx

GIB = 1024 ** 3
memory_limit = int(float(os.environ.get("MLX_MEMORY_LIMIT_GB", "18")) * GIB)
cache_limit = int(float(os.environ.get("MLX_CACHE_LIMIT_GB", "0.5")) * GIB)

mx.set_memory_limit(memory_limit)
mx.set_cache_limit(cache_limit)


def _limited_wired_limit():
    """Keep resident (wired) memory within our own limit, not the device maximum."""
    recommended = mx.device_info().get("max_recommended_working_set_size")
    if recommended is None:
        return None
    return mx.set_wired_limit(min(memory_limit, recommended))


import mlx_lm.generate
import mlx_lm.server

mlx_lm.server.maybe_set_recommended_wired_limit = _limited_wired_limit
mlx_lm.generate.maybe_set_recommended_wired_limit = _limited_wired_limit

print(f"MLX limits: memory {memory_limit / GIB:.1f} GiB, cache {cache_limit / GIB:.1f} GiB",
      flush=True)
sys.exit(mlx_lm.server.main())
