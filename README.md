# YK-L1 padavan-ng 固件（软件设计III 作业）

两人协作仓库：成员 A 负责编译环境、工具链、首版内核模块与应用、源码注释；成员 B 负责刷机、上板测试、本地重编调试、PPT 与提交。双方都从本仓库构建**同一份源码**，固件文件名带 commit 号，最终提交以板上测过的 commit 为准。

## 仓库结构

```
yk-l1-padavan/
├── Dockerfile            编译环境（Ubuntu 18.04 + 作业文档依赖）
├── build.sh              宿主机入口：构建镜像、拉源码、编工具链、编固件
├── setup.sh              容器内执行：拉上游、打补丁、叠加 overlay、生成 .config
├── upstream.conf         固定的上游 padavan-ng commit
├── overlay/              新增/覆盖的源码文件（自定义软件包放这里）
├── patches/              对上游已有文件的修改（git diff 生成）
├── config/additions.config   追加到 trunk/.config 的配置项
├── out/                  固件与日志（不进仓库）
├── materials/            作业文档与刷机材料（breed、官改固件、刷机教程）
├── docs/                 计划书、进度表、测试清单、阶段 5 注释与流程图
└── firmware/             里程碑固件归档（基线、验收版；中间迭代版本不进）
```

上游 padavan-ng 源码不进本仓库，由 `setup.sh` 按 `upstream.conf` 中的 commit 拉取，放在 Docker 命名卷 `padavan-src` 里。

## 文档与材料

- `docs/软件设计III_流程计划书.md`：分工、阶段计划、交接规范、测试清单、刷机速查（Markdown，直接编辑）
- `docs/进度.md`：阶段状态、待办、里程碑、固件版本记录——**每次推进后更新**
- `docs/上板测试清单.md`：阶段 2 / 阶段 4 的逐条测试项与记录表
- `docs/阶段5-源码注释/`：注释版 `kernel/sched/core.c`、调度流程图（svg/png）、讲解要点
- `materials/软件设计III-2026.docx`：作业要求与实验指导
- `materials/刷机材料/`：Breed 引导、官改 root 固件、刷 Breed 教程

## 首次使用（两人相同）

1. 安装 Docker 并确认 `docker info` 正常（Ubuntu 上需要 `sudo` 或把用户加入 docker 组）。
2. 克隆本仓库：`git clone https://github.com/Juwww233/yk-l1-padavan.git && cd yk-l1-padavan`
3. 全量构建（约 40 分钟，主要在等）：`./build.sh`

Docker Hub 拉镜像慢时换镜像站：

    BASE_IMAGE=docker.1ms.run/library/ubuntu:18.04 ./build.sh

GitHub clone/push 慢时走代理（按本机代理端口修改）：

    git -c http.proxy=http://127.0.0.1:7897 clone https://github.com/Juwww233/yk-l1-padavan.git

## 日常修改与重编

1. `git pull`，确认与对方同步。
2. 改代码：新文件放 `overlay/`，改上游文件用 `patches/`，开关放 `config/additions.config`。
3. 重编固件：`./build.sh firmware`（约 20 分钟）；打不含自定义代码的基线固件用 `NAME=baseline ./build.sh firmware`。
4. 产物：`out/custom_YK-L1_<commit>.trx`（或 `baseline_...`），日志 `out/build-<commit>.log`。
5. **先 `git push`，再发固件**，这样对方拿到的 trx 一定能在仓库里找到对应源码。
6. 里程碑固件（基线、验收版）复制到 `firmware/` 连同 `sha256.txt` 一起提交；中间迭代版本留在 `out/` 另传。

只改了 `overlay/`、`patches/`、`config/` 时不需要重编工具链；`./build.sh toolchain` 只在首次或工具链损坏时需要。

## 上板交接

- 刷机材料（breed、官改固件、刷机教程）在仓库 `materials/刷机材料/`，刷机步骤见《流程计划书》附录 C。
- 基线固件在仓库 `firmware/`，clone 即得，不必另传。
- 先刷基线固件（`config/additions.config` 全部注释、无 overlay 时的构建）确认链路，再刷自定义固件。
- 上板后按《流程计划书》第六章的测试清单逐条验证，失败时本地诊断并修复，修复 push 后重编再刷。

## 规则

- 提交的固件必须是**板上测过**的那个 commit 构建出来的；提交前用 `git log` 对照固件文件名里的 commit。
- 不要提交 `padavan-ng/`、`out/` 和日志；只有里程碑固件放 `firmware/`。
- 每轮只改一个变量，commit 信息写清改了什么、对应板上什么现象。
