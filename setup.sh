#!/usr/bin/env bash
# 在编译容器内运行（由 build.sh 调用）：
#   1. 按固定 commit 拉取上游 padavan-ng（已存在则跳过）
#   2. 应用 patches/*.patch（幂等）
#   3. 叠加 overlay/ 下的新增或覆盖文件
#   4. 由官方模板 + config/additions.config 生成 trunk/.config
set -euo pipefail

REPO_DIR="${REPO_DIR:-/repo}"     # 本仓库，只读挂载
WORK_DIR="${WORK_DIR:-/work}"     # 源码与工具链所在卷
SRC="$WORK_DIR/padavan-ng"

# shellcheck source=upstream.conf
source "$REPO_DIR/upstream.conf"

mkdir -p "$WORK_DIR"
if [ ! -d "$SRC/.git" ]; then
  echo ">>> 克隆上游源码：$UPSTREAM_URL @ $UPSTREAM_COMMIT"
  git init -q "$SRC"
  git -C "$SRC" remote add origin "$UPSTREAM_URL"
  if ! git -C "$SRC" fetch -q --depth 1 origin "$UPSTREAM_COMMIT" 2>/dev/null; then
    echo ">>> 按 commit 直接拉取失败，改为拉取 master 后校验"
    git -C "$SRC" fetch -q --depth 1 origin master
  fi
  git -C "$SRC" checkout -q "$UPSTREAM_COMMIT"
fi

ACTUAL="$(git -C "$SRC" rev-parse HEAD)"
if [ "$ACTUAL" != "$UPSTREAM_COMMIT" ]; then
  echo "!!! 上游 commit 不一致：期望 ${UPSTREAM_COMMIT}，实际 $ACTUAL" >&2
  exit 1
fi

# 补丁：已应用则跳过，未应用则应用，否则报错
shopt -s nullglob
for p in "$REPO_DIR"/patches/*.patch; do
  if git -C "$SRC" apply --reverse --check "$p" 2>/dev/null; then
    echo ">>> 补丁已应用，跳过：$(basename "$p")"
  elif git -C "$SRC" apply --check "$p" 2>/dev/null; then
    git -C "$SRC" apply "$p"
    echo ">>> 应用补丁：$(basename "$p")"
  else
    echo "!!! 补丁无法应用：$p" >&2
    exit 1
  fi
done

# 叠加 overlay：与 padavan-ng 同路径的文件会覆盖上游文件，新文件直接加入
if [ -d "$REPO_DIR/overlay" ]; then
  echo ">>> 叠加 overlay/"
  rsync -a --exclude README.md "$REPO_DIR/overlay/" "$SRC/"
fi

# 生成 .config：官方 YK-L1 完整配置 + 本仓库的追加项
TEMPLATE="$SRC/trunk/configs/templates/youku/yk_l1_full.config"
cp "$TEMPLATE" "$SRC/trunk/.config"
if [ -f "$REPO_DIR/config/additions.config" ]; then
  {
    echo ""
    echo "##### 以下内容由 yk-l1-padavan 仓库 config/additions.config 追加 #####"
    cat "$REPO_DIR/config/additions.config"
  } >> "$SRC/trunk/.config"
fi

echo ">>> 上游 commit：$ACTUAL"
echo ">>> 工作区相对上游的改动："
# awk 读完整个输入再截断，避免 head 提前关闭管道触发 SIGPIPE（pipefail 下会让脚本以 141 退出）
git -C "$SRC" status --short | awk 'NR<=40 {print "    " $0} END {if (NR>40) print "    ...（共 " NR " 项，其余省略）"}'
echo ">>> setup 完成，可执行 ./build.sh toolchain 或 ./build.sh firmware"
