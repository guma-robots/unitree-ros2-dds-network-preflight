"""Robot DDS & network preflight profiles for Unitree platforms."""

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class RobotDdsProfile:
    name: str
    default_rmw: str
    default_domain_id: int
    min_mtu: int
    hard_min_mtu: int
    warn_clock_skew_ms: float
    reject_clock_skew_ms: float
    max_packet_loss_pct: float
    max_rtt_jitter_ms: float
    notes: str


DDS_PROFILES: Dict[str, RobotDdsProfile] = {
    "go2-edu": RobotDdsProfile(
        name="go2-edu",
        default_rmw="rmw_cyclonedds_cpp",
        default_domain_id=0,
        min_mtu=1500,
        hard_min_mtu=1280,
        warn_clock_skew_ms=15.0,
        reject_clock_skew_ms=50.0,
        max_packet_loss_pct=1.0,
        max_rtt_jitter_ms=6.0,
        notes="Unitree Go2 EDU SDK2 / ROS 2 wired Ethernet (192.168.123.x subnet).",
    ),
    "g1-29dof": RobotDdsProfile(
        name="g1-29dof",
        default_rmw="rmw_cyclonedds_cpp",
        default_domain_id=0,
        min_mtu=1500,
        hard_min_mtu=1280,
        warn_clock_skew_ms=10.0,
        reject_clock_skew_ms=35.0,
        max_packet_loss_pct=0.5,
        max_rtt_jitter_ms=4.0,
        notes="Unitree G1 29-DoF humanoid lowstate/highstate control link (500 Hz / 50 Hz).",
    ),
    "g1-23dof": RobotDdsProfile(
        name="g1-23dof",
        default_rmw="rmw_cyclonedds_cpp",
        default_domain_id=0,
        min_mtu=1500,
        hard_min_mtu=1280,
        warn_clock_skew_ms=10.0,
        reject_clock_skew_ms=35.0,
        max_packet_loss_pct=0.5,
        max_rtt_jitter_ms=4.0,
        notes="Unitree G1 23-DoF humanoid wired control link.",
    ),
    "r1-a7": RobotDdsProfile(
        name="r1-a7",
        default_rmw="rmw_cyclonedds_cpp",
        default_domain_id=0,
        min_mtu=1500,
        hard_min_mtu=1280,
        warn_clock_skew_ms=15.0,
        reject_clock_skew_ms=45.0,
        max_packet_loss_pct=1.0,
        max_rtt_jitter_ms=6.0,
        notes="Unitree R1 developer platform ROS 2 CycloneDDS preflight profile.",
    ),
    "b2-industrial": RobotDdsProfile(
        name="b2-industrial",
        default_rmw="rmw_cyclonedds_cpp",
        default_domain_id=0,
        min_mtu=1500,
        hard_min_mtu=1280,
        warn_clock_skew_ms=10.0,
        reject_clock_skew_ms=30.0,
        max_packet_loss_pct=0.5,
        max_rtt_jitter_ms=4.0,
        notes="Unitree B2 / B2-W industrial inspection quadruped ROS 2 link.",
    ),
}


def get_profile(name: str) -> RobotDdsProfile:
    key = name.strip().lower()
    if key not in DDS_PROFILES:
        valid = ", ".join(sorted(DDS_PROFILES.keys()))
        raise ValueError(f"Unknown robot profile '{name}'. Choose from: {valid}")
    return DDS_PROFILES[key]
