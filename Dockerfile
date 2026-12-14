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
