# Verification runs

Run on 2026-12-11, Python 3.12.3, jsonschema 4.10.3, from this
directory. Output pasted as printed.

## 1. The sample against the official CycloneDX 1.6 schema

    $ python3 validate_cbom.py sample-cbom.json --schema bom-1.6.schema.json
    file:   sample-cbom.json
    schema: bom-1.6.schema.json
    errors: 0

Exit code 0.

## 2. The validator bites

A copy of the sample with one asset type changed to `widget`:

    $ python3 validate_cbom.py /tmp/broken-cbom.json --schema bom-1.6.schema.json
    file:   /tmp/broken-cbom.json
    schema: bom-1.6.schema.json
    errors: 1
      components/0/cryptoProperties/assetType: 'widget' is not one of ['algorithm', 'certificate', 'protocol', 'related-crypto-material']

Exit code 1. A validator that has never failed anything has not been
tested.

## 3. Radar, 30-day window

    $ python3 pqc_radar.py sample-cbom.json --today 2026-12-11
    as of 2026-12-11, window 30 days
    assets=13 surfaces=10 missing_fields=0 unverifiable_or_dependency=2 quantum_exposed=11 due_within_30d=1 overdue=1 undated=0
    surfaces: archives, backups, cloud storage, code signing, email, identity, payments, public website, remote access, servers
    unverifiable or dependency-only: cloud-storage-encryption, payment-provider-internal
    overdue: vpn-wireguard@2026-11-30
    due within 30d: mta-sts@2026-12-20
    completeness_score=92.3

## 4. Radar, 90-day window

    $ python3 pqc_radar.py sample-cbom.json --today 2026-12-11 --window 90
    as of 2026-12-11, window 90 days
    assets=13 surfaces=10 missing_fields=0 unverifiable_or_dependency=2 quantum_exposed=11 due_within_90d=5 overdue=1 undated=0
    surfaces: archives, backups, cloud storage, code signing, email, identity, payments, public website, remote access, servers
    unverifiable or dependency-only: cloud-storage-encryption, payment-provider-internal
    overdue: vpn-wireguard@2026-11-30
    due within 90d: tls-website@2027-02-15, mta-sts@2026-12-20, ssh-host-keys@2027-01-31, cloud-storage-encryption@2027-01-15, payment-provider-internal@2027-01-15
    completeness_score=92.3

`--today` is pinned in these runs so the numbers above stay reproducible.
Without it, the radar reads from the current date and the overdue count
grows — which is the point of running it on a schedule.

## 5. Same sample, schema fetched live from the CycloneDX repository

    $ python3 validate_cbom.py sample-cbom.json --fetch-schema
    file:   sample-cbom.json
    schema: https://raw.githubusercontent.com/CycloneDX/specification/master/schema/bom-1.6.schema.json
    errors: 0

The bundled schema and the upstream schema agree on this document.
