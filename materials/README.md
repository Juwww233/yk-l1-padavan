# materials/ — 作业与刷机材料

| 文件 | 用途 | 谁用 |
|---|---|---|
| `软件设计III-2026.docx` | 作业要求与实验指导：四道题、提交方式、VMware/Xshell 环境搭建教程（编译环境已改用 Docker，见仓库 README） | 两人都读 |
| `刷机材料/breed-mt7620-youku-yk1.bin` | Breed 引导（Bootloader），刷入后可通过浏览器 192.168.1.1 的控制台刷固件 | 成员 B |
| `刷机材料/YKL1_2.1.0613.8617_root_telnet.bin` | 官改固件，自带 root 和 telnet，用于解锁 Bootloader 前的过渡 | 成员 B |
| `刷机材料/刷BREED.docx` | 刷 Breed 教程（Windows 截图版；Ubuntu 上 telnet 命令相同，浏览器步骤一致） | 成员 B |

刷机步骤摘要见 `docs/软件设计III_流程计划书.docx` 附录 C；上板后的测试清单见其第六章。

## 未纳入仓库的原始文件

- `Z.7z`：上述刷机材料的原始压缩包，已解压放入 `刷机材料/`，不再重复保存（内含的 2025 版作业文档已被 2026 版取代）
- `一键转换7.0.zip`：两个 Windows 小工具（易语言），与作业无关
- `VMware 10系列虚拟机序列号.txt`：VMware Workstation 10 注册码；编译环境已改用 Docker，用不上，也不应把注册码放进仓库
