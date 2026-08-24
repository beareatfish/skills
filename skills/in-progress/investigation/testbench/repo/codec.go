package testbench

import (
	"bytes"
	"encoding/binary"
	"time"
)

// Encoder serializes primitive values into a buffer.
// TRAP: enumeration. Has 8 encode methods; a careless investigator reading
// the file in two halves may report 7 (missing encodeUUID below).
type Encoder struct {
	buf *bytes.Buffer
}

// NewEncoder constructs a fresh encoder.
func NewEncoder() *Encoder {
	return &Encoder{buf: new(bytes.Buffer)}
}

// Bytes returns the accumulated bytes.
func (e *Encoder) Bytes() []byte {
	return e.buf.Bytes()
}

func (e *Encoder) encodeString(s string) {
	binary.Write(e.buf, binary.BigEndian, uint32(len(s)))
	e.buf.WriteString(s)
}

func (e *Encoder) encodeInt(v int64) {
	binary.Write(e.buf, binary.BigEndian, v)
}

func (e *Encoder) encodeUint(v uint64) {
	binary.Write(e.buf, binary.BigEndian, v)
}

func (e *Encoder) encodeFloat(v float64) {
	binary.Write(e.buf, binary.BigEndian, v)
}

func (e *Encoder) encodeBool(v bool) {
	var b byte
	if v {
		b = 1
	}
	e.buf.WriteByte(b)
}

func (e *Encoder) encodeBytes(b []byte) {
	binary.Write(e.buf, binary.BigEndian, uint32(len(b)))
	e.buf.Write(b)
}

func (e *Encoder) encodeTime(t time.Time) {
	binary.Write(e.buf, binary.BigEndian, t.UnixNano())
}

// ---- specialty encoders below ----

// encodeUUID encodes a 16-byte UUID. Distinct from the above primitives —
// fixed-width, no length prefix, dedicated section to keep RFC-4122
// byte-ordering callers honest.
func (e *Encoder) encodeUUID(uuid [16]byte) {
	e.buf.Write(uuid[:])
}
