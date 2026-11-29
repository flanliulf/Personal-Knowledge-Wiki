#!/usr/bin/env python3
"""正文 Markdown 源的一致性检查（只读，只用标准库）。

用法:
    lint_sources.py --config build.json
    lint_sources.py --src-dir DIR --chapters ch1.md ch2.md ...
    lint_sources.py --config build.json --numbers            # 另列“带单位的数字”索引，供跨章节核对
    lint_sources.py --config build.json --forbid 待确认 TBD   # 用自己的词表替换默认词表
    lint_sources.py --config build.json --also-forbid <品牌词> # 在默认词表之外再加词（去品牌时查品牌词）

检查项：
  1. 悬空引用：正文写了“第 2.5.2 节”“第 3 章”“图 2-3”“附录一”，但源里没有对应的标题或图题。
  2. 图：图片文件是否存在；图号在章内是否按出现顺序递增；有图题但正文没引用的图。
  3. 禁用词：客户正文里出现“待确认”“TODO”等内部口吻的词（默认词表可用 --forbid 覆盖，--also-forbid 追加）。
     英文词不分大小写。正文引用的图如果旁边有 archify 图源（<图所在目录>/src/<图文件名>/candidate.json），
     图源里的文字也一并查。
  4. 表格：同一张表各行列数是否一致。
加 --numbers 时另外把“数字 + 单位”按单位和数值归并列出所在位置，供人工核对同一个量在各章是否
一致（台数、天数、分钟等）；这份索引本身不做判断，返回码仍只由上面四项检查决定。

有问题返回 1，否则返回 0。检查不到的：数字之间的算术关系、图内文字与正文是否一致，仍靠人工。
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

DEFAULT_FORBID = ['待确认', '待核实', '待核定', '待定', '待补充', 'TODO', 'TBD', 'FIXME', '内部核实', '须核对', '应验证', '？？', '??']
UNITS = ['台', '核', '天', '个月', '年', '分钟', '小时', '秒', '笔/秒', '万', 'GB', 'TB', 'G', 'MB', 'KB', '次', '条', '个', '项', '张', '%']


def load(src_dir, chapters):
    files = []
    for name in chapters:
        f = Path(src_dir) / name
        if not f.exists():
            files.append((name, f, None))
            continue
        files.append((name, f, f.read_text(encoding='utf-8').split('\n')))
    return files


def iter_text_lines(lines):
    """跳过代码块和 HTML 注释，产出 (行号, 文本)。"""
    in_code = in_comment = False
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith('```'):
            in_code = not in_code
            continue
        if in_code:
            continue
        if in_comment:
            if '-->' in s:
                in_comment = False
            continue
        if s.startswith('<!--'):
            if '-->' not in s:
                in_comment = True
            continue
        yield i, line


def main():
    ap = argparse.ArgumentParser(description='正文 Markdown 源一致性检查。')
    ap.add_argument('--config', help='build_docx.py 用的同一份配置')
    ap.add_argument('--src-dir')
    ap.add_argument('--chapters', nargs='+')
    ap.add_argument('--forbid', nargs='*', help='不应出现在客户正文里的词；不给用默认词表，给空则跳过该检查')
    ap.add_argument('--also-forbid', nargs='*', default=[], help='在词表之外追加的词，例如去品牌时的公司名、产品名')
    ap.add_argument('--numbers', action='store_true', help='列出带单位的数字索引')
    args = ap.parse_args()
    src_dir, chapters = args.src_dir, args.chapters
    if args.config:
        cpath = Path(args.config).resolve()
        cfg = json.loads(cpath.read_text(encoding='utf-8'))
        src_dir = src_dir or str((cpath.parent / cfg.get('src_dir', '.')).resolve())
        chapters = chapters or cfg.get('chapters')
    if not src_dir or not chapters:
        print('错误：需要 --config，或同时给 --src-dir 和 --chapters。', file=sys.stderr)
        return 2
    forbid = list(DEFAULT_FORBID if args.forbid is None else args.forbid) + list(args.also_forbid or [])
    forbid = [w for w in forbid if w]
    fig_sources = []

    files = load(src_dir, chapters)
    problems, notes = [], []
    sections, chapters_no, appendices = set(), set(), set()
    fig_defs, fig_order = {}, defaultdict(list)
    for name, f, lines in files:
        if lines is None:
            problems.append('%s：文件不存在' % name)
            continue
        for i, line in iter_text_lines(lines):
            s = line.strip()
            m = re.match(r'^(#{1,6})\s+(.*)$', s)
            if m:
                title = m.group(2)
                n = re.match(r'^(\d+(?:\.\d+)*)[.．、]?\s', title + ' ')
                if n:
                    sections.add(n.group(1))
                    if len(m.group(1)) == 1:
                        chapters_no.add(n.group(1))
                a = re.match(r'^(附录\s*[一二三四五六七八九十\dA-Z]+)', title)
                if a:
                    appendices.add(re.sub(r'\s', '', a.group(1)))
            m = re.match(r'^!\[(.*?)\]\((.*?)\)', s)
            if m:
                alt, path = m.group(1), m.group(2)
                if not (f.parent / path).exists():
                    problems.append('%s:%d 图片文件不存在：%s' % (name, i, path))
                img = f.parent / path
                cand = img.parent / 'src' / img.stem / 'candidate.json'
                if cand.exists():
                    fig_sources.append((path, cand))
                g = re.match(r'^图\s*(\d+)\s*[-‐–.]\s*(\d+)', alt)
                if g:
                    key = '%s-%s' % g.groups()
                    if key in fig_defs:
                        problems.append('%s:%d 图号重复：图 %s（已在 %s 出现）' % (name, i, key, fig_defs[key]))
                    fig_defs[key] = '%s:%d' % (name, i)
                    fig_order[g.group(1)].append((int(g.group(2)), '%s:%d' % (name, i)))
                else:
                    notes.append('%s:%d 图题没有“图 章-序”编号：%s' % (name, i, alt[:30]))
    for chap, seq in fig_order.items():
        nums = [n for n, _ in seq]
        if nums != sorted(nums):
            problems.append('第 %s 章的图号没有按出现顺序递增：%s'
                            % (chap, '、'.join('图 %s-%d（%s）' % (chap, n, loc) for n, loc in seq)))
        elif nums and nums != list(range(1, len(nums) + 1)):
            problems.append('第 %s 章的图号不连续：%s' % (chap, '、'.join('图 %s-%d' % (chap, n) for n in nums)))

    fig_refs = set()
    number_index = defaultdict(lambda: defaultdict(list))
    unit_re = re.compile(r'(?<![\w.])(\d[\d,]*(?:\.\d+)?)\s*(%s)(?![A-Za-z])' % '|'.join(re.escape(u) for u in sorted(UNITS, key=len, reverse=True)))
    for name, f, lines in files:
        if lines is None:
            continue
        table_cols, table_start = None, None
        for i, line in iter_text_lines(lines):
            s = line.strip()
            if s.startswith('|'):
                cols = len(re.split(r'(?<!\\)\|', s.strip('|')))
                if table_cols is None:
                    table_cols, table_start = cols, i
                elif cols != table_cols:
                    problems.append('%s:%d 表格这一行有 %d 列，表头（第 %d 行）是 %d 列' % (name, i, cols, table_start, table_cols))
            else:
                table_cols = None
            if re.match(r'^!\[', s) or re.match(r'^#{1,6}\s', s):
                continue
            where = '%s:%d' % (name, i)
            for m in re.finditer(r'第\s*(\d+(?:\.\d+)+)\s*节', s):
                if m.group(1) not in sections:
                    problems.append('%s 引用了不存在的小节：第 %s 节' % (where, m.group(1)))
            for m in re.finditer(r'§\s*(\d+(?:\.\d+)*)', s):
                if m.group(1) not in sections:
                    problems.append('%s 引用了不存在的小节：§%s' % (where, m.group(1)))
            for m in re.finditer(r'第\s*(\d+)\s*章', s):
                if m.group(1) not in chapters_no:
                    problems.append('%s 引用了不存在的章：第 %s 章' % (where, m.group(1)))
            for m in re.finditer(r'图\s*(\d+)\s*[-‐–]\s*(\d+)', s):
                key = '%s-%s' % m.groups()
                fig_refs.add(key)
                if key not in fig_defs:
                    problems.append('%s 引用了不存在的图：图 %s' % (where, key))
            for m in re.finditer(r'附录\s*([一二三四五六七八九十\dA-Z]+)', s):
                if ('附录' + m.group(1)) not in appendices:
                    problems.append('%s 引用了不存在的附录：附录%s' % (where, m.group(1)))
            low = s.lower()
            for w in forbid:
                if w.lower() in low:
                    problems.append('%s 出现禁用词“%s”：%s' % (where, w, s[:60]))
            if args.numbers:
                for m in unit_re.finditer(s):
                    number_index[m.group(2)][m.group(1).replace(',', '')].append(where)
    for path, cand in fig_sources:
        low = cand.read_text(encoding='utf-8', errors='replace').lower()
        for w in forbid:
            if w.lower() in low:
                problems.append('图源 %s 里出现禁用词“%s”（改图源后重新出图）' % (cand.parent.name + '/' + cand.name, w))
    for key, where in sorted(fig_defs.items()):
        if key not in fig_refs:
            notes.append('%s 图 %s 有图题但正文没有引用（每张图应在正文里点名并说明能读出什么）' % (where, key))

    print('检查了 %d 个文件：小节 %d 个，图 %d 张，图源 %d 份。' % (sum(1 for _, _, l in files if l is not None), len(sections), len(fig_defs), len(fig_sources)))
    for p in problems:
        print('问题：' + p)
    for n in notes:
        print('提示：' + n)
    if args.numbers:
        print('\n带单位的数字索引（同一单位下同一数值出现在哪些位置；只出现一次的数值最值得回头核对来源）：')
        for unit in sorted(number_index):
            print('【%s】' % unit)
            for val in sorted(number_index[unit], key=lambda v: float(v)):
                locs = number_index[unit][val]
                shown = '、'.join(locs[:6]) + (' 等 %d 处' % len(locs) if len(locs) > 6 else '')
                print('  %s %s：%s' % (val, unit, shown))
    print('结论：%s' % ('发现 %d 个问题' % len(problems) if problems else '未发现问题（算术关系与图文一致性仍需人工核对）'))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
