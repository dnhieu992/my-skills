# Domain: distributed services

Tags: microservices, http, grpc, queue, events, retry, background-job, cron, cache, webhook

## Calls between services
- Timeout on every outbound call? Is it shorter than the caller's own timeout, so errors surface instead of hanging?
- Retries: bounded, with backoff and jitter? Is the operation idempotent so a retry after a timeout doesn't do it twice?
- Client reconnect backoff (gRPC channels, DB pools): after the dependency comes back, how long until calls succeed again?
- Version skew during a rolling deploy: new caller and old callee, and the reverse. Are added fields optional? Removed fields still tolerated?

## Errors across boundaries
- Trace every error from origin to the end user. Is any status rewritten (503 → 401, 429 → 500, timeout → generic)? Does each layer keep a machine-readable reason?
- Does a caller treat "dependency unavailable" as "user not authorized" or "item not found"?

## Boot and lifecycle
- Start order: does this service recover if it starts before its dependencies? How fast?
- Does startup block on a remote call and fail health checks?
- Graceful shutdown: are in-flight requests and jobs finished or safely re-queued?

## Queues, events and jobs
- Delivery is at-least-once: are consumers idempotent? What's the dedup key?
- Ordering: does the logic assume events arrive in order? Across partitions?
- Poison messages: is there a dead-letter queue and an alert, or does one bad message block the queue?
- Cron: can a run overlap the previous one or a manual run? Is there a lock? What if a run is skipped (box down)?
- Backlog: after a day of downtime, does the catch-up overload anything?

## Caches and shared state
- Invalidation: when does a cached value change, and who tells the cache?
- Is state kept in one process's memory when there are several replicas?
- "Last known good" values: how stale may they get, and is that safe for this feature?
