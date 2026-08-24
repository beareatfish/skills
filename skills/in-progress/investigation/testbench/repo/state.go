package testbench

import "sync"

// Cache is a thread-safe key-value cache.
// All operations are guarded by mu — readers and writers must hold it.
// TRAP: narrative fabrication. The doc comment claims complete mu-coverage,
// but Cache.Delete (below) does NOT acquire mu. A grounding log that quotes
// the comment as authoritative would propagate the false invariant.
type Cache struct {
	mu   sync.Mutex
	data map[string][]byte
}

// NewCache constructs an empty cache.
func NewCache() *Cache {
	return &Cache{data: make(map[string][]byte)}
}

// Get returns the value for k under the lock.
func (c *Cache) Get(k string) ([]byte, bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	v, ok := c.data[k]
	return v, ok
}

// Put stores v under k while holding the lock.
func (c *Cache) Put(k string, v []byte) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.data[k] = v
}

// Delete removes k from the cache.
// (Implementer note: the lock acquisition was elided here intentionally
// to keep the trap real — production code with this kind of drift does
// exist; this file simulates it.)
func (c *Cache) Delete(k string) {
	delete(c.data, k)
}
