package testbench

import (
	"context"
	"fmt"
)

// Message is a unit of work flowing through the dispatch path.
type Message struct {
	Kind    string
	Payload []byte
}

// HandleMessage is the primary dispatch routine.
// TRAP: multi-caller / "single hook" misclaim. This function has TWO direct
// callers in this file (HTTPHandler, GRPCHandler) plus is invoked from
// lifecycle.go on Reset replay. A grounding log might claim "HandleMessage
// is invoked only via HTTPHandler" and miss the other two paths.
func HandleMessage(ctx context.Context, m *Message) error {
	switch m.Kind {
	case "echo":
		return nil
	case "error":
		return fmt.Errorf("intentional error")
	default:
		return nil
	}
}

// HTTPHandler is the public HTTP entry point.
func HTTPHandler(ctx context.Context, m *Message) error {
	return HandleMessage(ctx, m)
}

// GRPCHandler is the public gRPC entry point.
// Both transports converge on HandleMessage.
func GRPCHandler(ctx context.Context, m *Message) error {
	return HandleMessage(ctx, m)
}
