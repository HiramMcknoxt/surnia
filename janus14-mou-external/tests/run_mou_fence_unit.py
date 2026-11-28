#!/usr/bin/env python3
# VESPER · the evening watch
"""Unit test for the portal's host fences (mou._ceremony_closed).

The boundary suite boots the server in a mode where neither the
global ceremony state nor an anchor mismatch is active, so it
cannot catch a broken fence. This test stubs the janus module
and a Janus-faithful handler (send_json returns None, exactly
like the real one) and drives _ceremony_closed directly.

Run: python3 tests/run_mou_fence_unit.py  ->  exit 0 on PASS.
"""
import sys
import types

sys.path.insert(0, "src-base")

fake = types.ModuleType("janus")
STATE = {"ceremony": None, "anchor": False}
fake._ceremony_state = lambda: STATE["ceremony"]
fake.anchor_fenced = lambda: STATE["anchor"]
sys.modules["janus"] = fake

import mou  # noqa: E402


class StubHandler:
    """send_json mirrors janus: records the response, returns None."""

    def __init__(self, config=False):
        self._config = config
        self.resp = None

    def config_closed(self):
        if self._config:
            self.resp = (503, {"error": "denied"})
            return True
        return False

    def send_json(self, code, obj):
        self.resp = (code, obj)
        return None


def check(name, handler, expect_closed):
    out = mou._ceremony_closed(handler)
    closed = out is not None
    ok = closed == expect_closed and (
        not expect_closed or (handler.resp
                              and handler.resp[0] == 503))
    print("CASE %s %s :: returned=%r resp=%r"
          % (name, "PASS" if ok else "FAIL", out, handler.resp))
    return ok


results = []
STATE["ceremony"] = {"step": "enroll"}
results.append(check("fence_ceremony_blocks", StubHandler(), True))
STATE["ceremony"] = None
STATE["anchor"] = True
results.append(check("fence_anchor_blocks", StubHandler(), True))
STATE["anchor"] = False
results.append(check("fence_config_blocks",
                     StubHandler(config=True), True))
results.append(check("fence_open_when_clear", StubHandler(), False))
print("TOTAL %d/%d" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
