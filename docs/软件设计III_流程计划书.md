# 《软件设计III》课程作业流程计划书

YK-L1 路由器 padavan-ng 固件编译与上板验证 · 两人分工版

| 项目 | 内容 |
|---|---|
| **课程作业** | 软件设计III-2026（作业文档：《软件设计III-2026.docx》） |
| **目标硬件** | YK-L1（优酷路由宝，MT7620A，MIPS 架构，32MB 闪存） |
| **成员分工** | 成员 A：环境搭建、工具链与固件编译、内核模块与应用、内核源码注释与流程图<br>成员 B：硬件采购、刷 Breed、刷固件、上板测试与日志回传、PPT 与打包提交 |
| **编制日期** | 2026 年 12 月 14 日 |
| **文档用途** | 两人按阶段推进、按交接物验收；编译环境与源码通过共享 Git 仓库同步，上板与调试在成员 B 本地闭环，互不依赖同一台电脑。 |

说明：文中“成员 A”“成员 B”为角色名，姓名、学号在提交前统一填入；作业要求多人组队时默认第一作者贡献超过 50%，署名顺序以成员 A 在前。

## 一、目标与交付物

### 1.1 作业目标

按照作业文档完成以下四项内容，并在验收时于同型号板子上现场刷机演示：

1. 编译 padavan-ng 固件（含交叉工具链），刷入 YK-L1 并能正常启动。
2. 编写一个内核模块，随系统提交，内容体现在系统日志（`dmesg`）中。
3. 编写一个应用模块，以固件形式随系统提交，运行结果写入指定文件。
4. 在 `kernel/sched/core.c`（进程调度）或 `mm/page_alloc.c`（内存分配）中任选其一，为关键函数添加注释并绘制流程图，用 PPT 讲解。

### 1.2 最终交付物

| 交付内容 | 说明 |
|---|---|
| **固件** `YK-L1_*.trx` | 由 padavan-ng 编译生成，内含自定义内核模块与应用模块，可经 Breed 控制台刷入。 |
| **源码 patch** | `trunk/user/` 下新增的内核模块包、应用包，以及 `trunk/user/Makefile` 与 `.config` 的改动。 |
| **注释版 C 文件** | 选定文件的完整副本，关键函数前有中文注释。 |
| **PPT** | 讲解所选模块的整体流程，配合流程图。 |
| **提交方式** | 打包为 `2026软件3_成员A_成员B_学号.rar`，以普通附件（不用超大附件）发送至 dupengzhen@vip.163.com，邮件正文为空。 |

### 1.3 内部交付物（两人之间交接）

- 共享 Git 仓库（github.com/Juwww233/yk-l1-padavan）：构建脚本、Dockerfile、自定义软件包与配置改动；两人 clone 同一地址构建同一份源码，固件文件名带 commit 号。
- 基线固件 `baseline_*.trx`：未改动任何代码、按官方 `yk_l1_full.config` 编译的固件，用于验证刷机链路。
- 自定义固件 `custom_*.trx`：加入内核模块与应用后的固件。
- 《上板测试清单》与《测试记录表》：上板后逐条执行、逐条记录。
- 构建脚本 `Dockerfile`、`build.sh` 与 SHA256 校验值，保证任何一方都能复现同一版本。

## 二、分工与职责

| 角色 | 主要职责 | 负责阶段 | 所需环境 |
|---|---|---|---|
| **成员 A**<br>**（前期编译）** | Docker 编译环境搭建并固化到共享仓库；交叉工具链与固件编译；首版内核模块与应用开发并集成进固件；内核源码注释与流程图；对成员 B 推送的修复做代码走查。 | 阶段 1、3、5 | Mac + Docker Desktop（ubuntu:18.04 容器） |
| **成员 B**<br>**（上板验证）** | 购买板卡与配件；搭建本地编译环境；刷官改固件、刷 Breed、刷基线与自定义固件；按测试清单验证，失败时本地诊断、修改并重编（AI 辅助），修复推送到共享仓库；制作 PPT、打包并提交。 | 阶段 0（硬件、本地环境）、2、4、6 | Ubuntu + Docker（ubuntu:18.04 容器）+ 浏览器 + telnet 客户端 + 网线 + U 盘 |
| **共同** | 向老师确认截止日期；维护共享仓库（改动先 push 再发固件）；阶段 2 结束后互讲刷机流程；验收前一起过一遍 PPT 与流程图。 | 阶段 0、验收准备 | — |

