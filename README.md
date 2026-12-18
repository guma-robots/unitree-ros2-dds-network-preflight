<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-ros2-dds-network-preflight) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-ros2-dds-network-preflight) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-ros2-dds-network-preflight) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**ROS 2 DDS Fleet & Showroom Nav Dev**](https://www.lllrobots.com/studio.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-ros2-dds-network-preflight) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-ros2-dds-network-preflight)
<!-- JIFUBAO_TOP_DESK:END -->

<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_nav_avoidance_v05.webp" alt="Unitree ROS 2 CycloneDDS field network 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-ros2-dds-network-preflight">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_studio_nav_mapping_loop.webp" alt="Robots Studio DDS telemetry pipeline 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-ros2-dds-network-preflight">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-ros2-dds-network-preflight">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-ros2-dds-network-preflight.git &amp;&amp; cd unitree-ros2-dds-network-preflight &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-ros2-dds-network-preflight"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-ros2-dds-network-preflight"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-ros2-dds-network-preflight"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-ros2-dds-network-preflight"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->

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
