#!/usr/bin/env python3
"""event_log - Append-only event log with time-range queries and compaction."""
import sys, time

class Event:
    def __init__(self, kind, data, ts=None):
        self.kind = kind
        self.data = data
        self.ts = ts or time.monotonic()
        self.seq = 0

class EventLog:
    def __init__(self):
        self.events = []
        self._seq = 0
    def append(self, kind, data, ts=None):
        e = Event(kind, data, ts)
        e.seq = self._seq; self._seq += 1
        self.events.append(e)
        return e
    def query(self, kind=None, since=None, until=None, limit=None):
        results = []
        for e in self.events:
            if kind and e.kind != kind: continue
            if since and e.ts < since: continue
            if until and e.ts > until: continue
            results.append(e)
            if limit and len(results) >= limit: break
        return results
    def count(self, kind=None):
        if kind is None: return len(self.events)
        return sum(1 for e in self.events if e.kind == kind)
    def compact(self, keep_last=100):
        if len(self.events) > keep_last:
            self.events = self.events[-keep_last:]
    def since_seq(self, seq):
        return [e for e in self.events if e.seq >= seq]

def test():
    log = EventLog()
    t0 = time.monotonic()
    log.append("login", {"user": "alice"}, ts=t0)
    log.append("login", {"user": "bob"}, ts=t0 + 1)
    log.append("logout", {"user": "alice"}, ts=t0 + 2)
    log.append("login", {"user": "charlie"}, ts=t0 + 3)
    assert log.count() == 4
    assert log.count("login") == 3
    logins = log.query(kind="login")
    assert len(logins) == 3
    recent = log.query(since=t0 + 1.5)
    assert len(recent) == 2
    limited = log.query(limit=2)
    assert len(limited) == 2
    log.compact(keep_last=2)
    assert len(log.events) == 2
    tail = log.since_seq(2)
    assert all(e.seq >= 2 for e in tail)
    print("event_log: all tests passed")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("Usage: event_log.py --test")
