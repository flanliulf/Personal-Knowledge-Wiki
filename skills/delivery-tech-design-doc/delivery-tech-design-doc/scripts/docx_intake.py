#!/usr/bin/env python3
"""接收客户或己方 docx 后的核验与批注提取（只读，只用标准库）。

用法:
    docx_intake.py <a.docx> [b.docx ...]                     # 指纹与计数
    docx_intake.py <评审稿.docx> --ledger ledger.md          # 另存批注对账表骨架（Markdown）
    docx_intake.py <评审稿.docx> --insertions inserted.md    # 另存修订插入的正文（客户直接写进正文的意见）
    docx_intake.py <评审稿.docx> --extract-media DIR         # 导出文档内嵌图片（客户参考图）
    docx_intake.py <a.docx> --json                           # 机器可读

输出每份文件的 SHA-256、大小、批注条数、修订插入/删除处数、表格数、内嵌图片数、各级标题数。
对账表骨架按批注 id 列出所在章节、锚定原文和意见原文，“处理方式”“落点”留空待填。
默认不输出批注人姓名（属于客户人员信息）；确需区分时加 --with-author。
"""
import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def heading_styles(z):
    """样式 id -> 标题级别（1 起）。按样式名和大纲级别判断。"""
    levels = {}
    try:
        root = ET.fromstring(z.read('word/styles.xml'))
    except KeyError:
        return levels
    for st in root.iter(W + 'style'):
        if st.get(W + 'type') != 'paragraph':
            continue
        sid = st.get(W + 'styleId')
        name_el = st.find(W + 'name')
        name = (name_el.get(W + 'val') if name_el is not None else '') or ''
        if name.lower().startswith('toc') or name.startswith('目录'):
            continue
        m = re.fullmatch(r'(?:heading|标题)\s*(\d)', name.strip().lower())
        if m:
            levels[sid] = int(m.group(1))
            continue
        ol = st.find(W + 'pPr/' + W + 'outlineLvl')
        if ol is not None and ol.get(W + 'val', '').isdigit() and int(ol.get(W + 'val')) < 9:
            levels[sid] = int(ol.get(W + 'val')) + 1
    return levels


def visible_text(el):
    """段落或片段的可见文字：含修订插入，不含修订删除。"""
    return ''.join(t.text or '' for t in el.iter(W + 't'))


def read_comments(z):
    out = {}
    try:
        root = ET.fromstring(z.read('word/comments.xml'))
    except KeyError:
        return out
    for c in root.iter(W + 'comment'):
        paras = [visible_text(p).strip() for p in c.iter(W + 'p')]
        out[c.get(W + 'id')] = {
            'author': c.get(W + 'author') or '',
            'date': (c.get(W + 'date') or '')[:10],
            'text': ' / '.join(p for p in paras if p),
        }
    return out


