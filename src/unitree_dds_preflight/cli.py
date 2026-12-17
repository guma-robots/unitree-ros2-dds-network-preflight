"""Command-line interface for unitree-dds-preflight."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .preflight import build_demo_manifest, evaluate_manifest, inspect_live_host
from .profiles import DDS_PROFILES


def _emit_report(report_obj, fmt: str, out_path: Optional[str]) -> None:
    rendered = json.dumps(report_obj.to_dict(), indent=2) if fmt == "json" else report_obj.to_text()
    if out_path:
        Path(out_path).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-dds-preflight",
        description="Zero-dependency ROS 2 CycloneDDS/FastDDS preflight check for Unitree hardware.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    profiles = sorted(DDS_PROFILES.keys())

    p_check = sub.add_parser("check", help="Evaluate a saved manifest JSON or inspect the live local host.")
    p_check.add_argument("--manifest", help="Path to a JSON network manifest to validate.")
    p_check.add_argument("--live", action="store_true", help="Inspect active local host NIC and ROS 2 env.")
    p_check.add_argument("--profile", choices=profiles, default="go2-edu")
    p_check.add_argument("--nic", help="Override NIC name during --live inspection.")
    p_check.add_argument("--target", help="Optional target host/IP to ping during --live inspection.")
    p_check.add_argument("--strict", action="store_true", help="Return exit code 2 on WARN status.")
    p_check.add_argument("--format", choices=["text", "json"], default="text")
    p_check.add_argument("--out", help="Write report output to a file path.")

    p_demo = sub.add_parser("demo", help="Run a built-in healthy synthetic preflight demo.")
    p_demo.add_argument("--profile", choices=profiles, default="g1-29dof")
    p_demo.add_argument("--format", choices=["text", "json"], default="text")
    p_demo.add_argument("--out", help="Write demo output to a file path.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "demo":
        report = evaluate_manifest(build_demo_manifest(args.profile), profile_name=args.profile)
        _emit_report(report, args.format, args.out)
        return 0

    if args.manifest:
        payload = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
        report = evaluate_manifest(payload, profile_name=args.profile)
    elif args.live:
        report = inspect_live_host(profile_name=args.profile, nic_name=args.nic, target_host=args.target)
    else:
        parser.error("check requires either --manifest <path> or --live")
        return 2

    _emit_report(report, args.format, args.out)
    if report.status == "REJECT":
        return 1
    if report.status == "WARN" and args.strict:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
