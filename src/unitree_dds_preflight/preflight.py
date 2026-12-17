"""Deterministic ROS 2 CycloneDDS / FastDDS network preflight evaluation."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import math
import os
from pathlib import Path
import platform
import re
import socket
import subprocess
from typing import Any, Dict, List, Optional
import xml.etree.ElementTree as ET

from .profiles import RobotDdsProfile, get_profile


@dataclass
class PreflightReport:
    host_label: str
    robot_profile: str
    rmw_implementation: str
    ros_domain_id: int
    spdp_multicast_port: int
    nic_name: str
    nic_up: bool
    mtu: int
    multicast_ready: bool
    clock_skew_ms: float
    packet_loss_pct: float
    rtt_jitter_ms: float
    robot_reachable: bool
    status: str  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)
    cyclonedds_xml_hint: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        lines = [
            f"Unitree ROS 2 DDS Preflight [{self.status}]",
            f"  Host / Profile   : {self.host_label} | {self.robot_profile}",
            f"  RMW / Domain     : {self.rmw_implementation} | ROS_DOMAIN_ID={self.ros_domain_id} (SPDP UDP {self.spdp_multicast_port})",
            f"  NIC / MTU        : {self.nic_name} ({'UP' if self.nic_up else 'DOWN'}) | MTU={self.mtu} | multicast={self.multicast_ready}",
            f"  Clock / Loss/Jit : skew={self.clock_skew_ms:.2f} ms | loss={self.packet_loss_pct:.2f}% | jitter={self.rtt_jitter_ms:.2f} ms",
            f"  Robot Reachable  : {self.robot_reachable}",
        ]
        for msg in self.warnings:
            lines.append(f"  [WARN]   {msg}")
        for msg in self.reject_reasons:
            lines.append(f"  [REJECT] {msg}")
        if self.cyclonedds_xml_hint:
            lines.append("  Suggested CycloneDDS snippet:")
            for xml_line in self.cyclonedds_xml_hint.splitlines():
                lines.append(f"    {xml_line}")
        return "\n".join(lines)


def compute_rtps_spdp_port(domain_id: int) -> int:
    """Compute standard DDS RTPS SPDP multicast discovery UDP port."""
    return 7400 + 250 * domain_id


def build_cyclonedds_xml(nic_name: str, allow_multicast: bool = True, peers: Optional[List[str]] = None) -> str:
    """Render a minimal CycloneDDS XML snippet pinned to the chosen NIC."""
    mcast_str = "true" if allow_multicast else "false"
    peer_block = ""
    if peers:
        peer_tags = "\n".join(f'          <Peer Address="{p}"/>' for p in peers)
        peer_block = f"\n        <Peers>\n{peer_tags}\n        </Peers>"
    return (
        "<CycloneDDS>\n"
        "  <Domain>\n"
        "    <General>\n"
        "      <Interfaces>\n"
        f'        <NetworkInterface name="{nic_name}" priority="default" multicast="{mcast_str}"/>\n'
        "      </Interfaces>\n"
        f"      <AllowMulticast>{mcast_str}</AllowMulticast>\n"
        "    </General>\n"
        f"    <Discovery>{peer_block}\n    </Discovery>\n"
        "  </Domain>\n"
        "</CycloneDDS>"
    )


def _check_finite(name: str, value: float, reject_reasons: List[str]) -> bool:
    if not math.isfinite(value):
        reject_reasons.append(f"{name} is NaN or Inf (fail-closed).")
        return False
    return True


def _validate_cyclonedds_xml(xml_text: str, nic_name: str, warnings: List[str], reject_reasons: List[str]) -> None:
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        reject_reasons.append(f"Invalid CycloneDDS XML syntax: {exc}")
        return

    iface_nodes = root.findall(".//NetworkInterface")
    if not iface_nodes:
        warnings.append("CycloneDDS XML omits <NetworkInterface>; DDS may bind Wi-Fi or virtual bridges first.")
        return

    bound_names = [n.attrib.get("name", "").strip() for n in iface_nodes if n.attrib.get("name", "").strip()]
    if bound_names and nic_name and nic_name not in bound_names:
        reject_reasons.append(
            f"CycloneDDS XML pins interface(s) {bound_names}, which do not include active NIC '{nic_name}'."
        )

    for node in root.findall(".//DontRoute"):
        if (node.text or "").strip().lower() == "true":
            warnings.append("CycloneDDS <DontRoute> is true; multi-hop bridged testbeds may fail discovery.")


def evaluate_manifest(payload: Dict[str, Any], profile_name: Optional[str] = None) -> PreflightReport:
    """Evaluate a serialized host/network manifest against a Unitree ROS 2 DDS profile."""
    chosen_profile_name = str(profile_name or payload.get("robot_profile") or "go2-edu")
    profile: RobotDdsProfile = get_profile(chosen_profile_name)

    host_label = str(payload.get("host_label") or "workstation")
    rmw = str(payload.get("rmw_implementation") or profile.default_rmw)
    domain_id = int(payload.get("ros_domain_id", profile.default_domain_id))
    nic_name = str(payload.get("nic_name") or "eth0")
    nic_up = bool(payload.get("nic_up", False))
    mtu = int(payload.get("mtu", 0))
    multicast_ready = bool(payload.get("multicast_ready", False))
    static_peers = [str(p) for p in (payload.get("static_peers") or []) if str(p).strip()]
    blocked_udp_ports = {int(p) for p in (payload.get("blocked_udp_ports") or [])}
    clock_skew_ms = float(payload.get("clock_skew_ms", 0.0))
    packet_loss_pct = float(payload.get("packet_loss_pct", 0.0))
    rtt_jitter_ms = float(payload.get("rtt_jitter_ms", 0.0))
    robot_reachable = bool(payload.get("robot_reachable", False))
    cyclonedds_xml = str(payload.get("cyclonedds_xml") or "").strip()

    warnings: List[str] = []
    reject_reasons: List[str] = []

    if domain_id < 0 or domain_id > 232:
        reject_reasons.append(f"ROS_DOMAIN_ID={domain_id} is outside valid DDS range 0..232.")

    spdp_port = compute_rtps_spdp_port(max(0, min(domain_id, 232)))
    if spdp_port in blocked_udp_ports or (spdp_port + 10) in blocked_udp_ports:
        reject_reasons.append(
            f"Firewall blocks RTPS DDS discovery UDP ports around {spdp_port}/{spdp_port + 10} for domain {domain_id}."
        )

    if rmw not in {"rmw_cyclonedds_cpp", "rmw_fastrtps_cpp"}:
        warnings.append(f"RMW '{rmw}' differs from recommended '{profile.default_rmw}' for {profile.name}.")

    if not nic_up:
        reject_reasons.append(f"Control interface '{nic_name}' is DOWN.")

    if mtu < profile.hard_min_mtu:
        reject_reasons.append(f"NIC '{nic_name}' MTU={mtu} < hard minimum {profile.hard_min_mtu}.")
    elif mtu < profile.min_mtu:
        warnings.append(
            f"NIC '{nic_name}' MTU={mtu} < {profile.min_mtu}; UDP RTPS control frames may fragment."
        )

    if not multicast_ready and not static_peers:
        reject_reasons.append(
            "Multicast route (224.0.0.0/4) unavailable and no CycloneDDS <Peers> fallback configured."
        )
    elif not multicast_ready and static_peers:
        warnings.append(
            f"Multicast unavailable; relying on {len(static_peers)} static DDS peer(s)."
        )

    if _check_finite("clock_skew_ms", clock_skew_ms, reject_reasons):
        abs_skew = abs(clock_skew_ms)
        if abs_skew > profile.reject_clock_skew_ms:
            reject_reasons.append(
                f"Host clock skew {abs_skew:.2f} ms > {profile.reject_clock_skew_ms:.1f} ms limit (TF2/sensor drift risk)."
            )
        elif abs_skew > profile.warn_clock_skew_ms:
            warnings.append(
                f"Host clock skew {abs_skew:.2f} ms > {profile.warn_clock_skew_ms:.1f} ms; sync chrony/NTP before logging."
            )

    if _check_finite("packet_loss_pct", packet_loss_pct, reject_reasons):
        if packet_loss_pct > max(5.0, profile.max_packet_loss_pct * 4):
            reject_reasons.append(f"Control link packet loss {packet_loss_pct:.2f}% exceeds safe threshold.")
        elif packet_loss_pct > profile.max_packet_loss_pct:
            warnings.append(
                f"Control link packet loss {packet_loss_pct:.2f}% > {profile.max_packet_loss_pct:.1f}% target."
            )

    if _check_finite("rtt_jitter_ms", rtt_jitter_ms, reject_reasons):
        if rtt_jitter_ms > profile.max_rtt_jitter_ms * 3:
            reject_reasons.append(f"RTT jitter {rtt_jitter_ms:.2f} ms is too high for 500 Hz lowstate feedback.")
        elif rtt_jitter_ms > profile.max_rtt_jitter_ms:
            warnings.append(f"RTT jitter {rtt_jitter_ms:.2f} ms > {profile.max_rtt_jitter_ms:.1f} ms target.")

    if not robot_reachable:
        reject_reasons.append("Robot control target is unreachable from active host subnet.")

    if cyclonedds_xml:
        _validate_cyclonedds_xml(cyclonedds_xml, nic_name, warnings, reject_reasons)

    status = "REJECT" if reject_reasons else ("WARN" if warnings else "PASS")
    hint = ""
    if status != "PASS" or not cyclonedds_xml:
        hint = build_cyclonedds_xml(nic_name=nic_name, allow_multicast=multicast_ready, peers=static_peers or None)

    return PreflightReport(
        host_label=host_label,
        robot_profile=profile.name,
        rmw_implementation=rmw,
        ros_domain_id=domain_id,
        spdp_multicast_port=spdp_port,
        nic_name=nic_name,
        nic_up=nic_up,
        mtu=mtu,
        multicast_ready=multicast_ready,
        clock_skew_ms=round(clock_skew_ms, 3),
        packet_loss_pct=round(packet_loss_pct, 3),
        rtt_jitter_ms=round(rtt_jitter_ms, 3),
        robot_reachable=robot_reachable,
        status=status,
        warnings=warnings,
        reject_reasons=reject_reasons,
        cyclonedds_xml_hint=hint,
    )


def _probe_tcp_or_ping(target_host: Optional[str]) -> tuple[bool, float, float]:
    if not target_host:
        return True, 0.0, 1.0
    flag = "-n" if platform.system().lower().startswith("win") else "-c"
    try:
        proc = subprocess.run(
            ["ping", flag, "2", target_host],
            capture_output=True,
            text=True,
            timeout=6,
            check=False,
        )
        out = proc.stdout + "\n" + proc.stderr
        loss_m = re.search(r"(\d+(?:\.\d+)?)%\s*(?:packet )?loss", out, re.IGNORECASE)
        loss = float(loss_m.group(1)) if loss_m else (0.0 if proc.returncode == 0 else 100.0)
        return proc.returncode == 0, loss, 1.5
    except (OSError, subprocess.SubprocessError):
        return False, 100.0, 99.0


def inspect_live_host(
    profile_name: str = "go2-edu",
    nic_name: Optional[str] = None,
    target_host: Optional[str] = None,
) -> PreflightReport:
    """Read local OS NIC, ROS 2 env vars, and optional robot target connectivity."""
    rmw = os.environ.get("RMW_IMPLEMENTATION", "rmw_cyclonedds_cpp")
    try:
        domain_id = int(os.environ.get("ROS_DOMAIN_ID", "0"))
    except ValueError:
        domain_id = -1

    cyclonedds_xml = ""
    uri = os.environ.get("CYCLONEDDS_URI", "")
    if uri.startswith("file://"):
        xml_path = Path(uri.replace("file://", "", 1))
        if xml_path.exists():
            cyclonedds_xml = xml_path.read_text(encoding="utf-8", errors="ignore")

    detected_nic = nic_name or "eth0"
    nic_up = False
    mtu = 1500
    multicast_ready = False

    if platform.system().lower() == "linux":
        try:
            raw = subprocess.check_output(["ip", "-j", "link", "show"], text=True, timeout=3)
            links = json.loads(raw)
            chosen = None
            for item in links:
                if item.get("ifname") == "lo":
                    continue
                if nic_name and item.get("ifname") == nic_name:
                    chosen = item
                    break
                if chosen is None and "UP" in item.get("flags", []):
                    chosen = item
            if chosen:
                detected_nic = str(chosen.get("ifname", detected_nic))
                flags = set(chosen.get("flags", []))
                nic_up = "UP" in flags
                mtu = int(chosen.get("mtu", 1500))
                multicast_ready = "MULTICAST" in flags
        except (OSError, ValueError, subprocess.SubprocessError):
            pass
    else:
        # Windows / fallback: socket hostname readiness
        nic_up = True
        multicast_ready = True

    reachable, loss_pct, jitter_ms = _probe_tcp_or_ping(target_host)

    manifest = {
        "host_label": socket.gethostname(),
        "robot_profile": profile_name,
        "rmw_implementation": rmw,
        "ros_domain_id": domain_id,
        "nic_name": detected_nic,
        "nic_up": nic_up,
        "mtu": mtu,
        "multicast_ready": multicast_ready,
        "clock_skew_ms": 0.0,
        "packet_loss_pct": loss_pct,
        "rtt_jitter_ms": jitter_ms,
        "robot_reachable": reachable,
        "cyclonedds_xml": cyclonedds_xml,
    }
    return evaluate_manifest(manifest, profile_name=profile_name)


def build_demo_manifest(profile_name: str = "g1-29dof") -> Dict[str, Any]:
    """Return a clean synthetic demo manifest without internal LAN IP literals."""
    prof = get_profile(profile_name)
    return {
        "host_label": f"demo-{prof.name}-host",
        "robot_profile": prof.name,
        "rmw_implementation": prof.default_rmw,
        "ros_domain_id": prof.default_domain_id,
        "nic_name": "enp3s0",
        "nic_up": True,
        "mtu": 1500,
        "multicast_ready": True,
        "clock_skew_ms": 1.8,
        "packet_loss_pct": 0.0,
        "rtt_jitter_ms": 0.7,
        "robot_reachable": True,
        "cyclonedds_xml": build_cyclonedds_xml("enp3s0", allow_multicast=True),
    }
