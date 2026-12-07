A bo is a GPU buffer object. freedreno maps bos into the CPU write-combined by default: writes are fast, but reads do not go through the CPU cache. `FD_BO_CACHED_COHERENT` asks for an ordinary cached mapping instead.

@ src/gallium/drivers/freedreno/freedreno_resource.c | COND((prsc->target == PIPE_BUFFER) && (prsc->bind & PIPE_BIND_GLOBAL) &&
`COND(c, f)` evaluates to `f` when `c` is true and to 0 otherwise, so each line adds one allocation flag. `PIPE_BIND_GLOBAL` is the bind flag rusticl uses for the buffers it creates, including its printf buffer. Shared and scanout resources are excluded and keep their current flags. The entry above this one already requests the same flag for staging resources that are created with `PIPE_RESOURCE_FLAG_MAP_COHERENT`.
