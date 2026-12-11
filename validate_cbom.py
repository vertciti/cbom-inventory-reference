#!/usr/bin/env python3
"""Validate a CycloneDX 1.6 CBOM against the official JSON schema.

Usage:
    python3 validate_cbom.py sample-cbom.json
    python3 validate_cbom.py my-cbom.json --schema /path/to/bom-1.6.schema.json
    python3 validate_cbom.py my-cbom.json --fetch-schema

The schema bundled with this package (bom-1.6.schema.json) is the
unmodified official CycloneDX 1.6 schema. The upstream copies live at:

    https://github.com/CycloneDX/specification/blob/master/schema/bom-1.6.schema.json
    http://cyclonedx.org/schema/bom-1.6.schema.json

--fetch-schema downloads the schema from the CycloneDX GitHub repository
instead of using the bundled copy, so you never have to take this
package's word for what the standard says.

Requires the `jsonschema` package:  pip install jsonschema

Exit code 0 means zero errors. Anything else means the document is not
a valid CycloneDX 1.6 BOM, and the first twenty errors are printed.
"""

import argparse
import json
import sys
import urllib.request
from pathlib import Path

SCHEMA_URL = (
    "https://raw.githubusercontent.com/CycloneDX/specification/"
    "master/schema/bom-1.6.schema.json"
)


def load_schema(args):
    if args.fetch_schema:
        with urllib.request.urlopen(SCHEMA_URL, timeout=30) as r:
            return json.loads(r.read().decode("utf-8")), SCHEMA_URL
    path = Path(args.schema) if args.schema else Path(__file__).with_name(
        "bom-1.6.schema.json"
    )
    if not path.exists():
        sys.exit(
            f"schema not found at {path}\n"
            f"Download it from {SCHEMA_URL} or pass --fetch-schema."
        )
    return json.loads(path.read_text()), str(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cbom", help="path to the CBOM JSON file")
    ap.add_argument("--schema", help="path to a CycloneDX schema file")
    ap.add_argument(
        "--fetch-schema",
        action="store_true",
        help="download the official schema from the CycloneDX repository",
    )
    args = ap.parse_args()

    try:
        from jsonschema import Draft7Validator
    except ImportError:
        sys.exit("This script needs the jsonschema package: pip install jsonschema")

    schema, schema_source = load_schema(args)
    cbom = json.loads(Path(args.cbom).read_text())

    errors = sorted(
        Draft7Validator(schema).iter_errors(cbom),
        key=lambda e: list(e.absolute_path),
    )
    print(f"file:   {args.cbom}")
    print(f"schema: {schema_source}")
    print(f"errors: {len(errors)}")
    for e in errors[:20]:
        where = "/".join(str(p) for p in e.absolute_path) or "(root)"
        print(f"  {where}: {e.message[:220]}")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
