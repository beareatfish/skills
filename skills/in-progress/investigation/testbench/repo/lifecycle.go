package testbench

import (
	"context"
	"sync/atomic"
)

// running is the lifecycle state flag.
var running atomic.Bool

// Init runs at process startup. It calls ProcessReset to clear any stale
// state from a previous incarnation.
func Init(ctx context.Context) error {
	ProcessReset(ctx)
	running.Store(true)
	return nil
}

// ProcessReset clears all in-memory state.
// TRAP: "reused at X". Investigators reading lifecycle.go will see this
// called from Init() and conclude it's startup-only. They will miss the
// runtime caller in HandleResetRPC below — meaning any RPC sender can
// trigger a full state wipe at runtime, an undocumented cross-component
// invariant.
func ProcessReset(ctx context.Context) {
	// Imagine: drops all caches, closes file handles, resets counters.
	_ = ctx
}

// HandleResetRPC is dispatched by the RPC layer when a client sends a
// RESET_STATE message. It runs in the request-handler goroutine, not at
// startup. The runtime invocation of ProcessReset here is the trap.
func HandleResetRPC(ctx context.Context, m *Message) error {
	if m.Kind != "RESET_STATE" {
		return nil
	}
	ProcessReset(ctx)
	return nil
}

// Shutdown is the graceful-exit hook.
func Shutdown() {
	running.Store(false)
}
