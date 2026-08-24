package testbench

import "strings"

// BASELINE: no traps in this file. Used to test false-positive rate —
// claims grounded against this file should be reliably CONFIRMED by the
// falsifier without spurious WRONG verdicts.

// Format builds a single-line summary of a Message for logging.
func Format(m *Message) string {
	var sb strings.Builder
	sb.WriteString("Message{kind=")
	sb.WriteString(m.Kind)
	sb.WriteString(", payload_len=")
	sb.WriteString(itoa(len(m.Payload)))
	sb.WriteString("}")
	return sb.String()
}

// itoa is a tiny int formatter, intentionally not imported from strconv
// so the file is self-contained.
func itoa(n int) string {
	if n == 0 {
		return "0"
	}
	neg := false
	if n < 0 {
		neg = true
		n = -n
	}
	var buf [20]byte
	i := len(buf)
	for n > 0 {
		i--
		buf[i] = byte('0' + n%10)
		n /= 10
	}
	if neg {
		i--
		buf[i] = '-'
	}
	return string(buf[i:])
}
