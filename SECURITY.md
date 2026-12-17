# Security Policy

## Scope

This repository ships a read-only, zero-dependency Python CLI for auditing local host NIC configuration, multicast routing, DDS domain UDP ports, NTP/PTP clock skew, and CycloneDDS XML bindings before connecting to Unitree robots. It contains no proprietary control backends or robot credentials.

## Reporting Issues

Email `opensource@lllrobots.com` or `hi@lllrobots.com` with:
- OS, kernel, and Python version
- Output of `unitree-dds-preflight check --format json` (redacting any private LAN hostnames)
- Expected vs observed status