def walk_document(z, levels):
    """按文档顺序收集：批注锚点、修订插入的段落、各级标题数。"""
    root = ET.fromstring(z.read('word/document.xml'))
    body = root.find(W + 'body')
    anchors, order, inserted = {}, [], []
    heading_count = {}
    current = '（正文前）'
    open_ids = {}
    row_of = {}                                 # 段落 -> 所在的最内层表格行
    for tr in body.iter(W + 'tr'):
        for p in tr.iter(W + 'p'):
            row_of[p] = tr
    row_items = {}
    for p in body.iter(W + 'p'):
        ps = p.find(W + 'pPr/' + W + 'pStyle')
        sid = ps.get(W + 'val') if ps is not None else None
        text = visible_text(p).strip()
        if sid in levels and text:
            if not text.replace(' ', '') in ('目录', 'Contents'):
                current = text
                heading_count[levels[sid]] = heading_count.get(levels[sid], 0) + 1
        ins_text = ''.join(visible_text(i) for i in p.iter(W + 'ins')).strip()
        if ins_text and p in row_of:            # 表格里的插入按行归并，避免示例表被拆成零散单元格
            tr = row_of[p]
            if id(tr) not in row_items:
                row_items[id(tr)] = {'heading': current, 'cells': [], 'kind': '表内'}
                inserted.append(row_items[id(tr)])
            row_items[id(tr)]['cells'].append(ins_text)
        elif ins_text:
            kind = '标题' if sid in levels else ('整段' if ins_text == text else '段内')
            inserted.append({'heading': current, 'text': ins_text, 'kind': kind})
        for el in p.iter():
            tag = el.tag
            if tag == W + 'commentRangeStart':
                cid = el.get(W + 'id')
                open_ids[cid] = []
                anchors.setdefault(cid, {'heading': current, 'anchor': ''})
                if cid not in order:
                    order.append(cid)
            elif tag == W + 't':
                for buf in open_ids.values():
                    buf.append(el.text or '')
            elif tag == W + 'commentRangeEnd':
                cid = el.get(W + 'id')
                if cid in open_ids:
                    anchors[cid]['anchor'] = ''.join(open_ids.pop(cid)).strip()
            elif tag == W + 'commentReference':
                cid = el.get(W + 'id')
                if cid not in anchors:
                    anchors[cid] = {'heading': current, 'anchor': text}
                    order.append(cid)
                elif not anchors[cid]['anchor']:
                    anchors[cid]['anchor'] = text
    for cid, buf in open_ids.items():           # 没有闭合标记的范围
        anchors[cid]['anchor'] = ''.join(buf).strip()
    for it in inserted:
        if 'cells' in it:
            it['text'] = ' | '.join(it.pop('cells'))
    return root, anchors, order, inserted, heading_count


def inspect(path):
    info = {'file': str(path), 'sha256': sha256(path), 'bytes': Path(path).stat().st_size}
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if not n.endswith('/')]       # 跳过目录项
        levels = heading_styles(z)
        comments = read_comments(z)
        root, anchors, order, inserted, heading_count = walk_document(z, levels)
        media = [n for n in names if n.startswith('word/media/')]
        info.update({
            'comments': len(comments),
            'comments_anchored': sum(1 for c in comments if c in anchors),
            'revision_insertions': sum(1 for _ in root.iter(W + 'ins')),
            'revision_deletions': sum(1 for _ in root.iter(W + 'del')),
            'tables': sum(1 for _ in root.iter(W + 'tbl')),
            'drawings': sum(1 for _ in root.iter(W + 'drawing')) + sum(1 for _ in root.iter(W + 'pict')),
            'media_files': len(media),
            'headings': {('h%d' % k): v for k, v in sorted(heading_count.items())},
        })
        rows = []
        for cid in sorted(comments, key=lambda c: (order.index(c) if c in order else 10 ** 6, int(c) if c.isdigit() else 0)):
            a = anchors.get(cid, {'heading': '（未定位）', 'anchor': ''})
            rows.append(dict(id=cid, heading=a['heading'], anchor=a['anchor'], **comments[cid]))
        info['_rows'], info['_inserted'], info['_media'] = rows, inserted, media
    return info


def cell(s, limit=None):
    s = re.sub(r'\s+', ' ', s or '').replace('|', '\\|')
    if limit and len(s) > limit:
        s = s[:limit] + '…'
    return s


def write_ledger(info, out, with_author):
    lines = ['# 批注对账表骨架（Comment Ledger Skeleton）', '',
             '来源文件 SHA-256：`%s`。共 %d 条批注，其中 %d 条可定位到正文。“处理方式”“落点”待填；'
             '同一条意见涉及多处时在落点列逐一写出。' % (info['sha256'], info['comments'], info['comments_anchored']), '']
    head = ['ID', '所在章节', '锚定原文', '客户意见原文'] + (['批注人'] if with_author else []) + ['处理方式', '落点']
    lines.append('| ' + ' | '.join(head) + ' |')
    lines.append('|' + '|'.join(['---:'] + ['---'] * (len(head) - 1)) + '|')
    for r in info['_rows']:
        row = [r['id'], cell(r['heading'], 30), cell(r['anchor'], 40), cell(r['text'])]
        if with_author:
            row.append(cell(r['author']))
        lines.append('| ' + ' | '.join(row + ['', '']) + ' |')
    Path(out).write_text('\n'.join(lines) + '\n', encoding='utf-8')