署名顺序：成员 A 在前。作业文档注明多人组队默认第一作者贡献超过 50%，A 承担环境、编译、模块、应用、注释五项主体工作。

## 三、环境说明

### 3.1 成员 A：编译环境（Docker 代替 VMware）

作业教程使用 VMware + Ubuntu 18.04 + Xshell，目的只是得到一台 Ubuntu 机器。成员 A 使用 Docker 运行 `ubuntu:18.04` 容器，编译结果与虚拟机完全一致；padavan-ng 仓库本身也附带 Dockerfile，两个编译脚本均不依赖 systemd 或 sudo。教程中以下步骤在容器里不需要执行：

| 教程章节 | 内容 | 容器中的处理 |
|---|---|---|
| **第 1～3 节** | 安装 VMware、创建虚拟机、挂载 ISO、安装系统 | 一条 `docker run` 替代 |
| **4.1～4.3** | `sudo passwd root`、修改 sshd、Xshell 连接 | 跳过，`docker exec -it` 直接以 root 进入 |
| **5～8 节** | locale、时区、profile、禁用服务、reboot | 跳过，属于虚拟机日常维护 |
| **第 9 节** | 安装编译依赖 | 保留，写入 Dockerfile |
| **获取源码并编译** | clone、编译工具链、编译固件 | 原样执行 |

- **统一构建入口**：仓库里的 `Dockerfile` + `setup.sh` + `build.sh` 固定上游 commit，双方都从仓库构建，不会出现两边环境或源码不一致。
- 源码放在容器命名卷（如 `padavan-src`）中编译，不要放在 Mac 挂载目录，否则几万个小文件的读写会明显拖慢编译。
- 编完把 `.trx`、日志、脚本拷出容器；`docker rm` 会丢失容器内数据，命名卷不受影响。
- 文档中的 Ubuntu 18.04 镜像链接已失效（中科大返回 403、163 无法访问），容器方式不需要 ISO；若改为虚拟机，可从清华或华为云镜像获取。
- Docker Hub 直连较慢时使用镜像站拉取 `ubuntu:18.04`。

### 3.2 成员 B：本地编译 + 上板环境（现有 Ubuntu 系统）

- **编译环境（一次性）**：安装 Docker，clone 共享仓库，运行 `./build.sh`（首次约 1 小时：拉源码、编工具链、编固件）；之后每轮重编约 20 分钟。
- **刷机环境**：浏览器访问原厂管理页 192.168.11.1 和 Breed 控制台 192.168.1.1。
- telnet 客户端：`sudo apt install telnet`，用于登录路由器执行 `mtd` 命令。
- 网线直连路由器 LAN 口。进入 Breed 前将电脑设为静态 IP（如 192.168.1.2/24），否则打不开 192.168.1.1。
- U 盘（FAT32）一个，用于把 `breed-mt7620-youku-yk1.bin` 拷入路由器。
- Ubuntu 22.04 及以上不要直接在宿主机编译，统一通过仓库里的 Docker 脚本构建；Docker Hub 慢时用镜像站拉基础镜像。

### 3.3 网络与下载

编译过程需要联网：源码仓库在 GitLab，工具链组件和部分二进制包在编译时下载。网络不稳定会导致中途失败，重跑即可；工具链失败后先执行 `./clean_sources.sh` 再重新编译。

### 3.4 共享仓库与版本对应

