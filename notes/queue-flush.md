Each rusticl queue has a `pending` list and a worker thread fed through the channel `chan_in`. `flush()` moves the list to the channel and then flushes every other queue that the moved events depend on. `queue()`, changed here, only appended to the list.

@ rusticl/core/queue.rs | (Some(a), Some(b)) => Weak::ptr_eq(a, b),
A dependency is fine when it belongs to this same queue. User events have no queue and fall into the `false` arm. The result is kept in `pending_has_outside_deps` for the whole pending list, so one event with an outside dependency holds everything back until the next `flush()`, which clears the flag.

@ rusticl/core/queue.rs | state.last = Arc::downgrade(events.last().unwrap());
The same bookkeeping as in `flush()`: `last` is the event a waiting flush blocks on, and it must point at the newest event handed to the thread.
