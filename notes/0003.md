The autotuner collects per-batch sample counts that the GPU writes into a shared buffer, `fd_autotune_results`. To know which entries are complete, each batch ends with a command that writes an increasing number, the fence, into the same buffer. `process_results()` compares `result->fence` of each pending result with the value in the buffer and stops at the first one that is larger.

@ src/gallium/drivers/freedreno/a6xx/fd6_emit.h | if (CHIP == A6XX) {
`CHIP` is a template parameter, so this is decided at compile time and the a6xx path is unchanged.

@ src/gallium/drivers/freedreno/a6xx/fd6_emit.h | fd_pkt7(cs, CP_EVENT_WRITE7, 4)
Four payload words: the event word, the 64-bit destination address (two words) and the value. `CP_EVENT_WRITE7` is the a7xx+ name of the same opcode that `__event_write()` emits as `CP_EVENT_WRITE`.

@ src/gallium/drivers/freedreno/a6xx/fd6_emit.h | .event = CACHE_FLUSH_TS,
The raw event is named directly. `__event_write()` instead looks the event up in the per-generation table `fd_gpu_events<CHIP>` and takes both the packet length and `write_enabled` from that entry's `needs_seqno`.