- 仓库：github.com/Juwww233/yk-l1-padavan（私有）。成员 B 需被添加为协作者后才能 clone；GitHub 访问慢时走代理。
- 仓库放构建脚本、`overlay/` 自定义包、`patches/` 补丁、`config/additions.config`，以及 `materials/`（作业文档、刷机材料）和 `docs/`（计划书、进度）；上游 padavan-ng 由 `setup.sh` 按固定 commit 拉取，不进仓库。
- 进度以 `docs/进度.md` 为准：每次推进后更新状态、日期、问题和待办，两人以此对齐。
- 固件产物命名为 `custom_YK-L1_<commit>.trx`，日志为 `out/build-<commit>.log`，commit 号对应仓库里的源码状态。
- 里程碑固件（基线、验收版）归档到仓库 `firmware/`（单个不到 10 MB），中间迭代版本留在本地 `out/`，不进仓库。
- 最终提交以板上测过的 commit 为准；提交前用 `git log` 核对，提交包里的源码与之一致。

## 四、阶段计划

阶段依赖关系：阶段 0 → 1 → 2 → 3 → 4 → 6 顺序推进；阶段 5 独立于硬件，建议在阶段 1 完成后与阶段 2～4 并行进行。每个阶段以“完成标准”全部满足为结束条件，未满足不进入下一阶段。

### 阶段 0　准备（两人并行）

| 项目 | 内容 |
|---|---|
| **负责人** | 成员 A、成员 B |
| **前置条件** | 无 |
| **预计耗时** | 半天 |
| **产出物** | 共享仓库可 clone；可用的 Docker 编译环境；板卡到手；刷机材料核对完整 |
| **完成标准** | 仓库 `./build.sh setup` 成功拉取固定 commit；板卡原厂系统可进管理页；`刷BREED/` 目录三个文件齐全；截止日期已向老师确认 |

**执行步骤：**

1. **成员 A**：确认 Docker 运行正常（`docker info`），建立共享仓库并推送 `Dockerfile`、`setup.sh`、`build.sh`、`upstream.conf`（结构见附录 A）。
2. **成员 A**：运行 `./build.sh setup`，确认按固定 commit 拉取上游源码且 `trunk/configs/templates/youku/yk_l1_full.config` 存在。
3. **成员 B**：闲鱼或淘宝购买 YK-L1（建议两台，一台备用）；准备网线、U 盘；`sudo apt install telnet`；安装 Docker。
4. **成员 B**：解压 `Z.7z`，核对 `刷BREED/` 下 `breed-mt7620-youku-yk1.bin`、`YKL1_2.1.0613.8617_root_telnet.bin`、`刷BREED.docx`，通读刷机教程。
5. **成员 B**：板卡上电，LAN 口接电脑，浏览器访问 192.168.11.1，确认原厂系统正常。
6. **成员 B**：被添加为仓库协作者后 clone 共享仓库，运行 `./build.sh setup` 确认本地环境能拉取同一 commit。
7. **共同**：作业文档截止日期为 2026-11-30，已过期，立即向老师确认补交或延期安排。

### 阶段 1　基线编译

| 项目 | 内容 |
|---|---|
| **负责人** | 成员 A |
| **前置条件** | 阶段 0 完成 |
| **预计耗时** | 半天（工具链 18～30 分钟、固件约 20 分钟，视机器而定） |
| **产出物** | `baseline_YK-L1_<commit>.trx`、构建日志；共享仓库中可复现的构建脚本 |
| **完成标准** | `out/baseline_YK-L1_<commit>.trx` 生成且小于 32 MB；两步编译耗时已记录；SHA256 已计算；成员 B 在其机器上从仓库 `./build.sh setup` 成功 |

**执行步骤：**

1. `./build.sh`：首次全量构建（构建镜像、拉源码、编工具链 18～30 分钟、编固件约 20 分钟），中途不要中断；工具链失败时删除卷中 `toolchain/out` 后重跑。
2. 基线用 `NAME=baseline ./build.sh` 构建，产物输出为 `out/baseline_YK-L1_<commit>.trx`；此时 `config/additions.config` 保持全部注释、`overlay/` 为空。
3. 计算 SHA256，把 `.trx` 与构建日志放入交接包 `2_固件/`；把仓库地址与 commit 发给成员 B。
4. 通知成员 B clone 仓库并运行 `./build.sh setup`，确认两人拉到同一 commit。

