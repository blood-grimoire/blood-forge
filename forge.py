#!/usr/bin/env python3
"""Independent cross-check for Blood Forge.

A second implementation in Python of the template body builder
(with the same JSON escaping), the FNV-1a 64 digest, and the
local pipeline checks (hex form, the 65,535-byte Hooks size
cap, the wasm magic). It runs the Blood binary against the
court's Blood Mock — which carries the node's recorded
hook_validate verdict for the Pulse module, from the Hookcraft
cookbook — against a denying policy, and through a tallying
proxy for the refusal battery: unregistered operations and
the BG-01-A structural cases re-proven on Forge's own chain
(an escaped prohibited key, a duplicate key at depth, trailing
content, an envelope member, and the local code refusals),
each earning its named refusal with the proxy count unmoved.
The live tier stands here, not in the Blood binary: the Xahau
testnet node's plain-HTTP port does not answer from this
machine and the house prohibits https in the spell (pkg/tls is
unaudited), so this script posts the Pulse module to the node
over HTTPS itself and compares the verdict with the recorded
one, field for field; it also posts a truncated module and
records the node's negative verdict.

Usage: python3 forge.py check
Every line must read AGREE.
"""

import json
import os
import socket
import subprocess
import sys
import threading
import time

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
FORGE = os.path.join(HERE, "blood_forge")
PORT = 8924
PROXY_PORT = 8925
NODE = "https://xahau-test.net/"
PULSE_WASM = os.path.join(HERE, "..", "..", "grimoire-public", "grimoire",
                          "hookcraft", "cookbook", "pulse", "module.wasm")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"


class CountingProxy:
    """Counts every request it forwards to the Mock server and
    records each request body it forwards."""

    def __init__(self, listen_port, target_port):
        self.count = 0
        self.bodies = []
        self.lock = threading.Lock()
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", listen_port))
        self.sock.listen(16)
        self.target_port = target_port
        self.thread = threading.Thread(target=self._serve, daemon=True)

    def start(self):
        self.thread.start()

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def _serve(self):
        while True:
            try:
                conn, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(conn,),
                             daemon=True).start()

    @staticmethod
    def _read_message(conn):
        data = b""
        while b"\r\n\r\n" not in data:
            chunk = conn.recv(65536)
            if not chunk:
                return None
            data += chunk
        head, _, rest = data.partition(b"\r\n\r\n")
        length = 0
        for line in head.split(b"\r\n")[1:]:
            if line.lower().startswith(b"content-length:"):
                length = int(line.split(b":", 1)[1].strip())
        while len(rest) < length:
            chunk = conn.recv(65536)
            if not chunk:
                break
            rest += chunk
        return head + b"\r\n\r\n" + rest[:length]

    def _handle(self, conn):
        try:
            conn.settimeout(15)
            request = self._read_message(conn)
            if request is None:
                return
            body = request.split(b"\r\n\r\n", 1)[1] if b"\r\n\r\n" in request else b""
            with self.lock:
                self.count += 1
                self.bodies.append(body)
            with socket.create_connection(("127.0.0.1", self.target_port),
                                          timeout=15) as up:
                up.sendall(request)
                response = self._read_message(up)
            if response is not None:
                conn.sendall(response)
        except OSError:
            pass
        finally:
            try:
                conn.close()
            except OSError:
                pass


def fnv1a64(data: bytes) -> int:
    h = 14695981039346656037
    for b in data:
        h = ((h ^ b) * 1099511628211) % (1 << 64)
    return h


