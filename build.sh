#!/usr/bin/env bash
# 在宿主机运行（macOS + Docker Desktop 或 Ubuntu + Docker Engine）
#   ./build.sh              首次全量：setup → 编工具链 → 编固件
#   ./build.sh setup        只拉源码并叠加 overlay / 补丁 / 配置
#   ./build.sh toolchain    只编工具链（已存在则跳过）
#   ./build.sh firmware     setup 后只重编固件（约 20 分钟）
# 可用环境变量：IMAGE（镜像名）VOLUME（卷名）BASE_IMAGE（基础镜像，默认 ubuntu:18.04）NAME（产物前缀，默认 custom；基线用 baseline）
set -euo pipefail
cd "$(dirname "$0")"

IMAGE="${IMAGE:-padavan-build:18.04}"
VOLUME="${VOLUME:-padavan-src}"
BASE_IMAGE="${BASE_IMAGE:-ubuntu:18.04}"
STAGE="${1:-all}"
PREFIX="${NAME:-custom}"          # 产物前缀：基线用 NAME=baseline

in_container() {
  docker run --rm -v "$VOLUME:/work" -v "$PWD":/repo:ro "$IMAGE" "$@"
}

dockerfile_hash() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum Dockerfile; else shasum -a 256 Dockerfile; fi | cut -c1-16
}

# Dockerfile 内容变化时自动重建镜像（哈希写在镜像标签里）
ensure_image() {
  local want have
  want="$(dockerfile_hash)"
  have="$(docker image inspect --format '{{ index .Config.Labels "yk1l.dockerfile" }}' "$IMAGE" 2>/dev/null || true)"
  if [ "$want" != "$have" ]; then
    echo ">>> 构建编译镜像 ${IMAGE}（基于 ${BASE_IMAGE}）"
    docker build --build-arg BASE_IMAGE="$BASE_IMAGE" --label "yk1l.dockerfile=$want" -t "$IMAGE" .
  fi
}

ensure_volume() {
  docker volume inspect "$VOLUME" >/dev/null 2>&1 || docker volume create "$VOLUME" >/dev/null
}

do_setup() {
  echo ">>> [setup] 拉取源码、叠加改动、生成 .config"
  in_container bash /repo/setup.sh
}

do_toolchain() {
  echo ">>> [toolchain] 编译交叉工具链（首次约 18 分钟，请勿中断）"
  mkdir -p out
  in_container bash -c '
    cd /work/padavan-ng/toolchain
    if [ -x out/bin/mipsel-linux-uclibc-gcc ]; then
      echo ">>> 工具链已存在，跳过"
    else
      ./build_toolchain.sh
    fi
  ' 2>&1 | tee "out/toolchain-$(git rev-parse --short HEAD 2>/dev/null || echo local).log"
}

do_firmware() {
  local sha
  sha="$(git rev-parse --short HEAD 2>/dev/null || echo local)"
  [ -z "$(git status --porcelain 2>/dev/null)" ] || sha="${sha}-dirty"
  echo ">>> [firmware] 编译固件（约 20 分钟），commit=$sha"
  mkdir -p "out/.tmp-$sha"
  in_container bash -c 'cd /work/padavan-ng/trunk && ./build_firmware.sh' 2>&1 | tee "out/build-$sha.log"
  # 用 tar 管道拷出产物，保证文件属主是当前用户
  docker run --rm -v "$VOLUME:/work" "$IMAGE" tar -C /work/padavan-ng/trunk/images -cf - . | tar -C "out/.tmp-$sha" -xf -
  local trx
  trx="$(ls "out/.tmp-$sha"/*.trx | head -n 1)"
  mv "$trx" "out/${PREFIX}_YK-L1_${sha}.trx"
  rm -rf "out/.tmp-$sha"
  echo ">>> 产物：out/${PREFIX}_YK-L1_${sha}.trx"
  ls -lh "out/${PREFIX}_YK-L1_${sha}.trx"
}

trap 'rm -rf out/.tmp-* 2>/dev/null' EXIT   # 失败时也清理临时目录

ensure_image
ensure_volume

case "$STAGE" in
  setup)     do_setup ;;
  toolchain) do_setup; do_toolchain ;;
  firmware)  do_setup; do_firmware ;;
  all)       do_setup; do_toolchain; do_firmware ;;
  *) echo "用法：$0 [setup|toolchain|firmware|all]" >&2; exit 2 ;;
esac
