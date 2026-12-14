# firmware/ — 里程碑固件归档

只放**里程碑**固件：基线固件、最终验收版。文件名带构建时的 commit 号，`sha256.txt` 是对应校验值。

| 文件 | 说明 |
|---|---|
| `baseline_YK-L1_11464a8.trx` | 基线固件：官方 `yk_l1_full.config` 原样编译，不含任何自定义代码，用于阶段 2 验证刷机链路 |
| `custom_YK-L1_79de2ac.trx` | 自定义 v1（候选版）：含内核模块 `hello_mod` 与应用 `hello_app`，开机自启；对应阶段 4 上板测试 |

## 规则

- 中间迭代版本留在本地 `out/`，用微信/网盘传，不进仓库；每版约 9 MB，进多了仓库会越来越重
- 刷之前核对：`sha256sum <文件>` 与 `sha256.txt` 一致
- 产物命名：`baseline_` / `custom_` + `YK-L1_` + 构建 commit；由 `./build.sh` 自动生成，复制进来即可
