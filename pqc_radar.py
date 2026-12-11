#!/usr/bin/env python3
"""Completeness and deadline readings from a CycloneDX CBOM.

Usage:
    python3 pqc_radar.py sample-cbom.json
    python3 pqc_radar.py my-cbom.json --window 90
    python3 pqc_radar.py my-cbom.json --today 2027-01-01

The radar reads six properties on every cryptographic asset. Property
names may carry any namespace prefix (pqc:surface, acme:pqc:surface);
only the last segment is matched:

    surface             where the cryptography lives, in operating terms
    evidence            how you know: a capture, a config, a contract
    verificationStatus  measured / measured-policy / measured-partial /
                        documented / dependency-only /
                        unverifiable-internal / unverifiable-edge
    quantumExposure     what a cryptanalytically relevant quantum
                        computer, or recorded traffic, does to it
    nextAction          the next concrete step, even if the step is
                        "ask the provider in writing"
    actionDate          ISO date for that step. No date, no inventory.

Rows that cannot be measured are not failures. Rows left blank are.
The completeness score therefore punishes missing fields at full
weight and unverifiable or dependency-only rows at half weight:

    score = 100 * (1 - missing/assets) * (1 - unverifiable/assets/2)

It is a bookkeeping number, not a security rating. A score of 100 on
an inventory that forgot the archives is worth nothing, which is why
the README's completion criteria come first and this script second.
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

REQUIRED = {
    "surface",
    "evidence",
    "verificationStatus",
    "quantumExposure",
    "nextAction",
    "actionDate",
}
EXPOSURE_WORDS = ("shor", "classical", "weak", "downgrade", "harvest")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cbom", help="path to the CBOM JSON file")
    ap.add_argument("--window", type=int, default=30,
                    help="days ahead to count as due soon (default 30)")
    ap.add_argument("--today", help="ISO date to read from (default: today)")
    args = ap.parse_args()

    today = date.fromisoformat(args.today) if args.today else date.today()
    bom = json.loads(Path(args.cbom).read_text())
    components = [
        c for c in bom.get("components", [])
        if c.get("type") == "cryptographic-asset"
    ] or bom.get("components", [])
    if not components:
        sys.exit("no components found; is this a CycloneDX BOM?")

    rows = []
    for c in components:
        fields = {
            p["name"].split(":")[-1]: p.get("value", "")
            for p in c.get("properties", [])
        }
        rows.append((c.get("bom-ref", c.get("name", "?")), fields))

    missing = [(r, sorted(REQUIRED - set(d))) for r, d in rows
               if REQUIRED - set(d)]
    unverifiable = [
        r for r, d in rows
        if d.get("verificationStatus", "").startswith("unverifiable")
        or d.get("verificationStatus") == "dependency-only"
    ]
    exposed = [
        r for r, d in rows
        if any(w in d.get("quantumExposure", "").lower() for w in EXPOSURE_WORDS)
    ]

    dated = []
    undated = []
    for r, d in rows:
        try:
            dated.append((r, date.fromisoformat(d["actionDate"])))
        except (KeyError, ValueError):
            undated.append(r)
    overdue = [(r, d) for r, d in dated if d < today]
    due_soon = [(r, d) for r, d in dated
                if today <= d and (d - today).days <= args.window]
    surfaces = sorted({d["surface"] for _, d in rows if d.get("surface")})

    n = len(rows)
    score = round(100 * (1 - len(missing) / n) * (1 - len(unverifiable) / n / 2), 1)

    print(f"as of {today.isoformat()}, window {args.window} days")
    print(
        f"assets={n} surfaces={len(surfaces)} missing_fields={len(missing)} "
        f"unverifiable_or_dependency={len(unverifiable)} "
        f"quantum_exposed={len(exposed)} due_within_{args.window}d={len(due_soon)} "
        f"overdue={len(overdue)} undated={len(undated)}"
    )
    print(f"surfaces: {', '.join(surfaces)}")
    if missing:
        print("missing: " + "; ".join(f"{r} ({', '.join(f)})" for r, f in missing))
    if unverifiable:
        print(f"unverifiable or dependency-only: {', '.join(unverifiable)}")
    if overdue:
        print("overdue: " + ", ".join(f"{r}@{d.isoformat()}" for r, d in overdue))
    if due_soon:
        print(f"due within {args.window}d: "
              + ", ".join(f"{r}@{d.isoformat()}" for r, d in due_soon))
    print(f"completeness_score={score}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
