<!-- JIFUBAO_TOP_DESK:START -->
> **Need inspected Unitree hardware, field calibration, or ROS 2 deployment help?**
> - **Pre-Owned 48-Point Inspected Fleet (`JiFuBao`)**: [48-Point Video Inspection Guide](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top8&utm_campaign=unitree_dds_preflight) · Hotline `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
> - **New Unitree Export & Software Demos (`GUMA Robots`)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_top8&utm_campaign=unitree_dds_preflight) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_top8&utm_campaign=unitree_dds_preflight) · [Contact Desk](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top8&utm_campaign=unitree_dds_preflight) · `400-160-6010` · `hi@lllrobots.com`
<!-- JIFUBAO_TOP_DESK:END -->

# unitree-ros2-dds-network-preflight

Zero-dependency Python 3.10+ CLI that checks ROS 2 `CycloneDDS` and `FastDDS` network readiness before plugging into a real Unitree `Go2 EDU`, `G1`, `R1`, or `B2` robot.

[中文文档](README_zh.md) · [Bilingual Preflight Matrix (GitHub Pages)](https://guma-robots.github.io/unitree-ros2-dds-network-preflight/) · [Release v1.0.0](https://github.com/guma-robots/unitree-ros2-dds-network-preflight/releases/tag/v1.0.0)

## Why This Tool Exists

Nine out of ten "Unitree topic silent / lowstate freezes" on Ubuntu laptops trace back to one of five host issues:

1. **Wrong NIC binding**: `CycloneDDS` auto-picks `wlan0` or `docker0` instead of the wired `192.168.123.x` Ethernet port.
2. **MTU mismatch**: USB-Ethernet adapters or VPN tunnels running below `1500` bytes split `500 Hz` RTPS UDP packets.
3. **Missing multicast route or static peers**: Corporate Wi-Fi switches drop `224.0.0.0/4` SPDP discovery when `<Peers>` is empty.
4. **Firewall blocking domain ports**: UFW drops UDP `7400 + 250 * ROS_DOMAIN_ID` (`7400/7410` on domain `0`).
5. **Clock drift**: `chrony` offline causes TF2 transforms and camera-joint timestamps to reject stale messages.

## Quick Start

Run directly with standard Python 3.10+ (`PYTHONPATH=src` or `pip install -e .`):

```bash
# 1. Built-in G1 29-DoF healthy demo
PYTHONPATH=src python3 -m unitree_dds_preflight.cli demo --profile g1-29dof

# 2. Validate saved host manifest (returns 0=PASS/WARN, 1=REJECT, 2=WARN+--strict)
PYTHONPATH=src python3 -m unitree_dds_preflight.cli check \
  --manifest examples/g1_eth_healthy.json --profile g1-29dof

# 3. Catch low MTU, missing multicast & blocked UDP 7400
PYTHONPATH=src python3 -m unitree_dds_preflight.cli check \
  --manifest examples/go2_mtu_multicast_reject.json --profile go2-edu --format json

# 4. Inspect active local Linux/Windows host NIC and ROS 2 env vars
PYTHONPATH=src python3 -m unitree_dds_preflight.cli check --live --profile go2-edu
```

## Robot Profiles

| Profile | Default RMW | Min / Hard MTU | Warn / Reject Clock Skew | Target Loss / Jitter |
| :--- | :--- | :--- | :--- | :--- |
| `go2-edu` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `15 ms` / `50 ms` | `<= 1.0%` / `6.0 ms` |
| `g1-29dof` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `10 ms` / `35 ms` | `<= 0.5%` / `4.0 ms` |
| `g1-23dof` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `10 ms` / `35 ms` | `<= 0.5%` / `4.0 ms` |
| `r1-a7` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `15 ms` / `45 ms` | `<= 1.0%` / `6.0 ms` |
| `b2-industrial` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `10 ms` / `30 ms` | `<= 0.5%` / `4.0 ms` |

When an error or missing XML configuration is found, the CLI prints a ready-to-copy `<CycloneDDS>` snippet bound to your active NIC.

## Running Unit Tests

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

All 12 unit tests run with the Python standard library only (`0` third-party packages). No proprietary `Robots Studio`, `Motion Studio`, or `DAQ Center` internal source code is included in this repository.

## Related Open-Source Tools & Hardware Links

- Dataset quality audit: [guma-robots/unitree-daq-lerobot-dataset-validator](https://github.com/guma-robots/unitree-daq-lerobot-dataset-validator)
- Used 48-pt inspection CLI: [guma-robots/unitree-used-inspection-cli](https://github.com/guma-robots/unitree-used-inspection-cli)
- Curated Unitree index: [guma-robots/awesome-unitree-robotics](https://github.com/guma-robots/awesome-unitree-robotics)
- Browser trajectory & workflow demos: [Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_footer&utm_campaign=unitree_dds_preflight) · [JiFuBao Pre-Owned Market](https://robotandpet.com/en/?utm_source=github&utm_medium=readme_footer&utm_campaign=unitree_dds_preflight)

## License

MIT — see [LICENSE](LICENSE).