- 基线固件不包含任何自定义代码，它的作用是把“刷机链路是否正常”和“自定义代码是否正确”两个问题分开。

### 阶段 2　基线上板

| 项目 | 内容 |
|---|---|
| **负责人** | 成员 B |
| **前置条件** | 阶段 1 交接包到手；板卡、网线、U 盘就绪 |
| **预计耗时** | 半天 |
| **产出物** | 刷机过程截图、Breed 控制台截图、基线固件启动截图 |
| **完成标准** | 基线固件正常启动；可进入管理页面；可通过 telnet 或 ssh 登录路由器 |

**执行步骤：**

1. 原厂系统下进入“更多设置 → 系统升级 → 手动升级”，选择 `YKL1_2.1.0613.8617_root_telnet.bin` 上传并“立即升级”，期间不断电、不拔网线。
2. 重启完成后按住 RESET 键恢复出厂设置（必须，否则无法 telnet）。
3. 电脑接入路由器 LAN 口，`telnet 192.168.11.1`，用户名/密码尝试 admin/admin 或 root/admin。
4. 把 `breed-mt7620-youku-yk1.bin` 拷入 U 盘并插到路由器；`df -h` 找到 U 盘设备（如 `/dev/sda`），执行 `mount /dev/sda /mnt/`，再 `cp /mnt/breed-mt7620-youku-yk1.bin /root`。
5. 备选方案：U 盘无法挂载时，在电脑上用 HTTP 服务（如 `python3 -m http.server`）共享 breed 文件，路由器执行 `cd /root && wget http://<电脑IP>/breed-mt7620-youku-yk1.bin`（路由器的 wget 不支持 https）。
6. 执行 `mtd unlock Bootloader`，再执行 `mtd -r write breed-mt7620-youku-yk1.bin Bootloader`，路由器自动重启。
7. 断电后按住 RESET 上电，约 5 秒后松开；电脑网线接 LAN 口并设静态 IP 192.168.1.2/24，浏览器访问 192.168.1.1 进入 Breed 控制台。
8. 在 Breed 控制台选择“固件更新”，上传 `baseline_YK-L1_3.4.3.9L-100.trx`，点击“更新”，期间不断电。
9. 重启后检查：管理页面可打开、LAN 口可获取 IP、telnet/ssh 可登录。
10. 把各步骤截图回传成员 A。若失败，记录现象与 Breed 控制台信息，先排查刷机步骤，不要去动自定义固件。

- 此阶段不通过，绝不进入阶段 4。基线能启动，说明刷机流程和编译环境都没问题，之后出问题只查自定义部分。
- 刷机全程不要断电；若条件允许，准备一个 USB 转 TTL 串口线作为救砖手段。

### 阶段 3　内核模块与应用

| 项目 | 内容 |
|---|---|
| **负责人** | 成员 A |
| **前置条件** | 阶段 1 完成（可与阶段 2 并行） |
| **预计耗时** | 1 天 |
| **产出物** | 首版 `custom_YK-L1_<commit>.trx`、推送到共享仓库的自定义包与配置、`测试清单.md` |
| **完成标准** | 自定义固件编译通过；`.ko` 与应用可执行文件确认已进入 rootfs；测试清单中的命令可直接在板上执行 |

**执行步骤：**

