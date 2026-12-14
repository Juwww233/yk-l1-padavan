# 阶段 5：内核源码注释与流程图（sched/core.c）

> 作业第 4 题：在 `trunk/linux-3.4.x/kernel/sched/core.c` 的必要函数前加注释，画出大体调度流程。
> 本目录是交付物；PPT 由成员 B 根据这里的内容制作（阶段 6）。

## 交付物

| 文件 | 说明 |
|---|---|
| `kernel/sched/core.c` | 注释版：Linux 3.4.113 原始 `core.c`（padavan-ng 固件内核）+ 155 行中文注释，**原代码一字未改**（已用去注释对比验证）。注释中的【时机 A/B/C】【流程 1～9】与流程图节点一一对应 |
| `流程图.svg` / `流程图.png` | 调度主流程图。SVG 是矢量图，可直接插入 PPT；PNG 为 2800×3316 像素 |
| `../../tools/make_flowchart.py` | 流程图生成脚本，改文字后重新运行即可 |

注释覆盖的函数（共 16 处）：`resched_task`、`activate_task`/`deactivate_task`、`try_to_wake_up`、`ttwu_queue`、`__wake_up`、`wake_up_process`、`scheduler_tick`、`schedule`、`preempt_schedule_irq`、`__schedule`、`put_prev_task`、`pick_next_task`、`prepare_task_switch`、`context_switch`、`finish_task_switch`。

## 讲解要点（给 PPT 用）

1. **调度器要解决的问题**：一颗 CPU 上很多任务都想跑，谁先跑、跑多久、什么时候换人。Linux 把"谁先跑"交给调度类（rt 实时 > fair 公平 > idle），把"什么时候换人"交给 `__schedule()`。
2. **运行队列 rq**：每颗 CPU 一个 `struct rq`，里面挂着该 CPU 上可运行的任务；`rq->curr` 就是此刻正在跑的那个。
3. **三条触发路径**（左列绿框）：
   - 时钟 tick（`scheduler_tick`，每秒 HZ 次）：当前任务跑够了没有？需要换人就 `resched_task` 置 `TIF_NEED_RESCHED`；
   - 唤醒（`try_to_wake_up`）：睡眠的任务等的东西来了，入队并判断要不要抢占当前任务；
   - 主动睡眠：任务自己把 `state` 设成 `INTERRUPTIBLE` 再调 `schedule()`。
4. **"举牌"和"换人"是分开的**：`TIF_NEED_RESCHED` 只是一个标志；真正切换发生在这颗 CPU 回到调度点时——中断返回用户态前，或内核抢占点 `preempt_schedule_irq()`——然后进入 `__schedule()`。
5. **`__schedule()` 的七步**（主列白框）：关抢占、拿 rq 锁 → 处理主动睡眠的 prev（出队）→ 队列空就 `idle_balance` 去别的 CPU 偷任务、`put_prev_task` 让 prev 结算 → `pick_next_task` 选 next → 清 prev 的 NEED_RESCHED → `context_switch` 真正切换 → `post_schedule`、开抢占，若又需要调度就再来一轮。
6. **`pick_next_task` 怎么选**：先试 fair 类（绝大多数情况全是普通进程），否则按 rt → fair → idle 顺序问每个调度类；CFS 在红黑树里选 `vruntime` 最小的（"最亏的那个"）。
7. **`context_switch` 做两件事**：`switch_mm` 换地址空间（页表/TLB；内核线程没有 mm，借用上一个任务的 `active_mm`），`switch_to` 换寄存器和栈。`switch_to` 返回时，"当前任务"已经是 next，后面的代码跑在 next 的栈上。
8. **锁的交接**：`rq->lock` 在切换前就被"移交"给 next，由 next 在 `finish_task_switch` 里释放；这样切换过程中队列不会被别人动。
9. **`finish_task_switch` 收尾**：释放锁、`mmdrop` 掉内核线程借来的 mm、如果 prev 是退出前最后一次调度（`TASK_DEAD`）就放掉它最后一个引用。
10. **和本作业的联系**：`hello_mod` 加载/卸载时打 `printk`，它自己也是调度器眼里的一个内核线程在跑；应用 `hello_app` 是普通进程，归 fair 类调度。

## 流程图（Mermaid 源，便于修改）

```mermaid
flowchart TD
  A["【时机 A】scheduler_tick → resched_task<br/>置 TIF_NEED_RESCHED"] --> S
  B["【时机 B】try_to_wake_up → ttwu_queue<br/>入队 + check_preempt_curr"] --> S
  C["【时机 C】主动睡眠：state=INTERRUPTIBLE<br/>→ schedule()"] --> S
  S["【流程 1】schedule()<br/>sched_submit_work → __schedule"] --> E2["【流程 2】__schedule 进入<br/>关抢占、取 rq、prev=rq->curr、lock rq"]
  E2 --> D1{"【流程 3】prev->state != RUNNING<br/>且不是被抢占？"}
  D1 -- "是·有信号" --> R1["prev->state = TASK_RUNNING"]
  D1 -- "是·无信号" --> R2["deactivate_task 出队<br/>（睡眠）"]
  D1 -- "否" --> E4
  R1 --> E4
  R2 --> E4
  E4["【流程 4】idle_balance（队列空时）<br/>put_prev_task"] --> E5["【流程 5】pick_next_task<br/>fair 优先，否则 rt→fair→idle"]
  E5 --> E6["【流程 6】clear_tsk_need_resched(prev)"]
  E6 --> D2{"prev != next？"}
  D2 -- "是" --> E7["【流程 7】context_switch<br/>prepare → switch_mm → switch_to"]
  D2 -- "否" --> R3["unlock rq->lock"]
  E7 --> E8["【流程 8】finish_task_switch<br/>释放 rq->lock、mmdrop"]
  E8 --> E9
  R3 --> E9
  E9["【流程 9】post_schedule<br/>重新开启抢占"] --> D3{"need_resched()？"}
  D3 -- "是：再来一轮" --> E2
  D3 -- "否" --> END["返回：继续运行 next"]
```

## 重新生成流程图

    python3 tools/make_flowchart.py

- PNG 需要 Pillow（`pip install pillow`）和系统中文字体（macOS 自带 Hiragino；Linux 装 Noto Sans CJK 或文泉驿）；没有 Pillow 时只生成 SVG。
- 改文字：编辑 `tools/make_flowchart.py` 里 `add_main(...)` / `trig` 列表中的行即可，布局自动排列。

## 验证说明

注释版 `core.c` 与固件内核原始文件去掉注释后逐字节一致（用脚本剥离 C 注释后比较），可以放心作为"未改动源码、只加注释"的交付物。