def write_insertions(info, out, min_len):
    lines = ['# 修订插入的正文（Tracked Insertions）', '',
             '来源文件 SHA-256：`%s`。下列文字以修订方式写入正文，可能是客户直接补充的要求、示例表或提问，'
             '需要和批注一样逐项对账。标记含义：整段＝整段新增；段内＝在原有段落里插入；标题＝新增或改过的标题；'
             '表内＝表格里同一行的插入，各单元格用竖线隔开。段落类只列不少于 %d 个字符的插入，表内和标题全部列出。'
             '客户写在文档末尾的总体要求会归在最后一个标题下面。' % (info['sha256'], min_len), '']
    last = None
    n = 0
    for it in info['_inserted']:
        if it['kind'] in ('整段', '段内') and len(it['text']) < min_len:
            continue
        if it['heading'] != last:
            lines += ['', '## ' + it['heading'], '']
            last = it['heading']
        lines.append('- （%s）%s' % (it['kind'], re.sub(r'\s+', ' ', it['text'])))
        n += 1
    lines.insert(3, '共 %d 处。' % n)
    Path(out).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return n


def main():
    ap = argparse.ArgumentParser(description='docx 接收核验与批注提取（只读）。')
    ap.add_argument('files', nargs='+')
    ap.add_argument('--ledger', help='把第一份文件的批注写成对账表骨架（Markdown）')
    ap.add_argument('--insertions', help='把第一份文件里修订插入的正文写成清单（Markdown）')
    ap.add_argument('--min-insert-len', type=int, default=12, help='插入文字少于这个长度的不列（默认 12）')
    ap.add_argument('--extract-media', help='把第一份文件内嵌的图片导出到该目录')
    ap.add_argument('--with-author', action='store_true', help='对账表里输出批注人（默认不输出）')
    ap.add_argument('--json', action='store_true')
    args = ap.parse_args()
    infos = []
    for f in args.files:
        if not Path(f).is_file():
            print('错误：找不到文件 %s' % f, file=sys.stderr)
            return 2
        try:
            infos.append(inspect(f))
        except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
            print('错误：%s 不是可读的 docx（%s）。旧式 .doc 需先另存为 .docx。' % (f, e), file=sys.stderr)
            return 2
    first = infos[0]
    if args.ledger:
        write_ledger(first, args.ledger, args.with_author)
    n_ins = write_insertions(first, args.insertions, args.min_insert_len) if args.insertions else None
    media_lines = []
    if args.extract_media:
        dest = Path(args.extract_media)
        dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(first['file']) as z:
            for n in first['_media']:
                data = z.read(n)
                (dest / Path(n).name).write_bytes(data)
                media_lines.append('  %s  %d 字节  sha256 %s' % (Path(n).name, len(data), hashlib.sha256(data).hexdigest()[:16]))
    if args.json:
        print(json.dumps([{k: v for k, v in i.items() if not k.startswith('_')} for i in infos], ensure_ascii=False, indent=2))
        return 0
    for i in infos:
        print(i['file'])
        print('  SHA-256  %s' % i['sha256'])
        print('  大小     %d 字节' % i['bytes'])
        print('  批注     %d 条（可定位 %d 条）' % (i['comments'], i['comments_anchored']))
        print('  修订     插入标记 %d 处，删除标记 %d 处（按修订标记计，一段话可能有多处）' % (i['revision_insertions'], i['revision_deletions']))
        print('  表格     %d 张；内嵌图 %d 处（媒体文件 %d 个）' % (i['tables'], i['drawings'], i['media_files']))
        print('  标题     %s' % (' '.join('%s=%d' % kv for kv in i['headings'].items()) or '（未识别到标题样式）'))
    if args.ledger:
        print('对账表骨架：%s（%d 条）' % (args.ledger, first['comments']))
    if args.insertions:
        print('修订插入清单：%s（归并为 %d 条：段落类不少于 %d 个字符的，加上全部表内行和标题）' % (args.insertions, n_ins, args.min_insert_len))
    if args.extract_media:
        print('内嵌图片已导出到：%s（%d 个，含徽标和己方原有的图，需逐张看才知道哪些是客户参考图）' % (args.extract_media, len(first['_media'])))
        print('\n'.join(media_lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