1. 在仓库 `overlay/trunk/user/hello_mod/` 编写 `hello_mod.c`：在 init、exit 函数中用 `printk` 输出，可附带 `/proc` 接口或模块参数。Makefile 调用固件自带的交叉工具链和 `linux-3.4.x` 源码编译，保证 vermagic 与内核一致。
2. 在仓库 `overlay/trunk/user/hello_app/` 编写应用：运行后将结果写入 `/tmp/hello_result.txt`；可选增加 init 脚本实现开机自启。
3. 用 `patches/trunk_user_Makefile.patch` 在 `trunk/user/Makefile` 中登记两个包；在 `config/additions.config` 中启用 `CONFIG_FIRMWARE_INCLUDE_HELLO_MOD=y` 与 `CONFIG_FIRMWARE_INCLUDE_HELLO_APP=y`。
4. 运行 `./build.sh firmware` 重新编译（约 20 分钟）；在编译目录确认 `.ko` 与应用已进入 rootfs，或从 `.trx` 解包检查。
5. 编写《上板测试清单》（模板见第六章）；把改动 push 到共享仓库，固件文件名带 commit 号，连同测试清单发给成员 B。

- 模块必须随固件一起编译，不要单独编译后手工塞入，否则内核版本不匹配会加载失败。
- 包的写法参照 `trunk/user/` 下现有软件包的 Makefile 结构，不要自创一套。

### 阶段 4　自定义上板

| 项目 | 内容 |
|---|---|
| **负责人** | 成员 B（本地闭环调试，成员 A 代码走查） |
| **前置条件** | 阶段 2 与阶段 3 均完成；成员 B 本地环境已跑通 |
| **预计耗时** | 半天（含一轮返工余量） |
| **产出物** | 《测试记录表》、各步骤截图、推送到共享仓库的修复 commit |
| **完成标准** | 测试清单全部通过；修复已 push 到共享仓库；最终固件与 commit 号对应并同步给成员 A |

**执行步骤：**

1. 在 Breed 控制台刷入 `custom_YK-L1_<commit>.trx`。
2. 逐条执行《上板测试清单》，每条截图。
3. 出现失败时先在板上诊断：`find / -name "hello*"` 确认模块与应用是否进固件，手动 `insmod` 看报错，`dmesg` 看 vermagic，检查 init 脚本权限；可借助 AI 分析日志。
4. 需要改代码时：`git pull`，修改 `overlay/`、`patches/` 或 `config/additions.config`，运行 `./build.sh firmware` 重编（约 20 分钟），push 后再刷；每轮只改一个变量。
5. 成员 A 对推送的改动做代码走查，发现问题在仓库里评论或直接提交修正。
6. 需要回滚时，在 Breed 控制台刷回基线固件。

### 阶段 5　内核源码注释与流程图

| 项目 | 内容 |
|---|---|
| **负责人** | 成员 A（建议与阶段 2～4 并行） |
| **前置条件** | 源码树就位 |
| **预计耗时** | 1 天 |
| **产出物** | 注释版 `sched/core.c` 或 `mm/page_alloc.c`、流程图（draw.io 或 mermaid 导出 PNG） |
| **完成标准** | 关键函数前均有中文注释；流程图覆盖主线且与注释一致；文件命名清晰、可直接放进提交包 |

**执行步骤：**

1. 建议选择 `trunk/linux-3.4.x/kernel/sched/core.c`，围绕 `schedule()` → `pick_next_task()` → `context_switch()` 主线逐函数加注释。
2. 若选 `trunk/linux-3.4.x/mm/page_alloc.c`，则围绕 `__alloc_pages_nodemask()` → `get_page_from_freelist()` → `__alloc_pages_slowpath()`。
3. 绘制流程图并导出图片；注释文件、流程图交给成员 B 制作 PPT，并口头过一遍讲解思路。

### 阶段 6　收尾与提交

| 项目 | 内容 |
|---|---|
| **负责人** | 成员 B（成员 A 配合） |
| **前置条件** | 阶段 4 通过、阶段 5 完成 |
| **预计耗时** | 半天 |
| **产出物** | `2026软件3_成员A_成员B_学号.rar`、提交邮件 |
| **完成标准** | rar 内容完整；邮件按规范发送；两人各留存一份最终固件与刷机 SOP |

**执行步骤：**