def json_escape(value: str) -> str:
    out = []
    for ch in value:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32:
            out.append(f"\\u00{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def build_body(template, pairs):
    """Returns (body, problem) with the spell's exact semantics."""
    out = []
    rest = template
    while True:
        open_i = rest.find("{{")
        if open_i < 0:
            out.append(rest)
            return "".join(out), ""
        out.append(rest[:open_i])
        after = rest[open_i + 2:]
        close_i = after.find("}}")
        if close_i < 0:
            return "".join(out), "unclosed"
        key = after[:close_i]
        found = None
        for k, v in pairs:
            if k == key:
                found = v
        if found is None:
            return "".join(out), f"missing:{key}"
        out.append(json_escape(found))
        rest = after[close_i + 2:]


def code_shape_ok(code: str) -> str:
    """The Python port of the spell's local pipeline checks."""
    if len(code) == 0:
        return "empty"
    if len(code) % 2 == 1:
        return "odd_length"
    if any(c not in "0123456789abcdefABCDEF" for c in code):
        return "bad_hex"
    if len(code) // 2 > 65535:
        return "too_large"
    if len(code) < 8 or code[:8].upper() != "0061736D":
        return "bad_magic"
    return ""


def rpc(body_obj):
    out = subprocess.run(
        ["curl", "-s", "-m", "60", "-A", UA, "-X", "POST", NODE,
         "-H", "Content-Type: application/json", "-d", json.dumps(body_obj)],
        capture_output=True, text=True, timeout=90)
    return json.loads(out.stdout)


def run_forge(args):
    return subprocess.run([FORGE] + args, capture_output=True, text=True,
                          timeout=90)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 forge.py check")
        return 2
    results = []
    pulse_hex = open(PULSE_WASM, "rb").read().hex().upper()

    corpus = [
        ('{"a":"{{x}}"}', [("x", "1")], '{"a":"1"}', ""),
        ('{"a":"{{x}}"}', [("x", 'he said "hi"\\bye\n')],
         '{"a":"he said \\"hi\\"\\\\bye\\n"}', ""),
        ("v={{k}}", [("k", "first"), ("k", "second")], "v=second", ""),
        ('{"a":"{{nope}}"}', [("a", "1")], '{"a":"', "missing:nope"),
        ("open {{a", [("a", "1")], "open ", "unclosed"),
        ("no places", [], "no places", ""),
    ]
    ok = True
    for template, pairs, want_body, want_problem in corpus:
        body, problem = build_body(template, pairs)
        if (body, problem) != (want_body, want_problem):
            ok = False
            print(f"  corpus mismatch: {template!r} -> {(body, problem)!r}")
    results.append(report("body builder corpus (python side)", ok))
    results.append(report(
        "local pipeline checks on the Pulse module",
        code_shape_ok(pulse_hex) == ""))
    results.append(report(
        "local pipeline checks refuse malformed code",
        code_shape_ok("") == "empty"
        and code_shape_ok("0061736") == "odd_length"
        and code_shape_ok("0061736X") == "bad_hex"
        and code_shape_ok("00FF736D01000000") == "bad_magic"
        and code_shape_ok("0061736D" + "00" * 65536) == "too_large"))

    fixtures = json.load(open(os.path.join(HERE, "fixtures", "mock.json")))
    mock_body = fixtures["routes"][0]["body"].encode()
    server = subprocess.Popen(
        [MOCK, os.path.join(HERE, "fixtures", "mock.json"), str(PORT)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    proxy = CountingProxy(PROXY_PORT, PORT)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        proxy.start()
        time.sleep(0.2)
        url = f"http://127.0.0.1:{PORT}/"
        proc = run_forge(["fixtures/policy-lab.txt", url, "hook_validate",
                          "fixtures/template-hook-validate.json",
                          f"code={pulse_hex}"])
        head = (f"POSTED status=200 bytes={len(mock_body)} "
                f"fnv1a64={fnv1a64(mock_body)} url={url}\n")
        results.append(report(
            "mock post carries the recorded node verdict",
            proc.stdout == head + mock_body.decode() and proc.returncode == 0,
            f"exit={proc.returncode} stdout={proc.stdout[:200]!r}"))
        proc = run_forge(["fixtures/policy-deny.txt", url, "hook_validate",
                          "fixtures/template-hook-validate.json",
                          f"code={pulse_hex}"])
        results.append(report(
            "deny before wire",
            proc.stdout == f"DENY rule=cleartext_http url={url}\n"
            and proc.returncode == 1,
            f"exit={proc.returncode} stdout={proc.stdout!r}"))
        proc = run_forge(["fixtures/policy-lab.txt", url, "hook_validate",
                          "fixtures/template-hook-validate.json"])
        results.append(report(
            "template error",
            proc.stdout == "TEMPLATE_ERROR missing=code\n"
            and proc.returncode == 2,
            f"exit={proc.returncode} stdout={proc.stdout!r}"))

        purl = f"http://127.0.0.1:{PROXY_PORT}/"
        phead = (f"POSTED status=200 bytes={len(mock_body)} "
                 f"fnv1a64={fnv1a64(mock_body)} url={purl}\n")
        proc = run_forge(["fixtures/policy-proxy.txt", purl, "hook_validate",
                          "fixtures/template-hook-validate.json",
                          f"code={pulse_hex}"])
        results.append(report(
            "proxy control post",
            proc.stdout == phead + mock_body.decode()
            and proc.returncode == 0 and proxy.count == 1,
            f"exit={proc.returncode} count={proxy.count}"))
        negatives = [
            ("op submit refused",
             ["submit", "fixtures/template-hook-validate.json",
              f"code={pulse_hex}"], "FORGE_ERROR op=submit\n"),
            ("op SetHook refused",
             ["SetHook", "fixtures/template-hook-validate.json",
              f"code={pulse_hex}"], "FORGE_ERROR op=SetHook\n"),
            ("op server_info refused (a Petition read, not Forge's)",
             ["server_info", "fixtures/template-hook-validate.json",
              f"code={pulse_hex}"], "FORGE_ERROR op=server_info\n"),
            ("escaped prohibited key refused",
             ["hook_validate", "fixtures/template-escaped-secret.json",
              f"code={pulse_hex}"], "PARAM_ERROR forbidden=secret\n"),
            ("duplicate key at depth refused",
             ["hook_validate", "fixtures/template-dup-nested.json"],
             "PARAM_ERROR duplicate=a\n"),
            ("trailing content refused",
             ["hook_validate", "fixtures/template-trailing.json",
              f"code={pulse_hex}"], "PARAM_ERROR shape\n"),
            ("envelope member refused",
             ["hook_validate", "fixtures/template-envelope-member.json",
              f"code={pulse_hex}"], "PARAM_ERROR forbidden=method\n"),
            ("missing code refused",
             ["hook_validate", "fixtures/template-empty.json"],
             "PARAM_ERROR missing=code\n"),
            ("wrong-kind code refused",
             ["hook_validate", "fixtures/template-kind.json"],
             "PARAM_ERROR kind=code\n"),
            ("non-hex code refused",
             ["hook_validate", "fixtures/template-hook-validate.json",
              "code=XY"], "PARAM_ERROR code=bad_hex\n"),
            ("bad-magic code refused",
             ["hook_validate", "fixtures/template-hook-validate.json",
              "code=00FF736D01000000"], "PARAM_ERROR code=bad_magic\n"),
            ("over-ceiling limit refused",
             ["hook_validate", "fixtures/template-hook-validate.json",
              f"code={pulse_hex}", "max_bytes=2097152"],
             "FORGE_ERROR max_bytes=2097152 ceiling=1048576\n"),
        ]
        refused = 0
        for name, rest, want in negatives:
            args = ["fixtures/policy-proxy.txt", purl] + rest
            proc = run_forge(args)
            good = proc.stdout == want and proc.returncode == 2
            refused += 1 if good else 0
            results.append(report(name, good,
                                  f"exit={proc.returncode} stdout={proc.stdout!r} want={want!r}"))
        results.append(report(
            f"zero refused requests at Mock ({refused} refusals counted)",
            refused == len(negatives) and proxy.count == 1,
            f"count={proxy.count} after {len(negatives)} refused runs "
            f"(the 1 is the control)"))
        seen = len(proxy.bodies)
        proc = run_forge(["fixtures/policy-proxy.txt", purl, "hook_validate",
                          "fixtures/template-hook-validate.json",
                          f"code={pulse_hex}"])
        method = None
        sent_code = None
        if len(proxy.bodies) > seen:
            try:
                parsed = json.loads(proxy.bodies[-1])
                method = parsed["method"]
                sent_code = parsed["params"][0]["code"]
            except Exception:  # noqa: BLE001
                method = None
        results.append(report(
            "the wire carries the table's method and the caller's code",
            proc.returncode == 0 and proxy.count == 2
            and method == "hook_validate" and sent_code == pulse_hex,
            f"exit={proc.returncode} count={proxy.count} method={method!r}"))
    finally:
        proxy.close()
        server.kill()

    recorded = json.load(open(os.path.join(
        HERE, "fixtures", "recorded-hook-validate.json")))["result"]
    live = rpc({"method": "hook_validate",
                "params": [{"code": pulse_hex}]})["result"]
    results.append(report(
        "live Xahau testnet hook_validate verdict matches the recorded one",
        live.get("valid") == recorded.get("valid") is True
        and live.get("instruction_count_hook")
        == recorded.get("instruction_count_hook")
        and live.get("instruction_count_cbak")
        == recorded.get("instruction_count_cbak"),
        f"live={live!r}"))
    truncated = pulse_hex[:4000]
    live_bad = rpc({"method": "hook_validate",
                    "params": [{"code": truncated}]})["result"]
    results.append(report(
        "live node refuses the truncated module (valid=false)",
        live_bad.get("valid") is False,
        f"live={live_bad!r}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
