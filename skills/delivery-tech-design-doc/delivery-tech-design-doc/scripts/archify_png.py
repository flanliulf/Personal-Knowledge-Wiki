#!/usr/bin/env python3
"""把 archify 产物 HTML 里的主图导出为浅色底 PNG，并报告图中文字在 Word 版心宽度下的实际字号。

用法:
    archify_png.py <in.html> <out.png> [--scale 2] [--text-width-cm 14.65] [--min-pt 6.5]
    archify_png.py <in.html> --report [--text-width-cm 14.65]      # 只报告字号，不出图
    archify_png.py <in.html> <out.png> --font-scale 1.2            # 试验项：放大图内文字，出图后必须目检

做法：从 HTML 抽出主图 SVG 和样式，强制浅色主题和白底，用无界面 Chrome 按 SVG 原始尺寸截图。
字号报告：图插入 Word 时会缩到版心宽度，图里 N px 的字实际约为 N × 版心宽(pt) ÷ 画布宽(px) 磅。
低于 --min-pt 的会给出警告和可接受的最大画布宽度，据此回到图源调整布局（纵向分层、拆图、
减少并排节点），而不是指望读者放大。默认只警告、返回 0；加 --strict 时偏小返回 1。
估算按“图占满版心宽度”计：裁掉白边后实际会略大，图太高被按页高缩小时实际会更小。

依赖 Google Chrome 或 Chromium。找不到时用 --chrome 指定可执行文件路径，或设置环境变量 CHROME。
只用标准库。
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

CHROME_CANDIDATES = (
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'msedge',
)


def find_chrome(explicit=None):
    for cand in ([explicit] if explicit else []) + [os.environ.get('CHROME')] + list(CHROME_CANDIDATES):
        if not cand:
            continue
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
        found = shutil.which(cand)
        if found:
            return found
    return None


def extract(html):
    """返回 (html 开始标签, 容器开始标签, 样式, svg, 宽, 高)。"""
    i = html.find('<svg viewBox')
    if i < 0:
        m = re.search(r'<svg\b[^>]*\bviewBox=', html)
        i = m.start() if m else -1
    if i < 0:
        raise ValueError('HTML 里没有带 viewBox 的 <svg>，不是 archify 的成品页面？')
    j = html.find('</svg>', i)
    if j < 0:
        raise ValueError('主图 <svg> 没有闭合标签。')
    svg = html[i:j + 6]
    m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)\s*"', svg)
    if not m:
        raise ValueError('读不出主图的 viewBox 尺寸。')
    w, h = float(m.group(1)), float(m.group(2))
    styles = ''.join(re.findall(r'<style[^>]*>.*?</style>', html, re.S))
    tag = re.search(r'<html[^>]*>', html)
    html_tag = tag.group(0) if tag else '<html>'
    html_tag = re.sub(r'data-theme="[^"]*"', 'data-theme="light"', html_tag)
    if 'data-theme=' not in html_tag:
        html_tag = html_tag[:-1] + ' data-theme="light">'
    cont = re.search(r'<div class="diagram-container"[^>]*>', html)
    return html_tag, (cont.group(0) if cont else '<div class="diagram-container">'), styles, svg, w, h


def font_sizes(svg):
    """SVG 文字的字号分布（px）。只统计带 font-size 属性的 <text>/<tspan>。"""
    sizes = Counter()
    for m in re.finditer(r'<(?:text|tspan)\b[^>]*?\bfont-size="([\d.]+)(?:px)?"', svg):
        sizes[float(m.group(1))] += 1
    return sizes


def scale_fonts(svg, factor):
    def repl(m):
        return '%sfont-size="%s"' % (m.group(1), ('%.2f' % (float(m.group(2)) * factor)).rstrip('0').rstrip('.'))
    return re.sub(r'(<(?:text|tspan)\b[^>]*?\b)font-size="([\d.]+)(?:px)?"', repl, svg)


def legibility(sizes, canvas_w, text_width_cm, min_pt):
    pt_per_px = text_width_cm / 2.54 * 72 / canvas_w
    lines, worst = [], None
    for px, n in sorted(sizes.items()):
        pt = px * pt_per_px
        lines.append('  %4.1f px × %-3d处 → %.1f pt%s' % (px, n, pt, '  ← 偏小' if pt < min_pt else ''))
        worst = pt if worst is None else min(worst, pt)
    return pt_per_px, lines, worst


def main():
    ap = argparse.ArgumentParser(description='archify HTML → 浅色 PNG，并报告版心宽度下的实际字号。')
    ap.add_argument('html')
    ap.add_argument('png', nargs='?')
    ap.add_argument('--scale', default='2', help='设备像素比，默认 2（两倍分辨率）')
    ap.add_argument('--text-width-cm', type=float, default=14.65,
                    help='Word 版心宽度（cm）。用 build_docx.py --inspect 读模板得到，默认 14.65')
    ap.add_argument('--min-pt', type=float, default=6.5, help='可接受的最小实际字号（磅），默认 6.5')
    ap.add_argument('--font-scale', type=float, default=1.0,
                    help='试验项：把图内文字字号乘以该系数。节点框不会跟着变大，文字可能溢出或重叠，出图后必须逐张目检')
    ap.add_argument('--report', action='store_true', help='只报告字号，不出图')
    ap.add_argument('--strict', action='store_true', help='有文字低于 --min-pt 时返回 1（默认只警告，返回 0）')
    ap.add_argument('--chrome', help='Chrome / Chromium 可执行文件路径')
    args = ap.parse_args()

    src = Path(args.html)
    if not src.is_file():
        print('错误：找不到 %s' % src, file=sys.stderr)
        return 2
    try:
        html_tag, cont, styles, svg, w, h = extract(src.read_text(encoding='utf-8'))
    except ValueError as e:
        print('错误：%s' % e, file=sys.stderr)
        return 2
    if args.font_scale != 1.0:
        svg = scale_fonts(svg, args.font_scale)
    sizes = font_sizes(svg)
    pt_per_px, lines, worst = legibility(sizes, w, args.text_width_cm, args.min_pt)
    print('%s：画布 %d × %d px；插入 %.2f cm 版心后 1 px ≈ %.2f pt' % (src.name, w, h, args.text_width_cm, pt_per_px))
    if lines:
        print('\n'.join(lines))
    else:
        print('  （没读到带 font-size 属性的文字，无法估算字号）')
    small = worst is not None and worst < args.min_pt
    if small:
        smallest = min(sizes)
        print('  警告：最小实际字号 %.1f pt，低于 %.1f pt。要让最小的 %.1f px 文字达到 %.1f pt，画布宽度须不超过 %d px（现为 %d px）。'
              % (worst, args.min_pt, smallest, args.min_pt, int(smallest * args.text_width_cm / 2.54 * 72 / args.min_pt), w))
    if args.report:
        return 1 if (small and args.strict) else 0
    if not args.png:
        print('错误：没有给输出 PNG 路径（或加 --report 只看字号）。', file=sys.stderr)
        return 2
    chrome = find_chrome(args.chrome)
    if not chrome:
        print('错误：找不到 Chrome / Chromium。安装后重试，或用 --chrome 指定可执行文件路径。', file=sys.stderr)
        return 2
    out = os.path.abspath(args.png)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    page = ('<!doctype html>%s<head><meta charset="utf-8">%s'
            '<style>html,body{margin:0;padding:0;background:#fff!important;overflow:hidden}'
            '.diagram-container{margin:0!important;padding:0!important;border:0!important;box-shadow:none!important;'
            'width:%spx;height:%spx;max-width:none!important;background:#fff!important}'
            '.diagram-container svg{width:%spx!important;height:%spx!important;display:block}</style></head>'
            '<body>%s%s</div></body></html>') % (html_tag, styles, w, h, w, h, cont, svg)
    tmp = tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8')
    tmp.write(page)
    tmp.close()
    try:
        subprocess.run([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars',
                        '--force-device-scale-factor=%s' % args.scale,
                        '--window-size=%d,%d' % (int(w), int(h)), '--virtual-time-budget=3000',
                        '--screenshot=%s' % out, 'file://' + tmp.name],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        print('错误：Chrome 截图失败（%s）。' % e, file=sys.stderr)
        return 2
    finally:
        os.unlink(tmp.name)
    if not os.path.isfile(out):
        print('错误：Chrome 没有写出 %s。' % out, file=sys.stderr)
        return 2
    print('已导出：%s（%s 倍分辨率）' % (out, args.scale))
    if args.font_scale != 1.0:
        print('注意：用了 --font-scale %s，请逐张目检文字有没有溢出节点框或互相重叠。' % args.font_scale)
    return 1 if (small and args.strict) else 0


if __name__ == '__main__':
    sys.exit(main())