1. 制作 PPT：按注释与流程图讲解所选模块。
2. 打包：固件 `.trx`（含模块与应用）、源码 patch、注释版 C 文件、PPT。
3. 发送前核对：提交包中的源码对应板上测过的 commit（`git log` 对照固件文件名），并把该 commit 推送到共享仓库。
4. 发送邮件：收件人 dupengzhen@vip.163.com，主题 `2026软件3_成员A_成员B_学号`，正文为空，使用普通附件而非超大附件。
5. 两人 U 盘各存一份最终 `.trx` 与刷机 SOP，备验收现场使用。

## 五、交接规范

### 5.1 共享仓库与版本规则

- 仓库地址：github.com/Juwww233/yk-l1-padavan（私有）。成员 B 被添加为协作者后 clone；GitHub 访问慢时走代理。
- 仓库放构建脚本、`overlay/` 自定义包、`patches/` 补丁、`config/additions.config`，以及 `materials/`（作业文档、刷机材料）和 `docs/`（计划书、进度）；上游 padavan-ng 由 `setup.sh` 按固定 commit 拉取，不进仓库。
- 改动规则：先 push 再发固件；固件文件名带 commit 号（`custom_YK-L1_<commit>.trx`），对方拿到的 trx 一定能在仓库里找到对应源码。
- 最终版本以板上测过的 commit 为准；提交前 `git log` 核对，提交包里的源码与之一致。

### 5.2 交接包目录

```
交接包/
├── 1_刷机材料/                       ← 取自仓库 materials/刷机材料/
│   ├── breed-mt7620-youku-yk1.bin
│   ├── YKL1_2.1.0613.8617_root_telnet.bin
│   └── 刷BREED.docx
├── 2_固件/                            ← 里程碑固件可直接从仓库 firmware/ 获取
│   ├── baseline_YK-L1_<commit>.trx        ← 阶段 2 使用
│   ├── custom_YK-L1_<commit>.trx          ← 阶段 4 使用，commit 对应仓库
│   └── sha256.txt
├── 3_测试清单.md                      ← 上板后逐条执行
└── 4_仓库信息.txt                     ← 仓库地址、commit 号、clone 与构建说明
```

### 5.3 传输与校验

- 固件通常只有十几到几十 MB：里程碑固件（基线、验收版）放仓库 `firmware/`，对方 clone 或 pull 即得；中间迭代版本用微信、网盘、U 盘传。每次交接以“文件 + SHA256”成对发送。
- 成员 A（Mac）计算：`shasum -a 256 custom_YK-L1_xxx.trx`；成员 B（Ubuntu）核对：`sha256sum custom_YK-L1_xxx.trx`。
- 哈希不一致的文件不要刷入，固件损坏可能导致变砖。

### 5.4 问题处理与同步

- 通过即结束：截图存档，固件文件名与 commit 号记入《测试记录表》。
- 失败时成员 B 本地诊断并修复，修复 push 到仓库后在交接记录表登记 commit 与现象；成员 A 做代码走查。
- 双方不在线时以仓库为准：谁改谁 push，另一方 pull 后再构建，不各自维护本地分支。

### 5.5 交接记录表

| 日期 | 交接物 | 版本 | SHA256 前 8 位 | 接收人 | 结果 |
|---|---|---|---|---|---|
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |
|  |  |  |  |  |  |

## 六、上板测试清单

成员 B 刷机完成后逐条执行。具体模块名、文件名以成员 A 交付的《测试清单》为准。

| 编号 | 操作 / 命令 | 预期结果 | 通过 |
|---|---|---|---|
| T1 | 浏览器打开固件管理地址，登录 | 进入管理页面 | □ |
| T2 | `telnet` 或 `ssh` 登录路由器 | 进入 shell，可执行命令 | □ |
| T3 | `dmesg \| grep hello` | 看到模块 init 时输出的信息 | □ |
| T4 | `lsmod \| grep hello` | 模块已加载，列出模块名与大小 | □ |
| T5 | `cat /tmp/hello_result.txt` | 看到应用写入的预期内容 | □ |
| T6 | 重启路由器后重复 T3、T5（若配置了开机自启） | 重启后仍能看到日志与文件 | □ |
| T7 | `rmmod hello_mod && dmesg \| tail`（可选） | 看到模块 exit 时输出的信息 | □ |

