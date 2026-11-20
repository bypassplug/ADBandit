<p align="center">
  <img src="assets/logo.png" alt="ADBandit" width="600">
</p>

<p align="center">
  ⚠️ <strong>For authorized security testing and educational purposes only.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-5b6cf0?logo=python&logoColor=white&labelColor=2b2b3a" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Shell-Bash-9d4edd?logo=gnubash&logoColor=white&labelColor=2b2b3a" alt="Shell / Bash">
  <img src="https://img.shields.io/badge/Shodan-API-ff9e4f?logo=shodan&logoColor=white&labelColor=2b2b3a" alt="Shodan API">
  <img src="https://img.shields.io/badge/ADB-TCP%2FIP-ff4d8d?labelColor=2b2b3a" alt="ADB over TCP/IP">
  <img src="https://img.shields.io/badge/status-prototype-ff4d8d?labelColor=2b2b3a" alt="Status: prototype">
</p>


## Description

**ADBandit** is a CLI toolkit that pairs **Shodan** discovery with the **Android
Debug Bridge (ADB)** to locate exposed Android devices and remotely administer
them over Wi-Fi. It combines reconnaissance and device control behind one menu:

- **Discovery (Shodan):** queries Shodan to find Android hosts exposing the `adb`
  service over TCP/IP (port 5555).
- **Administration (ADB):** connects over the network and drives the device —
  app install/extraction, file and screen capture, logcat/dumpsys recon, port
  forwarding, and root-gated actions.

<p align="center">
  <img src="assets/menu.png" alt="ADBandit" width="600">
</p>

## Disclaimer

This project is for educational and security research purposes only. It is
intended for use only against devices that you own or for which you have explicit
written authorization to test. It is not affiliated with or endorsed by Google,
Android, or Shodan. Accessing devices without permission may be illegal — use
responsibly and in accordance with applicable terms of service and laws. The
authors accept no liability for misuse or for any damage caused by this tool.