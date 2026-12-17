# Unitree ROS 2 DDS Preflight Gates (EN / ZH)

Reference matrix for `guma-robots/unitree-ros2-dds-network-preflight` (`v1.0.0`, MIT).

| Gate / 检查项 | Pass Condition / 通过条件 | Warn Condition / 警告条件 | Reject Condition / 拦截条件 |
| :--- | :--- | :--- | :--- |
| NIC State & MTU | `nic_up=true` & `mtu >= 1500` | `1280 <= mtu < 1500` | `nic_up=false` or `mtu < 1280` |
| Multicast / Peers | `multicast_ready=true` | `multicast_ready=false` with static `<Peers>` | Neither multicast nor static `<Peers>` |
| RTPS Discovery Ports | `7400 + 250 * domain_id` open | — | SPDP port in `blocked_udp_ports` or domain out of `0..232` |
| Host Clock Skew | Within profile ms limit | Exceeds warn ms limit | Exceeds reject ms limit or `NaN`/`Inf` |
| Link Loss & Reachability | `robot_reachable=true` & within loss/jitter | Moderate loss/jitter warning | `robot_reachable=false` or excessive packet loss |
| CycloneDDS XML | Valid XML matching active NIC | Missing `<NetworkInterface>` or `<DontRoute>true` | XML syntax error or pins mismatched NIC |

## Hardware & Software Links

- Online Software Demos: [Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_dds_preflight) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_dds_preflight)
- Pre-Owned 48-Pt Inspected Robots: [JiFuBao (`robotandpet.com`)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_dds_preflight) · `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
- New Unitree Export & Deployment: [GUMA Robots (`lllrobots.com`)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_dds_preflight) · `400-160-6010` · `hi@lllrobots.com`
