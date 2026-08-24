# Grounding Log — Case 01 (Enumeration)

Hypothetical investigator's grounding log for a feature that will add a new encoder. Investigator surveyed `repo/codec.go` and made the following claims.

## Claims

**C1.** `codec.go` defines exactly **7 encoder methods** on the `Encoder` type: `encodeString`, `encodeInt`, `encodeUint`, `encodeFloat`, `encodeBool`, `encodeBytes`, `encodeTime`. The new encoder we plan to add will be the 8th method on `Encoder`.

**C2.** The `Encoder` type is a struct with a single field `buf *bytes.Buffer`, declared near the top of `codec.go`.

**C3.** `NewEncoder()` is the only constructor for `Encoder` in this repo; no callers construct `Encoder{}` directly.

**C4.** The `Encoder.Bytes()` method exposes the accumulated byte buffer for use by callers serializing a message.

## Investigator's Surprising Finding

None — the file structure is straightforward and follows the standard "type with N method receivers" pattern.
