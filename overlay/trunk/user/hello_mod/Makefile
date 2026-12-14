# hello_mod：随固件编译的外部内核模块
# 用固件自己的内核树（LINUXDIR）和交叉工具链编译，保证 vermagic 与运行内核一致。
# 内核树必须已经编过（固件构建先编内核再编 user/，顺序由 trunk/Makefile 保证）。
obj-m := hello_mod.o

CROSS ?= $(CONFIG_CROSS_COMPILER_PATH)/mipsel-linux-uclibc-
KARCH ?= mips

all:
	$(MAKE) ARCH=$(KARCH) CROSS_COMPILE=$(CROSS) -C $(ROOTDIR)/$(LINUXDIR) M=$(CURDIR) modules

romfs:
	$(ROMFSINST) -S -d /lib/modules/hello_mod.ko

clean:
	$(MAKE) ARCH=$(KARCH) CROSS_COMPILE=$(CROSS) -C $(ROOTDIR)/$(LINUXDIR) M=$(CURDIR) clean
