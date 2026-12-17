<!-- JIFUBAO_TOP_DESK:START -->
> **宇树真机联调、二手 48 项验机或机器人采购对接**：
> - **机复宝二手交易与验机**：[48 项视频验机标准](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_dds_preflight) · 热线 `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
> - **鼓马机器人新机出口与演示**：[Robots Studio 演示](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_dds_preflight) · [DAQ Center 演示](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_dds_preflight) · `400-160-6010` · `hi@lllrobots.com`
<!-- JIFUBAO_TOP_DESK:END -->

# unitree-ros2-dds-network-preflight（宇树 ROS 2 DDS 实机网络预检 CLI）

零第三方依赖的 Python 3.10+ 命令行工具，用于在接通宇树 `Go2 EDU`、`G1`、`R1`、`B2` 真机之前，一次核对 `CycloneDDS` / `FastDDS` 网卡绑定、MTU、组播路由、UDP 发现端口和时钟漂移。

[English README](README.md) · [中英双语阈值文档 (GitHub Pages)](https://guma-robots.github.io/unitree-ros2-dds-network-preflight/)

## 它解决哪 5 类真机联调故障

实机连不上 `/lowstate` 或话题时断时续，绝大多数都出在下面五个配置细节：

1. **网卡绑歪**：没写 `CycloneDDS` 网卡白名单，ROS 2 默认抢到 `wlan0` 或 `docker0`，而不是 `192.168.123.x` 有线口。
2. **MTU 不足 1500**：扩展坞或虚拟网卡把 MTU 压到 `1280` 以下，500 Hz 控制帧在 UDP 层被拆包丢弃。
3. **组播没通也没配静态 Peer**：园区或高校交换机禁了 `224.0.0.0/4`，XML 里又没写 `<Peers>`。
4. **防火墙拦了域端口**：`ufw` 或主机防火墙误封 `7400 + 250 * ROS_DOMAIN_ID` 对应的发现端口。
5. **主机时钟漂移**：`chrony` 离线几十毫秒，导致 TF2 坐标变换和多传感器对齐直接丢帧。

## 快速上手

```bash
# 1. 运行内置 G1 29-DoF 正常样例
PYTHONPATH=src python3 -m unitree_dds_preflight.cli demo --profile g1-29dof

# 2. 校验本地导出的网络配置清单（返回 0=通过/警告，1=拦截，2=--strict 下警告）
PYTHONPATH=src python3 -m unitree_dds_preflight.cli check \
  --manifest examples/g1_eth_healthy.json --profile g1-29dof

# 3. 拦截低 MTU + 缺组播 + 7400 端口被封故障样例
PYTHONPATH=src python3 -m unitree_dds_preflight.cli check \
  --manifest examples/go2_mtu_multicast_reject.json --profile go2-edu --format json

# 4. 直接探测本机活动网卡与 ROS 2 环境变量
PYTHONPATH=src python3 -m unitree_dds_preflight.cli check --live --profile go2-edu
```

## 机型门限表

| 机型配置 | 默认中间件 | 建议 / 底线 MTU | 时钟漂移警告 / 拦截 | 丢包率 / 抖动上限 |
| :--- | :--- | :--- | :--- | :--- |
| `go2-edu` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `15 ms` / `50 ms` | `<= 1.0%` / `6.0 ms` |
| `g1-29dof` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `10 ms` / `35 ms` | `<= 0.5%` / `4.0 ms` |
| `g1-23dof` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `10 ms` / `35 ms` | `<= 0.5%` / `4.0 ms` |
| `r1-a7` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `15 ms` / `45 ms` | `<= 1.0%` / `6.0 ms` |
| `b2-industrial` | `rmw_cyclonedds_cpp` | `1500` / `1280` | `10 ms` / `30 ms` | `<= 0.5%` / `4.0 ms` |

检测到异常或缺少 XML 绑定时，工具会自动生成一段可直接复制使用的 `<CycloneDDS>` 网卡绑定配置片段。

## 运行单元测试

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

全部 12 项单元测试只依赖 Python 标准库，不包含任何 `Robots Studio`、`Motion Studio` 或 `DAQ Center` 专有内部源码。开源协议为 MIT。
