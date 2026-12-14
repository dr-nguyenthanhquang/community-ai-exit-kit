"""Command-line interface. Run from the repository root: python -m caiek."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import KitError, build, canonical, recover, verify
from .output import checked_output, write_new_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="CAIEK synthetic recovery demonstrator")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("build", help="create a new portable bundle")
    create.add_argument("--input", type=Path, required=True)
    create.add_argument("--out", type=Path, required=True)
    for name in ("verify", "recover"):
        cmd = sub.add_parser(name, help=f"{name} a bundle using a trusted digest pin")
        cmd.add_argument("--bundle", type=Path, required=True)
        cmd.add_argument("--expected-manifest-sha256", required=True)
        if name == "recover":
            cmd.add_argument("--as-of", required=True, help="explicit evaluation date YYYY-MM-DD")
            cmd.add_argument("--out", type=Path, required=True, help="new JSON report path")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            digest = build(args.input, args.out)
            result = {"status": "BUILT", "manifest_sha256": digest}
        elif args.command == "verify":
            data = verify(args.bundle, args.expected_manifest_sha256)
            result = {"status": "VERIFIED", "dataset_id": data["policy"]["dataset_id"],
                      "manifest_sha256": args.expected_manifest_sha256}
        else:
            target = checked_output(args.bundle, args.out)
            result = recover(args.bundle, args.expected_manifest_sha256, args.as_of)
            write_new_report(target, canonical(result))
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0
    except (KitError, OSError) as exc:
        print(f"CAIEK ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
