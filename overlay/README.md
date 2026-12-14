# overlay/

这里按 padavan-ng 的目录结构存放**新增**或**覆盖**的文件，`setup.sh` 每次构建前会把整个目录原样叠加到源码树上。

- 新增软件包：`overlay/trunk/user/<包名>/`（含 Makefile、源码、files/）
- 覆盖上游文件：放同路径同名文件（会整体替换，慎用；小改动优先用 `patches/`）
- 本说明文件不会被复制进源码树