T1、T2 在阶段 2 使用基线固件执行；T3～T7 在阶段 4 使用自定义固件执行。

### 6.1 测试记录表

| 编号 | 结果 | 实际输出 / 备注 | 测试人 / 日期 |
|---|---|---|---|
| T1 |  |  |  |
| T2 |  |  |  |
| T3 |  |  |  |
| T4 |  |  |  |
| T5 |  |  |  |
| T6 |  |  |  |
| T7 |  |  |  |

## 七、风险与应对

| 风险 | 影响 | 应对措施 |
|---|---|---|
| **截止日期已过** | 无法按时提交 | 文档截止日期为 2026-11-30，已过期；阶段 0 立即向老师确认补交或延期，并据此倒排时间表 |
| **刷 Breed 过程中断电或出错** | 板卡变砖 | 购买备用机；全程不断电；严格按教程操作；准备 USB 转 TTL 串口线作为救砖手段 |
| **Ubuntu 18.04 镜像与软件源失效** | 编译环境搭不起来 | 使用 Docker `ubuntu:18.04`，软件源指向中科大镜像；ISO 从清华或华为云镜像获取 |
| **Docker Hub 拉取缓慢** | 环境搭建延迟 | 使用国内镜像站拉取基础镜像 |
| **编译过程中下载中断** | 工具链或固件编译失败 | 保证网络稳定；失败后重跑；工具链失败先 `./clean_sources.sh` |
| **内核模块未进入固件或版本不匹配** | 板上加载失败 | 模块随固件一起编译；检查 `.config` 开关与 `trunk/user/Makefile`；解包 `.trx` 验证 |
| **上板反复失败** | 进度拖延 | 成员 B 本地重编调试（AI 辅助），每轮只改一个变量；固定回滚到基线 |
| **两边源码不一致，或提交版本与测试版本不一致** | 提交物与板上不符 | 只从共享仓库构建；固件文件名带 commit 号；提交前 `git log` 核对 |
| **GitHub、Docker Hub 访问慢** | clone、push、拉镜像延迟 | Docker Hub 用镜像站；GitHub 走代理；中间产物不进仓库，里程碑固件除外 |
| **验收现场操作失误** | 影响成绩 | 成员 B 写一页刷机 SOP；两人各练一次；U 盘离线保存固件与 SOP |

## 八、时间安排

以下为相对时间（D1 为阶段 0 启动日），最终以老师确认的截止日期倒排。若时间紧张，阶段 5 提前到 D1 与阶段 1 并行。

| 时间 | 成员 A | 成员 B | 里程碑 |
|---|---|---|---|
| **D1** | 阶段 0（环境、仓库）、阶段 1 基线编译 | 阶段 0（购机、材料、读教程、装 Docker） | M1 基线固件交付 |
| **D2 上午** | 阶段 3 内核模块与应用 | 阶段 2 基线上板；本地环境跑通 | M2 基线上板通过 |
| **D2 下午** | 阶段 3 完成、阶段 5 注释 | 阶段 4 自定义上板、本地迭代 | M3 自定义上板通过 |
| **D3** | 阶段 5 完成、代码走查 | 阶段 6 PPT 与打包提交 | M4 提交 |
| **D4** | 缓冲 | 缓冲 | — |

## 九、验收准备

- 刷机 SOP：成员 B 起草一页纸，包含刷 Breed 要点、Breed 刷固件步骤、电脑网络设置、常见问题；两人各按 SOP 独立操作一次。
- 复现构建：两人都能从共享仓库 `git clone` → `./build.sh` 跑通，验收前各跑一次。
- 讲解准备：成员 B 根据 PPT 与流程图主讲，成员 A 补充编译细节；验收前两人对讲一遍。
- 现场材料：最终 `.trx` 两份（两人 U 盘各一）、SOP、网线、U 盘、笔记本；老师提供板子，固件自带。

## 附录 A　编译环境：仓库中的 Dockerfile 与脚本

