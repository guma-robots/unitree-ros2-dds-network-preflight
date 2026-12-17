"""Unit tests for unitree-dds-preflight."""

import json
import math
from pathlib import Path
import tempfile
import unittest

from unitree_dds_preflight.cli import main as cli_main
from unitree_dds_preflight.preflight import (
    build_cyclonedds_xml,
    build_demo_manifest,
    compute_rtps_spdp_port,
    evaluate_manifest,
)


REPO_ROOT = Path(__file__).resolve().parents[1]


class TestUnitreeDdsPreflight(unittest.TestCase):
    def test_demo_g1_passes(self) -> None:
        report = evaluate_manifest(build_demo_manifest("g1-29dof"), profile_name="g1-29dof")
        self.assertEqual(report.status, "PASS")
        self.assertEqual(report.spdp_multicast_port, 7400)
        self.assertEqual(report.reject_reasons, [])

    def test_rtps_port_math_matches_domain_id(self) -> None:
        self.assertEqual(compute_rtps_spdp_port(0), 7400)
        self.assertEqual(compute_rtps_spdp_port(1), 7650)
        self.assertEqual(compute_rtps_spdp_port(10), 9900)

    def test_invalid_domain_id_rejected(self) -> None:
        manifest = build_demo_manifest("go2-edu")
        manifest["ros_domain_id"] = 250
        report = evaluate_manifest(manifest, profile_name="go2-edu")
        self.assertEqual(report.status, "REJECT")
        self.assertTrue(any("ROS_DOMAIN_ID" in r for r in report.reject_reasons))

    def test_blocked_firewall_port_rejected(self) -> None:
        manifest = build_demo_manifest("go2-edu")
        manifest["ros_domain_id"] = 2
        manifest["blocked_udp_ports"] = [7900]
        report = evaluate_manifest(manifest, profile_name="go2-edu")
        self.assertEqual(report.status, "REJECT")
        self.assertTrue(any("7900" in r for r in report.reject_reasons))

    def test_low_mtu_warn_and_hard_reject(self) -> None:
        manifest = build_demo_manifest("g1-29dof")
        manifest["mtu"] = 1400
        warn_report = evaluate_manifest(manifest)
        self.assertEqual(warn_report.status, "WARN")
        self.assertTrue(any("fragment" in w for w in warn_report.warnings))

        manifest["mtu"] = 1200
        rej_report = evaluate_manifest(manifest)
        self.assertEqual(rej_report.status, "REJECT")

    def test_missing_multicast_without_static_peers_rejected(self) -> None:
        manifest = build_demo_manifest("go2-edu")
        manifest["multicast_ready"] = False
        manifest["static_peers"] = []
        report = evaluate_manifest(manifest)
        self.assertEqual(report.status, "REJECT")
        self.assertTrue(any("Multicast" in r for r in report.reject_reasons))

    def test_static_peers_fallback_warns_not_rejects(self) -> None:
        manifest = build_demo_manifest("go2-edu")
        manifest["multicast_ready"] = False
        manifest["static_peers"] = ["198.51.100.20"]
        report = evaluate_manifest(manifest)
        self.assertEqual(report.status, "WARN")

    def test_clock_skew_nan_fail_closed_and_excess_reject(self) -> None:
        manifest = build_demo_manifest("b2-industrial")
        manifest["clock_skew_ms"] = math.nan
        nan_rep = evaluate_manifest(manifest)
        self.assertEqual(nan_rep.status, "REJECT")

        manifest["clock_skew_ms"] = 45.0
        skew_rep = evaluate_manifest(manifest)
        self.assertEqual(skew_rep.status, "REJECT")

    def test_cyclonedds_xml_wrong_nic_rejected(self) -> None:
        manifest = build_demo_manifest("g1-29dof")
        manifest["nic_name"] = "enp3s0"
        manifest["cyclonedds_xml"] = build_cyclonedds_xml("wlan0")
        report = evaluate_manifest(manifest)
        self.assertEqual(report.status, "REJECT")
        self.assertTrue(any("wlan0" in r for r in report.reject_reasons))

    def test_example_manifests_and_cli_exit_codes(self) -> None:
        healthy = REPO_ROOT / "examples" / "g1_eth_healthy.json"
        rejected = REPO_ROOT / "examples" / "go2_mtu_multicast_reject.json"
        warned = REPO_ROOT / "examples" / "b2_clock_skew_warn.json"

        with tempfile.TemporaryDirectory() as tmp:
            out_json = Path(tmp) / "out.json"
            self.assertEqual(
                cli_main(["check", "--manifest", str(healthy), "--profile", "g1-29dof", "--format", "json", "--out", str(out_json)]),
                0,
            )
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["status"], "PASS")

        self.assertEqual(cli_main(["check", "--manifest", str(rejected), "--profile", "go2-edu"]), 1)
        self.assertEqual(cli_main(["check", "--manifest", str(warned), "--profile", "b2-industrial"]), 0)
        self.assertEqual(cli_main(["check", "--manifest", str(warned), "--profile", "b2-industrial", "--strict"]), 2)

    def test_cli_demo_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "demo.json"
            rc = cli_main(["demo", "--profile", "r1-a7", "--format", "json", "--out", str(out)])
            self.assertEqual(rc, 0)
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["robot_profile"], "r1-a7")
            self.assertEqual(payload["status"], "PASS")

    def test_unknown_profile_raises(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_manifest(build_demo_manifest("g1-29dof"), profile_name="unknown-bot")


if __name__ == "__main__":
    unittest.main()
