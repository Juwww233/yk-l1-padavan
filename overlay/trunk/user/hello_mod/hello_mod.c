/*
 * hello_mod —— 软件设计III 作业：一个可加载的内核模块
 *
 * 功能：
 *   1. 加载 / 卸载时用 printk 向内核日志（dmesg）输出信息
 *   2. 提供 /proc/hello，读取时返回模块状态和累计读取次数
 *
 * 构建：随固件一起编译，见同目录 Makefile（用固件自己的 linux-3.4.x 内核树
 *       和交叉工具链做外部模块编译，vermagic 与运行内核一致）。
 */
#include <linux/init.h>
#include <linux/module.h>
#include <linux/kernel.h>
#include <linux/proc_fs.h>
#include <linux/seq_file.h>
#include <linux/utsname.h>
#include <linux/sched.h>
#include <linux/time.h>

static char *greeting = "Hello from hello_mod";
module_param(greeting, charp, 0444);
MODULE_PARM_DESC(greeting, "加载时写入内核日志的问候语（insmod hello_mod.ko greeting=\"...\"）");

static atomic_t reads = ATOMIC_INIT(0);
static time_t loaded_at;

static int hello_show(struct seq_file *m, void *v)
{
	atomic_inc(&reads);
	seq_printf(m, "hello_mod: loaded, greeting=\"%s\", kernel=%s, reads=%d, age=%ld s\n",
		   greeting, init_utsname()->release, atomic_read(&reads),
		   (long)(get_seconds() - loaded_at));
	return 0;
}

static int hello_open(struct inode *inode, struct file *file)
{
	return single_open(file, hello_show, NULL);
}

static const struct file_operations hello_fops = {
	.owner   = THIS_MODULE,
	.open    = hello_open,
	.read    = seq_read,
	.llseek  = seq_lseek,
	.release = single_release,
};

static int __init hello_init(void)
{
	loaded_at = get_seconds();

	if (!proc_create("hello", 0, NULL, &hello_fops)) {
		printk(KERN_ERR "hello_mod: failed to create /proc/hello\n");
		return -ENOMEM;
	}

	printk(KERN_INFO "hello_mod: loaded, kernel %s, pid %d, greeting=\"%s\", built %s %s\n",
	       init_utsname()->release, task_pid_nr(current), greeting, __DATE__, __TIME__);
	return 0;
}

static void __exit hello_exit(void)
{
	remove_proc_entry("hello", NULL);
	printk(KERN_INFO "hello_mod: unloaded after %d reads, age %ld s\n",
	       atomic_read(&reads), (long)(get_seconds() - loaded_at));
}

module_init(hello_init);
module_exit(hello_exit);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("software-design-iii");
MODULE_DESCRIPTION("hello_mod: coursework kernel module - logs to dmesg, exposes /proc/hello");
MODULE_VERSION("1.0");