```
# 编译环境：Ubuntu 18.04 用户态 + 作业文档第 9 节的依赖清单
# Docker Hub 较慢时可用镜像站：./build.sh 会读取 BASE_IMAGE
ARG BASE_IMAGE=ubuntu:18.04
FROM ${BASE_IMAGE}

ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8

RUN sed -i 's|archive.ubuntu.com|mirrors.ustc.edu.cn|g; s|security.ubuntu.com|mirrors.ustc.edu.cn|g' /etc/apt/sources.list \
 && apt-get update \
 && apt-get install -y --no-install-recommends \
    gcc g++ gdb binutils build-essential make bison flex autoconf automake patch gawk \
    bzip2 gettext pkg-config libtool libtool-bin libltdl-dev zlib1g-dev libgmp3-dev libmpfr-dev libmpc-dev \
    libreadline-dev libncurses5-dev curl git gperf texinfo python-docutils mc autopoint \
    unzip p7zip-full ca-certificates file rsync help2man sudo kmod bc wget \
 && apt-get clean \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /work
```

**仓库使用流程（两方相同）：**

```
git clone https://github.com/Juwww233/yk-l1-padavan.git
cd yk-l1-padavan
./build.sh              # 首次全量：构建镜像、拉源码、编工具链、编固件
./build.sh firmware     # 之后只重编固件（约 20 分钟）
```

`build.sh` 用命名卷 `padavan-src` 存放源码与工具链，仓库目录只读挂载进容器；产物输出到 `out/custom_YK-L1_<commit>.trx`。Docker Hub 慢时：`BASE_IMAGE=<镜像站>/library/ubuntu:18.04 ./build.sh`。

## 附录 B　关键命令速查

| 场景 | 命令 |
|---|---|
| **一键构建（首次）** | `./build.sh` |
| **只重编固件** | `./build.sh firmware` |
| **拉取上游源码** | 由 `setup.sh` 按 `upstream.conf` 中的 commit 自动拉取 |
| **编译工具链** | `cd toolchain && ./build_toolchain.sh` |
| **编译固件** | `cd trunk && cp configs/templates/youku/yk_l1_full.config .config && ./build_firmware.sh` |
| **固件产物** | `trunk/images/YK-L1_3.4.3.9L-100.trx` |
| **校验（Mac）** | `shasum -a 256 <文件>` |
| **校验（Ubuntu）** | `sha256sum <文件>` |
| **登录路由器** | `telnet 192.168.11.1`（原厂固件）；Breed 控制台为浏览器访问 192.168.1.1 |
| **解锁并刷 Breed** | `mtd unlock Bootloader`，然后 `mtd -r write breed-mt7620-youku-yk1.bin Bootloader` |
| **板上验证** | `dmesg \| grep hello`、`lsmod`、`cat /tmp/hello_result.txt` |

## 附录 C　刷机流程速查（成员 B）

| 步骤 | 操作 | 要点 |
|---|---|---|
| 1 | 刷官改固件<br>`YKL1_2.1.0613.8617_root_telnet.bin` | 管理页“更多设置 → 系统升级 → 手动升级”；不断电、不断网线 |
| 2 | 按住 RESET 恢复出厂 | 必须执行，否则无法 telnet |
| 3 | `telnet 192.168.11.1` 登录 | admin/admin 或 root/admin |
| 4 | U 盘拷入<br>`breed-mt7620-youku-yk1.bin` | `mount /dev/sda /mnt/` 后 `cp` 到 `/root` |
| 5 | `mtd unlock Bootloader` | 注意大小写 |
| 6 | `mtd -r write`<br>`breed-mt7620-youku-yk1.bin Bootloader` | 路由器自动重启 |
| 7 | 断电，按住 RESET 上电约 5 秒 | 进入 Breed |
| 8 | 电脑设静态 IP 192.168.1.2/24，浏览器访问 192.168.1.1 | 网线接 LAN 口 |
| 9 | Breed 控制台 → 固件更新 → 上传 `.trx` → 更新 | 先刷基线，再刷自定义；不断电 |
