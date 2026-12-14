/*
 * hello_app —— 软件设计III 作业：随固件发布的应用程序
 *
 * 功能：运行后把一组结果写入指定文件（默认 /tmp/hello_result.txt），包括
 *       时间、主机/内核信息、一个简单计算结果，以及从 /proc/hello 读到的
 *       hello_mod 模块状态。用法：hello_app [输出文件路径]
 *
 * 开机自启：由 user/scripts/dev_init.sh 末尾的脚本调用（见 patches/）。
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <sys/utsname.h>

int main(int argc, char *argv[])
{
	const char *out = (argc > 1) ? argv[1] : "/tmp/hello_result.txt";
	struct utsname uts;
	struct tm tm_now;
	time_t now;
	char tbuf[64];
	char modinfo[160] = "hello_mod not loaded (/proc/hello missing)";
	long uptime = -1, sum = 0;
	int i;
	FILE *f;

	if (uname(&uts) != 0)
		memset(&uts, 0, sizeof(uts));

	time(&now);
	localtime_r(&now, &tm_now);
	strftime(tbuf, sizeof(tbuf), "%Y-%m-%d %H:%M:%S", &tm_now);

	f = fopen("/proc/uptime", "r");
	if (f) {
		double up = 0.0, idle = 0.0;
		if (fscanf(f, "%lf %lf", &up, &idle) == 2)
			uptime = (long)up;
		fclose(f);
	}

	f = fopen("/proc/hello", "r");
	if (f) {
		if (fgets(modinfo, sizeof(modinfo), f))
			modinfo[strcspn(modinfo, "\n")] = '\0';
		fclose(f);
	}

	for (i = 1; i <= 1000; i++)
		sum += i;

	f = fopen(out, "w");
	if (!f) {
		perror(out);
		return 1;
	}
	fprintf(f, "hello_app: result file %s\n", out);
	fprintf(f, "time: %s\n", tbuf);
	fprintf(f, "host: %s  kernel: %s  machine: %s\n", uts.nodename, uts.release, uts.machine);
	fprintf(f, "pid: %d  uid: %d  uptime: %ld s\n", (int)getpid(), (int)getuid(), uptime);
	fprintf(f, "sum(1..1000) = %ld\n", sum);
	fprintf(f, "module: %s\n", modinfo);
	fclose(f);

	printf("hello_app: wrote %s\n", out);
	printf("  %s\n", modinfo);
	return 0;
}
