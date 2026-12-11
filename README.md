# A CBOM a small company can actually finish

By Jiahui Miao, Founder, VERTCITY LLC. December 2026.

Every post-quantum migration plan starts with the same sentence: first,
inventory your cryptography. Almost none of them say when the inventory
is done.

That gap matters more than it looks. NIST IR 8547 deprecates
quantum-vulnerable public-key algorithms after 2030 and disallows them
after 2035. NSA's CNSA 2.0 makes January 1, 2027 the point at which new
purchases for national security systems are expected to comply. Federal
agencies have dated obligations, and a cryptographic bill of materials —
a CBOM — is becoming the deliverable those obligations are checked
against. If "complete inventory" means whatever the vendor who sold the
scanner says it means, the checking is theatre.

This package is a small, working answer: a sample CBOM for a fictional
six-person company, five criteria for calling an inventory complete, and
two short scripts that check the parts a machine can check. I built it
after doing the inventory for my own company, where the hard part was
never choosing ML-KEM parameters. It was finding the rows nobody had
written down.

## The five criteria

An inventory is complete when all five hold. Not when the spreadsheet
feels long.

**1. Six fields on every asset.** Surface, evidence, verification
status, quantum exposure, next action, action date. The evidence field
says how you know — a handshake capture, a configuration file, a
contract. The date is not optional. An undated row is a wish.

**2. What you cannot measure is named, never blank.** Every real company
has cryptography it cannot inspect: a payment provider's internals, a
platform's key management. Those rows stay in the inventory with
`unverifiable-internal` or `unverifiable-edge` written on them, and a
next action that is usually "ask the provider, in writing." A blank
reads as "nothing there." There is always something there.

**3. Historical signatures get their own rows.** Retired keys still
vouch for old installers, old documents, old releases. A future forgery
of a 2021 signature will be indistinguishable from the original, and
the time to re-sign or timestamp the archive is while the old signatures
still mean something. Inventories built by scanning live systems miss
this class entirely, because nothing is running.

**4. Provider-sovereign surfaces get their own rows.** Cloud storage
under provider-held keys, a hosted identity provider, a CDN terminating
your TLS. You chose the service; you do not hold the keys and you cannot
change the algorithms. Mark these `dependency-only` and track the
provider's dates instead of pretending the row is yours to migrate.

**5. A machine checks it, on a schedule.** The document passes the
official CycloneDX schema, and a radar script reads it for missing
fields, unverifiable rows, and dates that have slipped. An inventory
nobody re-reads is a snapshot of the day it was written.

## What is in here

- `sample-cbom.json` — CycloneDX 1.6 CBOM for Acme Widgets Inc., which
  does not exist. Thirteen cryptographic assets across ten operating
  surfaces. Every name, domain, key and date is invented. Three rows are
  the ones inventories usually miss: historical release signatures,
  provider-held cloud storage, and a payment provider whose internal
  cryptography cannot be inspected from outside. One row is deliberately
  overdue, because real inventories have overdue rows and the radar
  should say so.
- `validate_cbom.py` — checks a CBOM against the official CycloneDX 1.6
  JSON schema. The schema is bundled unmodified, and `--fetch-schema`
  downloads it from the CycloneDX repository instead, so you never have
  to take this package's word for what the standard says.
- `pqc_radar.py` — completeness and deadline readings from any CBOM that
  carries the six fields, under any namespace prefix.
- `bom-1.6.schema.json` — the official schema, from
  https://github.com/CycloneDX/specification (also served at
  http://cyclonedx.org/schema/bom-1.6.schema.json). Unmodified, and
  redistributed under the Apache License 2.0 — see `NOTICE` and
  `LICENSE-APACHE-2.0.txt`.
- `VERIFICATION.md` — the actual runs, with output, including a
  deliberately broken copy to show the validator bites.

## Running it

You need Python 3 and one package:

    pip install jsonschema

    python3 validate_cbom.py sample-cbom.json
    python3 pqc_radar.py sample-cbom.json --today 2026-12-11

The sample validates with zero errors. The radar reports 13 assets, 10
surfaces, no missing fields, 2 rows that cannot be measured from inside
the company, 11 quantum-exposed rows, 1 overdue action, and a
completeness score of 92.3. The score punishes missing fields at full
weight and unverifiable rows at half weight, because an honest
"unverifiable" is worth more than a blank. It is a bookkeeping number,
not a security rating: a perfect score on an inventory that forgot the
archives is worth nothing. Criteria first, script second.

To use this on your own company, copy the sample, delete Acme, and write
your rows. Start with the three classes above; the live systems are the
easy part and you already know where they are.

## What this is not

Not a scanner. Nothing here discovers cryptography; discovery tools
exist, several of them good, and this is the document their output
should have to fit into. Not a certification, not an audit, and not
compliance with any federal requirement — the CBOM minimum elements for
federal use are still being written, and when they land, this sample
will need to be checked against them like everything else. Not security
advice for your specific systems.

The six fields are carried as CycloneDX properties because the standard
allows it and the fields are the point. If a future CycloneDX version or
a federal minimum-elements list names these things properly, the
properties should move and this package should follow.

## Why publish it

The binding constraint on post-quantum migration for the next two years
is not mathematics. It is bookkeeping — and bookkeeping improves when
people can compare documents instead of brochures. If you run a small
company, steal the sample. If you write guidance, the five criteria are
there to be adopted, argued with, or replaced by better ones. Corrections
are welcome and will be made in the open.

## Licence

MIT (see `LICENSE`), except `bom-1.6.schema.json`: the official CycloneDX
1.6 schema, bundled unmodified under the Apache License 2.0 (see `NOTICE`
and `LICENSE-APACHE-2.0.txt`).

---

[Jiahui Miao](https://vertciti.com/en/answers/jiahui-miao/) — Participates in 3GPP working on 6G core network standards; founder of vertciti, building N=1 personal AI infrastructure.
