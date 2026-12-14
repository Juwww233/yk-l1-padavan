#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成《流程图.svg》和《流程图.png》（Linux 3.4 kernel/sched/core.c 调度主流程）。
节点编号【流程 N】【时机 A/B/C】与注释版 core.c 一一对应。
用法：python3 tools/make_flowchart.py   （PNG 需要 Pillow；没有也能生成 SVG）
"""
import os, sys
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "阶段5-源码注释")
W = 1400
SCALE = 2
FONT_CANDIDATES = [
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
]
SVG_FONT = "'Hiragino Sans GB','PingFang SC','Microsoft YaHei','Noto Sans CJK SC','WenQuanYi Micro Hei',sans-serif"

ACCENT = (0x1F, 0x4E, 0x79)
TEXT = (0x1F, 0x1F, 0x1F)
MAIN_FILL, MAIN_LINE = (0xFF, 0xFF, 0xFF), (0x2F, 0x55, 0x97)
DEC_FILL, DEC_LINE = (0xFF, 0xF2, 0xCC), (0xBF, 0x90, 0x00)
SIDE_FILL, SIDE_LINE = (0xF2, 0xF2, 0xF2), (0x7F, 0x7F, 0x7F)
TRIG_FILL, TRIG_LINE = (0xE2, 0xEF, 0xDA), (0x54, 0x82, 0x35)
ARROW = (0x40, 0x40, 0x40)

LINE_H, PAD, GAP = 22, 14, 34
LX0, LX1 = 40, 330
MX0, MX1 = 400, 880
RX0, RX1 = 950, 1360
CX = (MX0 + MX1) // 2

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

def find_font():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    return None

FONT_PATH = find_font()
if HAVE_PIL and not FONT_PATH:
    HAVE_PIL = False

svg = []  # SVG element accumulator
def svg_header():
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{SVG_FONT}">\n'
            '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#404040"/></marker></defs>\n'
            f'<rect width="{W}" height="{H}" fill="#ffffff"/>\n')

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# ---------------- drawing primitives (PIL + SVG) ----------------
def text_size(s, px):
    if HAVE_PIL:
        f = ImageFont.truetype(FONT_PATH, px * SCALE)
        return draw.textlength(s, font=f) / SCALE
    return len(s) * px * 0.95  # rough estimate for CJK/mixed text

def draw_text_lines(lines, cx, y_top, px=15, align="center", left=None):
    """draw lines; lines starting with 【/是/否 are accent+bold-ish"""
    y = y_top
    for ln in lines:
        accent = ln.startswith("【") or ln.startswith("是") or ln.startswith("否")
        color = ACCENT if accent else TEXT
        if HAVE_PIL:
            f = ImageFont.truetype(FONT_PATH, px * SCALE)
            if align == "center":
                w = draw.textlength(ln, font=f) / SCALE
                x = cx - w / 2
            else:
                x = left
            draw.text((x * SCALE, y * SCALE), ln, font=f, fill=color)
        if align == "center":
            anchor = ' text-anchor="middle"'
            x_attr = cx
        else:
            anchor = ""
            x_attr = left
        svg.append(f'<text x="{x_attr}" y="{y + px * 0.85}" font-size="{px}" fill="#{"%02x%02x%02x" % color}"{anchor}>{esc(ln)}</text>\n')
        y += LINE_H
    return y

def box(x0, y0, x1, y1, lines, fill, line, px=15, rx=10, dash=False):
    if HAVE_PIL:
        draw.rounded_rectangle((x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE), radius=rx * SCALE,
                               fill=fill, outline=line, width=2 * SCALE)
    d = ' stroke-dasharray="6,4"' if dash else ""
    svg.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="{rx}" fill="#{"%02x%02x%02x" % fill}" '
               f'stroke="#{"%02x%02x%02x" % line}" stroke-width="2"{d}/>\n')
    h = (y1 - y0) - len(lines) * LINE_H
    draw_text_lines(lines, (x0 + x1) // 2, y0 + h / 2, px)

def diamond(x0, y0, x1, y1, lines, px=15):
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    pts = [(cx, y0), (x1, cy), (cx, y1), (x0, cy)]
    if HAVE_PIL:
        draw.polygon([(x * SCALE, y * SCALE) for x, y in pts], fill=DEC_FILL, outline=DEC_LINE, width=2 * SCALE)
    p = " ".join(f"{x},{y}" for x, y in pts)
    svg.append(f'<polygon points="{p}" fill="#fff2cc" stroke="#bf9000" stroke-width="2"/>\n')
    h = (y1 - y0) - len(lines) * LINE_H
    draw_text_lines(lines, cx, y0 + h / 2, px)

def arrow(x0, y0, x1, y1):
    if HAVE_PIL:
        draw.line((x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE), fill=ARROW, width=2 * SCALE)
        # arrow head
        import math
        ang = math.atan2(y1 - y0, x1 - x0)
        L, Wd = 12, 6
        bx, by = x1 - L * math.cos(ang), y1 - L * math.sin(ang)
        p1 = (bx + Wd * math.sin(ang), by - Wd * math.cos(ang))
        p2 = (bx - Wd * math.sin(ang), by + Wd * math.cos(ang))
        draw.polygon([(x * SCALE, y * SCALE) for x, y in [(x1, y1), p1, p2]], fill=ARROW)
    svg.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#404040" stroke-width="2" marker-end="url(#arr)"/>\n')

def polyline(points):
    for i in range(len(points) - 1):
        (x0, y0), (x1, y1) = points[i], points[i + 1]
        last = (i == len(points) - 2)
        if last:
            arrow(x0, y0, x1, y1)
        else:
            if HAVE_PIL:
                draw.line((x0 * SCALE, y0 * SCALE, x1 * SCALE, y1 * SCALE), fill=ARROW, width=2 * SCALE)
            svg.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y1}" stroke="#404040" stroke-width="2"/>\n')

def label(x, y, s, px=13):
    w = text_size(s, px)
    if HAVE_PIL:
        f = ImageFont.truetype(FONT_PATH, px * SCALE)
        draw.rectangle(((x - 4) * SCALE, (y - 2) * SCALE, (x + w + 4) * SCALE, (y + px + 4) * SCALE), fill=(255, 255, 255))
        draw.text((x * SCALE, y * SCALE), s, font=f, fill=(0x59, 0x59, 0x59))
    svg.append(f'<rect x="{x-4}" y="{y-2}" width="{w+8}" height="{px+6}" fill="#ffffff"/>\n')
    svg.append(f'<text x="{x}" y="{y+px*0.85}" font-size="{px}" fill="#595959">{esc(s)}</text>\n')

def node_height(n):
    return 2 * PAD + n * LINE_H

def diamond_height(n):
    return 2 * 26 + n * LINE_H

# ---------------- layout ----------------
nodes = {}   # id -> (x0,y0,x1,y1,lines,kind)
y = 104
# main column
def add_main(nid, lines, kind="box"):
    global y
    if kind == "box":
        h = node_height(len(lines)); nodes[nid] = (MX0, y, MX1, y + h, lines, kind); y += h + GAP
    else:
        h = diamond_height(len(lines)); nodes[nid] = (MX0, y, MX1, y + h, lines, kind); y += h + GAP

add_main("M1", ["【流程 1】schedule()", "sched_submit_work()：刷 IO plug", "→ __schedule()"])
add_main("M2", ["【流程 2】__schedule() 进入", "preempt_disable()；rq = cpu_rq(cpu)", "prev = rq->curr；schedule_debug()", "raw_spin_lock_irq(&rq->lock)"])
add_main("D1", ["prev->state != RUNNING", "且不是被抢占？"], "diamond")
add_main("M4", ["【流程 4】本队列空 → idle_balance()", "put_prev_task(rq, prev)", "结算 prev 运行时间并让出"])
add_main("M5", ["【流程 5】pick_next_task(rq)", "全是 fair 类 → 直接 pick_next_task_fair", "否则按 rt → fair → idle 遍历", "CFS 选 vruntime 最小者"])
add_main("M6", ["【流程 6】clear_tsk_need_resched(prev)"])
add_main("D2", ["prev != next ?"], "diamond")
add_main("M7", ["【流程 7】context_switch(rq, prev, next)", "prepare_task_switch()", "switch_mm：切换地址空间（内核线程借 active_mm）", "switch_to：切换寄存器与栈", "→ 返回时已运行在 next 的栈上"])
add_main("M8", ["【流程 8】finish_task_switch(prev)", "释放 rq->lock；mmdrop(prev_mm)", "prev 若 TASK_DEAD → put_task_struct"])
add_main("M10", ["【流程 9】post_schedule()", "重新开启抢占"])
add_main("D3", ["need_resched() ?"], "diamond")
add_main("M11", ["返回：继续运行 next", "（被切走的 prev 留在队列里等下次）"])

def side(nid, lines, y_top, fill=SIDE_FILL, line=SIDE_LINE):
    h = node_height(len(lines)); nodes[nid] = (RX0, y_top, RX1, y_top + h, lines, "box")

d1 = nodes["D1"]; d2 = nodes["D2"]
side("R1", ["是 · 有待处理信号", "prev->state = TASK_RUNNING", "（不睡眠，继续往下）"], d1[1] - 6)
side("R2", ["是 · 无信号", "deactivate_task 出队，on_rq = 0", "【流程 3】这就是睡眠"], nodes["R1"][3] + 18)
side("R3", ["否：没人比 prev 更该跑", "unlock rq->lock"], d2[1] - 6)

# trigger column
ty = 104 + 38
trig = {}
for tid, lines in [
    ("L1", ["【时机 A】时钟 tick", "scheduler_tick()", "→ task_tick_fair()", "→ resched_task(curr)", "置 TIF_NEED_RESCHED"]),
    ("L2", ["【时机 B】唤醒", "try_to_wake_up()", "→ ttwu_queue()", "→ activate_task 入队", "→ check_preempt_curr", "→ resched_task"]),
    ("L3", ["【时机 C】主动睡眠", "state = TASK_INTERRUPTIBLE", "→ schedule()"]),
]:
    h = node_height(len(lines)); trig[tid] = (LX0, ty, LX1, ty + h, lines); ty += h + 22
trig_box_bottom = ty - 22 + 10

H = max(nodes["M11"][3], trig_box_bottom) + 90

# ---------------- render ----------------
img = None
if HAVE_PIL:
    img = Image.new("RGB", (W * SCALE, H * SCALE), (255, 255, 255))
    draw = ImageDraw.Draw(img)
svg.append(svg_header())

# title
if HAVE_PIL:
    ft = ImageFont.truetype(FONT_PATH, 26 * SCALE); fs = ImageFont.truetype(FONT_PATH, 15 * SCALE)
    draw.text((40 * SCALE, 22 * SCALE), "Linux 3.4 进程调度主流程（kernel/sched/core.c）", font=ft, fill=TEXT)
    draw.text((40 * SCALE, 62 * SCALE), "【流程 N】【时机 A/B/C】与注释版 core.c 中的标记一一对应", font=fs, fill=(0x59, 0x59, 0x59))
svg.append(f'<text x="40" y="44" font-size="26" fill="#1f1f1f">Linux 3.4 进程调度主流程（kernel/sched/core.c）</text>\n')
svg.append(f'<text x="40" y="76" font-size="15" fill="#595959">【流程 N】【时机 A/B/C】与注释版 core.c 中的标记一一对应</text>\n')

# trigger group (dashed) + header
gy0 = 104
if HAVE_PIL:
    draw.rounded_rectangle(((LX0 - 12) * SCALE, gy0 * SCALE, (LX1 + 12) * SCALE, trig_box_bottom * SCALE), radius=12 * SCALE, outline=TRIG_LINE, width=2 * SCALE)
    fh = ImageFont.truetype(FONT_PATH, 15 * SCALE)
    draw.text(((LX0) * SCALE, (gy0 + 4) * SCALE), "调度时机：三条路径都走到 schedule()", font=fh, fill=(0x37, 0x56, 0x23))
svg.append(f'<rect x="{LX0-12}" y="{gy0}" width="{LX1-LX0+24}" height="{trig_box_bottom-gy0}" rx="12" fill="none" stroke="#548235" stroke-width="2"/>\n')
svg.append(f'<text x="{LX0}" y="{gy0+20}" font-size="15" fill="#375623">调度时机：三条路径都走到 schedule()</text>\n')

def mid_right(n): return (n[2], (n[1] + n[3]) // 2)
def mid_left(n): return (n[0], (n[1] + n[3]) // 2)
def bottom(n): return ((n[0] + n[2]) // 2, n[3])
def top(n): return ((n[0] + n[2]) // 2, n[1])

# ---- edges first (so boxes cover line ends) ----
m1 = nodes["M1"]; m1l = mid_left(m1)
for tid in ("L1", "L2", "L3"):
    sx, sy = mid_right(trig[tid])
    # go right a bit, then to m1 left-middle with a short elbow
    ex = m1l[0] - 22
    polyline([(sx, sy), (ex, sy), (ex, m1l[1]), (m1l[0], m1l[1])])

# main vertical chain
for a, b in [("M1", "M2"), ("M2", "D1"), ("M4", "M5"), ("M5", "M6"), ("M6", "D2"), ("M7", "M8"), ("M8", "M10"), ("M10", "D3")]:
    x0, y0 = bottom(nodes[a]); x1, y1 = top(nodes[b]); arrow(x0, y0, x1, y1)
# D1 否 → M4
x0, y0 = bottom(d1); x1, y1 = top(nodes["M4"]); arrow(x0, y0, x1, y1)
# D1 是 → R1 / R2
for rid, txt in (("R1", "是"), ("R2", "是")):
    r = nodes[rid]
    dx, dy = d1[2], (d1[1] + d1[3]) // 2
    # route: right from diamond to x=RX0-18, then to the box's left-middle
    ex = RX0 - 18
    ry = (r[1] + r[3]) // 2
    polyline([(dx, dy), (ex, dy), (ex, ry), (r[0], ry)])
# R1 / R2 rejoin M4
m4r = mid_right(nodes["M4"])
r1, r2 = nodes["R1"], nodes["R2"]
polyline([(r1[2], (r1[1] + r1[3]) // 2), (W - 14, (r1[1] + r1[3]) // 2), (W - 14, m4r[1] - 4), (m4r[0], m4r[1] - 4)])
polyline([(bottom(r2)[0], r2[3]), (bottom(r2)[0], m4r[1] + 6), (m4r[0], m4r[1] + 6)])
# D2 是 → M7 ; 否 → R3 → M10
arrow(*bottom(d2), *top(nodes["M7"]))
label(CX + 10, (d2[3] + nodes["M7"][1]) // 2 - 8, "是")
r3 = nodes["R3"]; m10r = mid_right(nodes["M10"])
dx, dy = d2[2], (d2[1] + d2[3]) // 2
ex = RX0 - 18; ry = (r3[1] + r3[3]) // 2
polyline([(dx, dy), (ex, dy), (ex, ry), (r3[0], ry)])
polyline([(bottom(r3)[0], r3[3]), (bottom(r3)[0], m10r[1]), (m10r[0], m10r[1])])
# D3 否 → M11 ; 是 → loop back to M2
arrow(*bottom(nodes["D3"]), *top(nodes["M11"]))
label(CX + 10, (nodes["D3"][3] + nodes["M11"][1]) // 2 - 8, "否")
d3l = mid_left(nodes["D3"]); m2l = mid_left(nodes["M2"]); lx = MX0 - 44
polyline([(d3l[0], d3l[1]), (lx, d3l[1]), (lx, m2l[1]), (m2l[0], m2l[1])])
label(lx - 92, (m2l[1] + d3l[1]) // 2 - 8, "是：再来一轮")
# D1 否 label
label(CX + 10, (d1[3] + nodes["M4"][1]) // 2 - 8, "否（运行中 / 被抢占）")

# ---- nodes ----
for tid, (x0, y0, x1, y1, lines) in trig.items():
    box(x0, y0, x1, y1, lines, TRIG_FILL, TRIG_LINE)
for nid, (x0, y0, x1, y1, lines, kind) in nodes.items():
    if kind == "diamond":
        diamond(x0, y0, x1, y1, lines)
    elif nid.startswith("R"):
        box(x0, y0, x1, y1, lines, SIDE_FILL, SIDE_LINE, rx=8)
    else:
        box(x0, y0, x1, y1, lines, MAIN_FILL, MAIN_LINE)

# legend
ly = H - 44
svg.append(f'<text x="40" y="{ly+12}" font-size="13" fill="#595959">白框：主线节点　黄菱形：判断　灰框：分支动作　绿框：调度时机（触发 schedule 的三条路径）</text>\n')
if HAVE_PIL:
    fl = ImageFont.truetype(FONT_PATH, 13 * SCALE)
    draw.text((40 * SCALE, ly * SCALE), "白框：主线节点　黄菱形：判断　灰框：分支动作　绿框：调度时机（触发 schedule 的三条路径）", font=fl, fill=(0x59, 0x59, 0x59))

svg.append("</svg>\n")
os.makedirs(OUT_DIR, exist_ok=True)
svg_path = os.path.join(OUT_DIR, "流程图.svg")
open(svg_path, "w", encoding="utf-8").write("".join(svg))
print("SVG:", svg_path, "| 画布:", W, "x", H)
if HAVE_PIL:
    png_path = os.path.join(OUT_DIR, "流程图.png")
    img.save(png_path, optimize=True)
    print("PNG:", png_path, "| 像素:", W * SCALE, "x", H * SCALE, "| 字体:", FONT_PATH)
else:
    print("Pillow 或中文字体不可用，只生成了 SVG")
