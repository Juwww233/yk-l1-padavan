# hello_app：随固件发布的应用，写法与 user/p910nd 等现有包一致
# CC / CFLAGS / STRIP / ROMFSINST 由 trunk/user/Makefile 的环境提供
CFLAGS  += -ffunction-sections -fdata-sections -fvisibility=hidden
LDFLAGS += -Wl,--gc-sections

PROG = hello_app

all: $(PROG)

$(PROG): hello_app.c
	$(CC) -o $@ $^ $(CFLAGS) $(LDFLAGS)

strip: $(PROG)
	$(STRIP) -s $(PROG)

clean:
	rm -f *.o $(PROG)

romfs:
	$(ROMFSINST) /usr/sbin/hello_app
