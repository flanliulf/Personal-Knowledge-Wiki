#!/usr/bin/env python3
"""生成 Word 后的核对（只读，只用标准库）。

用法:
    verify_docx.py <out.docx> --config build.json                 # 与 Markdown 源对数
    verify_docx.py <out.docx> --src-dir DIR --chapters a.md b.md
    verify_docx.py <out.docx> --expect-figures 13 --expect-tables 72
    verify_docx.py <out.docx> --compare <另一份.docx>             # 与已有成品比计数
    verify_docx.py <out.docx> --forbid <品牌词> <英文写法>        # 去品牌时查正文、页眉页脚和文档属性

核对项：图数、表数（正文表 + 模板保留的前置表）、批注与修订痕迹是否清零、是否残留“图待插入”
占位、目录域是否存在、各级标题数。任何一项不符返回 1。

本脚本核对的是文件结构，不等于在 Word / WPS 里看过版式：目录更新、分页、表格折行、图片清晰度
仍需人工打开确认，并在交付说明里如实写明是否做过。
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
REV_TAGS = ('ins', 'del', 'moveFrom', 'moveTo', 'rPrChange', 'pPrChange', 'tblPrChange', 'tcPrChange', 'trPrChange', 'sectPrChange')


def docx_facts(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if not n.endswith('/')]
        root = ET.fromstring(z.read('word/document.xml'))
        body = root.find(W + 'body')
        style_names = {}
        if 'word/styles.xml' in names:
            for st in ET.fromstring(z.read('word/styles.xml')).iter(W + 'style'):
                n = st.find(W + 'name')
                style_names[st.get(W + 'styleId')] = (n.get(W + 'val') if n is not None else '') or ''
        headings = {}
        for p in body.iter(W + 'p'):
            ps = p.find(W + 'pPr/' + W + 'pStyle')
            if ps is None:
                continue
            m = re.fullmatch(r'(?:heading|标题)\s*(\d)', style_names.get(ps.get(W + 'val'), '').strip().lower())
            if m and ''.join(t.text or '' for t in p.iter(W + 't')).strip():
                headings['h' + m.group(1)] = headings.get('h' + m.group(1), 0) + 1
        comments = 0
        other_rev = 0
        for n in names:
            base = n.rsplit('/', 1)[-1]
            if re.fullmatch(r'comments\w*\.xml', base):
                croot = ET.fromstring(z.read(n))
                comments += sum(1 for c in croot if c.tag.endswith('}comment'))
            elif n.startswith('word/') and n.endswith('.xml') and n != 'word/document.xml' and \
                    re.match(r'word/(header|footer|footnotes|endnotes)', n):
                r = ET.fromstring(z.read(n))
                other_rev += sum(1 for t in REV_TAGS for _ in r.iter(W + t))
        text = ''.join(t.text or '' for t in body.iter(W + 't'))
        instr = ''.join(t.text or '' for t in body.iter(W + 'instrText'))
        settings = z.read('word/settings.xml').decode('utf-8', 'replace') if 'word/settings.xml' in names else ''
        return {
            'figures': sum(1 for _ in body.iter(W + 'drawing')) + sum(1 for _ in body.iter(W + 'pict')),
            'tables': sum(1 for _ in body.iter(W + 'tbl')),
            'top_level_tables': sum(1 for c in body if c.tag == W + 'tbl'),
            'comments': comments,
            'comment_refs': sum(1 for t in ('commentReference', 'commentRangeStart', 'commentRangeEnd') for _ in body.iter(W + t)),
            'revisions': sum(1 for t in REV_TAGS for _ in body.iter(W + t)) + other_rev,
            'track_revisions_on': '<w:trackRevisions' in settings,
            'placeholders': len(re.findall(r'【图待插入', text)),
            'toc_field': bool(re.search(r'\bTOC\b', instr)),
            'headings': dict(sorted(headings.items())),
        }


def forbidden_scan(path):
    """取出正文、页眉页脚、文档属性三处的纯文字，供禁用词检查。"""
    out = {'正文': '', '页眉页脚': '', '文档属性': ''}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n.endswith('/') or not n.endswith('.xml'):
                continue
            if n == 'word/document.xml':
                key = '正文'
            elif re.match(r'word/(header|footer|footnotes|endnotes)\d*\.xml', n):
                key = '页眉页脚'
            elif n.startswith('docProps/'):
                key = '文档属性'
            else:
                continue
            root = ET.fromstring(z.read(n))
            out[key] += ' ' + ' '.join((el.text or '') for el in root.iter() if el.text)
    return out


def md_facts(src_dir, chapters):
    figs = tables = 0
    heads = {}
    missing = []
    for name in chapters:
        f = Path(src_dir) / name
        if not f.exists():
            missing.append(name)
            continue
        in_code = in_table = False
        for line in f.read_text(encoding='utf-8').split('\n'):
            s = line.strip()
            if s.startswith('```'):
                in_code = not in_code
                in_table = False
                continue
            if in_code:
                continue
            if s.startswith('|'):
                if not in_table:
                    tables += 1
                in_table = True
                continue
            in_table = False
            if re.match(r'^!\[.*?\]\(.*?\)', s):
                figs += 1
            m = re.match(r'^(#{1,6})\s+\S', s)
            if m:
                k = 'h%d' % min(len(m.group(1)), 4)
                heads[k] = heads.get(k, 0) + 1
    return {'figures': figs, 'tables': tables, 'headings': dict(sorted(heads.items())), 'missing': missing}


def main():
    ap = argparse.ArgumentParser(description='核对生成的 docx：图数、表数、批注与修订清零。')
    ap.add_argument('docx')
    ap.add_argument('--config', help='build_docx.py 用的同一份配置，用来读取 src_dir 和 chapters')
    ap.add_argument('--src-dir')
    ap.add_argument('--chapters', nargs='+')
    ap.add_argument('--expect-figures', type=int)
    ap.add_argument('--expect-tables', type=int, help='文档内表格总数（含模板保留的版本表等）')
    ap.add_argument('--compare', help='另一份 docx，比较图数、表数、标题数')
    ap.add_argument('--forbid', nargs='+', default=[], help='不应出现的词（如去品牌时的公司名、产品名），英文不分大小写')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()
    if not Path(args.docx).is_file():
        print('错误：找不到 %s' % args.docx, file=sys.stderr)
        return 2
    facts = docx_facts(args.docx)
    problems, notes = [], []

    src_dir, chapters = args.src_dir, args.chapters
    if args.config:
        cpath = Path(args.config).resolve()
        cfg = json.loads(cpath.read_text(encoding='utf-8'))
        src_dir = src_dir or str((cpath.parent / cfg.get('src_dir', '.')).resolve())
        chapters = chapters or cfg.get('chapters')
    md = None
    if src_dir and chapters:
        md = md_facts(src_dir, chapters)
        if md['missing']:
            problems.append('Markdown 源缺章节文件：%s' % ' '.join(md['missing']))
        if facts['figures'] != md['figures']:
            problems.append('图数不符：Word %d 张，Markdown 源 %d 张。' % (facts['figures'], md['figures']))
        front = facts['tables'] - md['tables']
        if front < 0:
            problems.append('表数不符：Word %d 张，少于 Markdown 源的 %d 张。' % (facts['tables'], md['tables']))
        else:
            notes.append('表格 %d 张 = Markdown 源 %d 张 + 模板保留 %d 张。模板保留的应是封面后的版本历史表等，'
                         '数目可对照 docx_intake.py 对模板的计数或 build_docx.py --inspect 的保留范围；偏多说明旧正文没清干净。'
                         % (facts['tables'], md['tables'], front))
        for k in sorted(set(md['headings']) | set(facts['headings'])):
            a, b = facts['headings'].get(k, 0), md['headings'].get(k, 0)
            if k == 'h1':
                if a == b + 1:                          # 模板的“目录”标题常用一级标题样式
                    notes.append('h1 在 Word 里是 %d 个，比 Markdown 源多 1 个，按模板保留的“目录”标题计，视为一致。' % a)
                elif a != b:
                    problems.append('%s 标题数不符：Word %d，Markdown 源 %d。' % (k, a, b))
            elif a != b:
                problems.append('%s 标题数不符：Word %d，Markdown 源 %d。' % (k, a, b))
    if args.expect_figures is not None and facts['figures'] != args.expect_figures:
        problems.append('图数不符：Word %d 张，期望 %d 张。' % (facts['figures'], args.expect_figures))
    if args.expect_tables is not None and facts['tables'] != args.expect_tables:
        problems.append('表数不符：Word %d 张，期望 %d 张。' % (facts['tables'], args.expect_tables))
    other = None
    if args.compare:
        other = docx_facts(args.compare)
        same = True
        for k in ('figures', 'tables', 'headings'):
            if facts[k] != other[k]:
                same = False
                problems.append('与对照文件不一致：%s 本文件 %s，对照 %s。' % (k, facts[k], other[k]))
        if same:
            notes.append('与对照文件 %s 的图数、表数、各级标题数一致。' % Path(args.compare).name)
    if args.forbid:
        for where, text in forbidden_scan(args.docx).items():
            low = text.lower()
            for w in args.forbid:
                n = low.count(w.lower())
                if n:
                    problems.append('%s里出现禁用词“%s” %d 处。' % (where, w, n))
        notes.append('已按 %d 个禁用词检查正文、页眉页脚和文档属性；图片里的文字查不到，需看图源并目检。' % len(args.forbid))
    if facts['comments'] or facts['comment_refs']:
        problems.append('批注未清零：批注 %d 条，正文里的批注标记 %d 处。' % (facts['comments'], facts['comment_refs']))
    if facts['revisions']:
        problems.append('修订痕迹未清零：%d 处。' % facts['revisions'])
    if facts['track_revisions_on']:
        problems.append('文档仍开着“修订”开关（settings 里有 trackRevisions）。')
    if facts['placeholders']:
        problems.append('残留 %d 处“图待插入”占位，说明有图片文件缺失。' % facts['placeholders'])
    if not facts['toc_field']:
        notes.append('没有检测到目录域。如果模板不要目录可以忽略。')
    if facts['tables'] != facts['top_level_tables']:
        notes.append('有 %d 张表嵌在别的表里（表格总数按全部计）。' % (facts['tables'] - facts['top_level_tables']))

    if args.json:
        print(json.dumps({'docx': facts, 'markdown': md, 'compare': other, 'problems': problems, 'notes': notes},
                         ensure_ascii=False, indent=2))
    else:
        print('文件：%s' % args.docx)
        print('图 %d 张；表 %d 张；批注 %d 条；修订痕迹 %d 处；图占位 %d 处；目录域 %s；标题 %s'
              % (facts['figures'], facts['tables'], facts['comments'], facts['revisions'], facts['placeholders'],
                 '有' if facts['toc_field'] else '无', ' '.join('%s=%d' % kv for kv in facts['headings'].items())))
        for n in notes:
            print('说明：' + n)
        for p in problems:
            print('不符：' + p)
        print('结论：%s（仅结构核对；版式须在 Word / WPS 里打开确认）' % ('存在不符项' if problems else '结构核对通过'))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
