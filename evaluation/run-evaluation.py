#!/usr/bin/env python3
"""Reproduce the poster's evaluation.

Run from the repository root, after `mvn package -q`:
    python3 evaluation/run-evaluation.py
Expected last line: 28/28 tests passed
"""
import collections
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
JAR = os.path.join(ROOT, "target", "sam4c-cli.jar")
EVAL = os.path.join(ROOT, "evaluation")

# Each finding is classified by a fixed part of its warning text (see docs/checks.md).
PAT = [("unauthenticated entry", "is exposed (exposure: external) but no"),
       ("exposed data store", "Data store '"),
       ("unintended exposure", "is declared exposure="),
       ("isolation violated", "Isolation violated:"),
       ("plaintext channel", "requires a protected channel"),
       ("authentication bypass", "Authentication requires access from"),
       ("insufficient replicas", "requirement not satisfied"),
       ("no zone spread", "would take it down"),
       ("contradictory policy", "Isolation requires no path between two sides"),
       ("access without authn", "Authorization grants access to"),
       ("vacuous resolution", "matches no components")]

# Real systems: expected findings per check.
SYSTEMS = {
    "bank-of-anthos":     {"unauthenticated entry": 1, "plaintext channel": 3, "insufficient replicas": 1},
    "hotel-reservation":  {"unauthenticated entry": 1, "insufficient replicas": 4},
    "online-boutique":    {"unauthenticated entry": 1, "plaintext channel": 1, "insufficient replicas": 2},
    "opentelemetry-demo": {"unauthenticated entry": 1, "plaintext channel": 1, "insufficient replicas": 3},
    "social-network":     {"unauthenticated entry": 2, "isolation violated": 1, "insufficient replicas": 12},
    "sock-shop":          {"unauthenticated entry": 1, "isolation violated": 1, "plaintext channel": 1, "insufficient replicas": 5},
    "teastore":           {"unauthenticated entry": 1, "authentication bypass": 1, "insufficient replicas": 1},
}

# Pairs: the vulnerable version raises exactly these checks, the fixed one raises nothing.
PAIRS = {
    "c1-availability": {"insufficient replicas", "no zone spread"},
    "c2-isolation": {"isolation violated"},
    "c3-missing-auth": {"unauthenticated entry"},
    "c4-exposed-data": {"unauthenticated entry", "exposed data store"},
    "c5-accidental": {"unintended exposure"},
    "c6-authz-noauthn": {"access without authn"},
    "c7-contradiction-iso-conf": {"contradictory policy"},
    "c8-multihop-mediator": {"isolation violated"},
    "c9-token-at-target": {"authentication bypass"},
    "c10-plaintext": {"plaintext channel"},
    "c11-weakhop-chain": {"isolation violated", "unauthenticated entry"},
    "c12-vacuous-resolution": {"vacuous resolution"},
}


def run(arch, rules):
    out = subprocess.run(["java", "-jar", JAR, "--validate", arch, rules],
                         capture_output=True, text=True, cwd=ROOT).stdout
    warns = [l.strip()[2:] for l in out.splitlines() if l.startswith("  !")]
    counts = collections.Counter()
    for w in warns:
        for name, pattern in PAT:
            if pattern in w:
                counts[name] += 1
                break
    return ("Conformance OK" in out), warns, counts


failed = 0
total = 0


def check(ok, label):
    global failed, total
    total += 1
    failed += 0 if ok else 1
    print(("PASS  " if ok else "FAIL  ") + label)


if not os.path.exists(JAR):
    sys.exit("target/sam4c-cli.jar not found: run `mvn package -q` first")

print("== 7 real systems")
findings = 0
for system, expected in SYSTEMS.items():
    base = os.path.join(EVAL, "systems", system)
    ok, warns, counts = run(base + ".arch.yaml", base + ".secdsl")
    findings += len(warns)
    check(ok, f"{system}: conformance")
    check(dict(counts) == expected and sum(expected.values()) == len(warns),
          f"{system}: {len(warns)} findings {dict(counts)}")
check(findings == 45, f"total findings = {findings} (expected 45)")

print("== 12 vulnerable/fixed pairs")
covered = set()
for pair, wanted in PAIRS.items():
    base = os.path.join(EVAL, "pairs", pair)
    ok_v, _, counts_v = run(base + "/vuln.arch.yaml", base + "/vuln.secdsl")
    ok_f, warns_f, _ = run(base + "/fixed.arch.yaml", base + "/fixed.secdsl")
    check(ok_v and ok_f and set(counts_v) == wanted and not warns_f,
          f"{pair}: vulnerable {sorted(counts_v)} / fixed {len(warns_f)} findings")
    covered |= set(counts_v)
check(len(covered) == 11, f"checks exercised by the pairs: {len(covered)}/11")

print(f"\n{total - failed}/{total} tests passed")
sys.exit(1 if failed else 0)
