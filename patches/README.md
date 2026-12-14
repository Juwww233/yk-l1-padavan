# patches/

存放对上游**已有文件**的修改，`setup.sh` 用 `git apply` 应用，重复运行会自动跳过已应用的补丁。

生成方式（源码已由 `./build.sh setup` 拉到卷里时）：

    docker run --rm -v padavan-src:/work padavan-build:18.04 \
      git -C /work/padavan-ng diff -- trunk/user/Makefile > patches/trunk_user_Makefile.patch

补丁基于 `upstream.conf` 中固定的上游 commit；更换 commit 后请重新生成。
