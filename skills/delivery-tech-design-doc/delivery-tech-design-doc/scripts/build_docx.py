#!/usr/bin/env python3
"""把各章 Markdown 合成为“客户模板样式”的 Word 文档。

以客户给的 docx（上一版评审稿或空白模板）为样式模板：保留封面、版本历史、页眉页脚和样式，
清掉旧目录与旧正文，接受修订并清空批注，然后把 Markdown 子集写成标题、段落、列表、带边框
表格、代码块、图片与图题。目录是 Word 域，需在 Word / WPS 里更新一次。

用法:
    build_docx.py --config build.json                 # 推荐：配置文件见 assets/build-config.example.json
    build_docx.py --template T.docx --src-dir DIR --chapters ch1.md ch2.md --output out.docx \
                  [--version-row "0.3|2026-01-01|按评审意见修订"] [--style body="正文缩进"]
    build_docx.py --template T.docx --inspect         # 只看模板探测结果，不生成

样式不写死：标题按样式名与大纲级别探测，正文按模板正文里用得最多的段落样式探测，表格按
Table Grid 探测。探测不到或探测错了，用 --style 键=样式名或样式id 手工指定
（键：h1 h2 h3 h4 body normal table），或写进配置文件的 "styles"。

依赖 python-docx（pip install python-docx）。
"""
import argparse
import copy
import json
import re
import sys
from collections import Counter
from pathlib import Path

try:
    import docx
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Emu, Pt, RGBColor
    from lxml import etree
except ImportError:
    if not {'-h', '--help'} & set(sys.argv[1:]):
        sys.exit('缺少 python-docx。先建虚拟环境再安装：\n'
                 '  python3 -m venv .venv && .venv/bin/pip install python-docx pillow\n'
                 '然后用 .venv/bin/python 运行本脚本。')

DEFAULTS = {
    'template': None,
    'src_dir': '.',
    'chapters': [],
    'output': None,
    'version_row': None,            # ["0.3", "2026-01-01", "按评审意见修订"]；None 表示不动版本表
    'styles': {},                   # {"h1": "...", "body": "..."} 手工指定，优先于探测
    'toc': {'title': '目录', 'levels': '1-3', 'insert': True},
    'front_matter_end': 'toc-title',  # toc-title | first-h1 | none
    'heading_numbers': 'auto',      # auto | keep | strip | {"1": ".", "default": ""}
    'h1_page_break': True,
    'text_width_cm': None,          # None 表示按模板页面设置计算
    'mono_font': 'Consolas',
    'table': {'header_fill': 'D9E2F3', 'border_color': '7F7F7F'},
    'allow_missing': False,
}
STYLE_KEYS = ('h1', 'h2', 'h3', 'h4', 'body', 'normal', 'table')
HEADING_NAMES = {n: ('heading %d' % n, '标题 %d' % n, '标题%d' % n) for n in range(1, 5)}
BODY_NAME_HINTS = ('body text first indent', '正文首行缩进', '正文缩进', 'normal indent', 'body text', '正文文本')
TABLE_NAME_HINTS = ('table grid', '网格型')
REVISION_MARKS = ('w:rPrChange', 'w:pPrChange', 'w:tblPrChange', 'w:tcPrChange', 'w:trPrChange',
                  'w:sectPrChange', 'w:tblGridChange', 'w:numberingChange',
                  'w:commentRangeStart', 'w:commentRangeEnd', 'w:commentReference')


class BuildError(Exception):
    pass


# ---------- 模板探测 ----------

def para_text(el):
    return ''.join(t.text or '' for t in el.iter(qn('w:t')))


def para_style_id(el):
    ps = el.find(qn('w:pPr') + '/' + qn('w:pStyle'))
    return None if ps is None else ps.get(qn('w:val'))


def resolve_style(document, spec, kind=None):
    """按样式 id 或样式名（不分大小写）找样式。"""
    for s in document.styles:
        if s.style_id == spec:
            return s
    low = spec.strip().lower()
    for s in document.styles:
        if (s.name or '').strip().lower() == low:
            return s
    raise BuildError('模板里没有样式 “%s”。用 --inspect 查看模板里可用的样式名和 id。' % spec)


def outline_level(style):
    ppr = style.element.find(qn('w:pPr'))
    if ppr is None:
        return None
    ol = ppr.find(qn('w:outlineLvl'))
    return None if ol is None else int(ol.get(qn('w:val')))


def has_numpr(el):
    return el.find('.//' + qn('w:numPr')) is not None


class Template:
    """打开模板并探测：样式、版心、正文起点、标题编号写法。"""

    def __init__(self, cfg):
        self.cfg = cfg
        path = Path(cfg['template'])
        if not path.exists():
            raise BuildError('找不到模板文件：%s' % path)
        self.doc = docx.Document(str(path))
        self.body = self.doc.element.body
        self.sect = self.body.find(qn('w:sectPr'))
        if self.sect is None:
            raise BuildError('模板正文末尾没有分节设置（w:sectPr），无法确定页面尺寸。请换一份完整的 docx 作模板。')
        self.kids = [k for k in self.body if k is not self.sect]
        self.notes = []
        self.styles = {}
        self._detect_styles()
        self._detect_geometry()
        self._detect_front_matter()
        self._detect_heading_numbers()

    # 样式
    def _detect_styles(self):
        doc, manual = self.doc, self.cfg.get('styles') or {}
        para_styles = [s for s in doc.styles if s.type == docx.enum.style.WD_STYLE_TYPE.PARAGRAPH]
        table_styles = [s for s in doc.styles if s.type == docx.enum.style.WD_STYLE_TYPE.TABLE]
        usage = Counter()
        for k in self.kids:
            if k.tag == qn('w:p') and para_text(k).strip():
                usage[para_style_id(k)] += 1
        default_para = next((s for s in para_styles if s.element.get(qn('w:default')) in ('1', 'true')), None)
        if default_para is None:
            default_para = next((s for s in para_styles if (s.name or '').lower() == 'normal'), None)
        if default_para is not None and None in usage:      # 没写样式的段落用的就是默认样式
            usage[default_para.style_id] += usage.pop(None)
        self.usage = usage

        found = {}
        for n in range(1, 5):
            cands = [s for s in para_styles if (s.name or '').strip().lower() in HEADING_NAMES[n]]
            if not cands:
                cands = [s for s in para_styles if outline_level(s) == n - 1
                         and not (s.name or '').lower().startswith('toc')]
                cands.sort(key=lambda s: -usage.get(s.style_id, 0))
                if cands:
                    self.notes.append('h%d 按大纲级别 %d 探测为 “%s”，请确认。' % (n, n - 1, cands[0].name))
            if cands:
                found['h%d' % n] = cands[0]
        if default_para is not None:
            found['normal'] = default_para

        heading_ids = {s.style_id for k, s in found.items() if k.startswith('h')}
        skip = set(heading_ids)
        for s in para_styles:
            name = (s.name or '').lower()
            if name.startswith('toc') or name.startswith('目录') or outline_level(s) is not None:
                skip.add(s.style_id)
        body_usage = Counter({sid: n for sid, n in usage.items() if sid not in skip})
        default_id = default_para.style_id if default_para is not None else None
        total = sum(body_usage.values())
        non_default = [(sid, n) for sid, n in body_usage.most_common() if sid not in (None, default_id)]
        names = {s.style_id: s.name for s in para_styles}
        self.body_candidates = [('%s(id=%s)' % (names.get(sid, '?'), sid), n) for sid, n in body_usage.most_common(5)]
        body_style = None
        if non_default and total and non_default[0][1] / total >= 0.2:
            body_style = next((s for s in para_styles if s.style_id == non_default[0][0]), None)
            if body_style is not None:
                self.notes.append('body 取模板正文里用得最多的非默认段落样式 “%s”（%d/%d 段）。不对就用 --style body=… 指定。'
                                  % (body_style.name, non_default[0][1], total))
        if body_style is None and total and default_para is not None:
            body_style = default_para
            self.notes.append('模板正文主要用默认段落样式 “%s”，body 沿用它（通常没有首行缩进）。' % default_para.name)
        if body_style is None:          # 模板没有正文内容可参照（空白模板）时才按样式名猜
            for hint in BODY_NAME_HINTS:
                body_style = next((s for s in para_styles if (s.name or '').strip().lower() == hint), None)
                if body_style is not None:
                    self.notes.append('模板没有正文可参照，body 按样式名取 “%s”。' % body_style.name)
                    break
        if body_style is None and default_para is not None:
            body_style = default_para
            self.notes.append('body 没探测到专用样式，用默认段落样式 “%s”。' % default_para.name)
        if body_style is not None:
            found['body'] = body_style

        tbl = None
        for hint in TABLE_NAME_HINTS:
            tbl = next((s for s in table_styles if (s.name or '').strip().lower() == hint), None)
            if tbl is not None:
                break
        if tbl is None:
            tbl = next((s for s in table_styles if s.element.get(qn('w:default')) in ('1', 'true')), None)
            if tbl is not None:
                self.notes.append('模板没有 Table Grid 样式，表格用默认表格样式 “%s”，边框由脚本显式写入。' % tbl.name)
        if tbl is not None:
            found['table'] = tbl

        for key, spec in manual.items():
            if key not in STYLE_KEYS:
                raise BuildError('styles 里有不认识的键 “%s”，可用的键：%s' % (key, ' '.join(STYLE_KEYS)))
            found[key] = resolve_style(doc, str(spec))
        self.styles = found

        missing = [k for k in ('h1', 'h2', 'h3', 'normal', 'body') if k not in found]
        if missing:
            raise BuildError(
                '模板里探测不到这些样式：%s。\n'
                '处理办法：先运行 --inspect 看模板的样式清单，再用 --style 键=样式名或id 指定，例如\n'
                '  --style h1="标题 1" --style body="正文缩进"\n'
                '或写进配置文件的 "styles"。' % ' '.join(missing))
        if 'h4' not in found:
            found['h4'] = found['h3']
            self.notes.append('模板没有四级标题样式，Markdown 的 #### 用三级标题样式。')

    # 版心
    def _detect_geometry(self):
        s = self.doc.sections[-1]
        width = s.page_width - s.left_margin - s.right_margin
        height = s.page_height - s.top_margin - s.bottom_margin
        self.text_width_cm = self.cfg.get('text_width_cm') or round(Emu(width).cm, 2)
        self.text_height_cm = round(Emu(height).cm, 2)

    # 封面等前置内容到哪里为止
    def _detect_front_matter(self):
        mode = self.cfg.get('front_matter_end') or 'toc-title'
        title = re.sub(r'\s', '', (self.cfg.get('toc') or {}).get('title') or '目录')
        self.keep_until = None      # 保留 kids[:keep_until]
        self.toc_title_kept = False
        if mode == 'toc-title':
            for i, k in enumerate(self.kids):
                if k.tag == qn('w:p') and re.sub(r'\s', '', para_text(k)) in (title, 'Contents', '目录'):
                    self.keep_until, self.toc_title_kept = i + 1, True
                    break
                if k.tag == qn('w:sdt') and k.find('.//' + qn('w:docPartGallery')) is not None:
                    self.keep_until = i     # Word 自带目录控件：整块替换
                    break
            if self.keep_until is None:
                self.notes.append('模板里没找到 “%s” 标题段，改为保留第一个一级标题之前的内容。' % title)
                mode = 'first-h1'
        if mode == 'first-h1':
            h1 = self.styles['h1'].style_id
            for i, k in enumerate(self.kids):
                if k.tag == qn('w:p') and para_style_id(k) == h1 and para_text(k).strip():
                    self.keep_until = i
                    break
            if self.keep_until is None:
                self.keep_until = len(self.kids)
                self.notes.append('模板里没有一级标题，整份模板内容都当作封面保留，正文接在后面。')
        if mode == 'none':
            self.keep_until = 0

    # 标题编号写法
    def _detect_heading_numbers(self):
        setting = self.cfg.get('heading_numbers', 'auto')
        self.number_mode = {}       # level -> 'keep' | 'strip' | 分隔符字符串
        if isinstance(setting, dict):
            for n in range(1, 5):
                self.number_mode[n] = setting.get(str(n), setting.get('default', 'keep'))
            return
        if setting in ('keep', 'strip'):
            self.number_mode = {n: setting for n in range(1, 5)}
            return
        last = None
        for n in range(1, 5):
            st = self.styles['h%d' % n]
            paras = [k for k in self.kids[self.keep_until or 0:]
                     if k.tag == qn('w:p') and para_style_id(k) == st.style_id and para_text(k).strip()]
            seps = Counter()
            for p in paras:
                m = re.match(r'^(\d+(?:\.\d+)*)([.．、]?)(\s*)\S', para_text(p).strip())
                if m:
                    seps[m.group(2) + (' ' if m.group(3) else '')] += 1
            if paras and sum(seps.values()) > len(paras) / 2:       # 章节号写在标题文字里
                self.number_mode[n] = seps.most_common(1)[0][0]
                if n >= 2:
                    last = self.number_mode[n]
            elif paras:                                             # 有样例但文字里没有章节号
                auto = has_numpr(st.element) or sum(has_numpr(p) for p in paras) > len(paras) / 2
                self.number_mode[n] = 'strip' if auto else 'keep'
            elif last is not None:                                  # 模板没用到这一级：沿用上一级的写法
                self.number_mode[n] = last
            else:
                self.number_mode[n] = 'strip' if has_numpr(st.element) else 'keep'
        if any(v == 'strip' for v in self.number_mode.values()):
            self.notes.append('模板标题自带自动编号，Markdown 标题里的章节号会被去掉；没有章节号的标题（如附录）会关闭自动编号。')

    def report(self, full=False):
        d = self.doc
        lines = ['模板：%s' % self.cfg['template'],
                 '版心：宽 %.2f cm，高 %.2f cm' % (self.text_width_cm, self.text_height_cm),
                 '样式：']
        for k in STYLE_KEYS:
            s = self.styles.get(k)
            lines.append('  %-6s -> %s' % (k, '（无）' if s is None else '“%s”（id=%s，正文用了 %d 段）'
                                           % (s.name, s.style_id, self.usage.get(s.style_id, 0))))
        lines.append('正文样式候选（样式: 模板里用了几段）：' + ', '.join('%s: %d' % c for c in self.body_candidates))
        modes = {1: self.number_mode.get(1), 2: self.number_mode.get(2), 3: self.number_mode.get(3), 4: self.number_mode.get(4)}
        lines.append('标题编号写法（keep=照抄 Markdown，strip=去掉章节号，其余为章节号与标题之间的分隔符）：'
                     + ', '.join('h%d=%r' % kv for kv in modes.items()))
        lines.append('保留模板前 %d 个块（封面、版本表%s），其后 %d 个块将被替换。'
                     % (self.keep_until, '、目录标题' if self.toc_title_kept else '', len(self.kids) - self.keep_until))
        vt = self.version_table()
        if vt is None:
            lines.append('版本历史表：未找到')
        else:
            filled = [[c.text.strip() for c in r.cells] for r in vt[1].rows[1:] if ''.join(c.text for c in r.cells).strip()]
            lines.append('版本历史表：第 %d 张表，表头 %s，已有 %d 行%s'
                         % (vt[0] + 1, vt[2], len(filled),
                            ('，最后一行 %s（version_row 照这个写法填）' % filled[-1]) if filled else ''))
        body_xml = etree.tostring(self.body)
        lines.append('模板内批注引用 %d 处，修订插入 %d 处、删除 %d 处（生成时清零）。'
                     % (body_xml.count(b'<w:commentReference'), body_xml.count(b'<w:ins '), body_xml.count(b'<w:del ')))
        if full:
            lines.append('可用段落样式：' + '；'.join('%s(id=%s)' % (s.name, s.style_id) for s in d.styles
                                                  if s.type == docx.enum.style.WD_STYLE_TYPE.PARAGRAPH))
            lines.append('可用表格样式：' + '；'.join('%s(id=%s)' % (s.name, s.style_id) for s in d.styles
                                                  if s.type == docx.enum.style.WD_STYLE_TYPE.TABLE))
        for n in self.notes:
            lines.append('注意：' + n)
        return '\n'.join(lines)

    def version_table(self):
        kept = set(id(k) for k in self.kids[:self.keep_until])
        for i, t in enumerate(self.doc.tables):
            if id(t._element) not in kept or not t.rows:
                continue
            head = [c.text.strip() for c in t.rows[0].cells]
            if any(re.search(r'版本|Version', h, re.I) for h in head):
                return i, t, head
        return None


# ---------- 修订与批注清理 ----------

def accept_revisions(el):
    for tag in ('w:del', 'w:moveFrom'):
        for d in list(el.iter(qn(tag))):
            parent = d.getparent()
            if parent is None:
                continue
            if parent.tag == qn('w:trPr'):          # 整行被删除
                row = parent.getparent()
                if row is not None and row.getparent() is not None:
                    row.getparent().remove(row)
                continue
            parent.remove(d)
    for tag in ('w:ins', 'w:moveTo'):
        for ins in list(el.iter(qn(tag))):
            parent = ins.getparent()
            if parent is None:
                continue
            idx = parent.index(ins)
            for child in list(ins):
                parent.insert(idx, child)
                idx += 1
            parent.remove(ins)
    for tag in REVISION_MARKS + ('w:moveFromRangeStart', 'w:moveFromRangeEnd', 'w:moveToRangeStart', 'w:moveToRangeEnd'):
        for x in list(el.iter(qn(tag))):
            x.getparent().remove(x)


def clear_comments(document):
    for part in document.part.package.iter_parts():
        name = str(part.partname).rsplit('/', 1)[-1]
        if not re.fullmatch(r'comments\w*\.xml', name):
            continue
        el = getattr(part, 'element', None)
        if el is None:
            el = getattr(part, '_element', None)
        if el is not None:
            for c in list(el):
                el.remove(c)
        elif hasattr(part, '_blob') and part._blob:
            root = etree.fromstring(part._blob)
            for c in list(root):
                root.remove(c)
            part._blob = etree.tostring(root, xml_declaration=True, encoding='UTF-8', standalone=True)


# ---------- 段落与表格的小工具 ----------

def set_font(run, name):
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    fonts = rpr.find(qn('w:rFonts'))
    if fonts is None:
        fonts = OxmlElement('w:rFonts')
        rpr.append(fonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        fonts.set(qn(a), name)


def flat(par, left=0, first=0, before=0, after=0, line=None):
    """去掉样式带来的缩进，按给定值重设（单位 twip）。"""
    pf = par.paragraph_format
    ppr = par._element.get_or_add_pPr()
    ind = ppr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        ppr.append(ind)
    for a in ('w:leftChars', 'w:firstLineChars', 'w:hangingChars'):
        ind.set(qn(a), '0')
    ind.set(qn('w:left'), str(left))
    if first >= 0:
        ind.set(qn('w:firstLine'), str(first))
    else:
        ind.set(qn('w:hanging'), str(-first))
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if line:
        pf.line_spacing = line


def shade(el_pr, fill):
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill)
    el_pr.append(shd)


def text_len(s):
    s = re.sub(r'\*\*|`', '', s)
    return sum(2 if ord(c) > 0x2E7F else 1 for c in s)


# ---------- 生成 ----------

class Builder:
    def __init__(self, cfg):
        self.cfg = cfg
        self.tpl = Template(cfg)
        self.doc, self.body, self.sect = self.tpl.doc, self.tpl.body, self.tpl.sect
        self.st = self.tpl.styles
        self.width_cm = self.tpl.text_width_cm
        self.max_img_h = Cm(max(self.tpl.text_height_cm - 3.0, 8))
        self.mono = cfg.get('mono_font') or 'Consolas'
        self.stats = Counter()
        self.fig_missing, self.warnings = [], []
        self.src_dir = Path(cfg.get('src_dir') or '.')
        self._prepare_template()

    def _prepare_template(self):
        tpl, cfg = self.tpl, self.cfg
        for k in tpl.kids[tpl.keep_until:]:
            self.body.remove(k)
        for k in tpl.kids[:tpl.keep_until]:
            accept_revisions(k)
        clear_comments(self.doc)
        self._fill_version_row()
        toc = dict(DEFAULTS['toc'], **(cfg.get('toc') or {}))
        if toc.get('insert', True):
            if not tpl.toc_title_kept:
                p = self.para('normal')
                flat(p, before=12, after=12)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                self.add_runs(p, toc['title'], size=16, bold=True)
            self._toc_field(toc['levels'])
        settings = self.doc.settings.element
        for x in list(settings.iter(qn('w:trackRevisions'))):
            x.getparent().remove(x)
        if settings.find(qn('w:updateFields')) is None:
            uf = OxmlElement('w:updateFields')
            uf.set(qn('w:val'), 'true')
            settings.insert(0, uf)

    def _fill_version_row(self):
        row_vals = self.cfg.get('version_row')
        if not row_vals:
            return
        vt = self.tpl.version_table()
        if vt is None:
            self.warnings.append('没找到表头含“版本”的版本历史表，version_row 未写入，请在 Word 里手工补。')
            return
        _, tbl, head = vt
        target = next((r for r in tbl.rows[1:] if not ''.join(c.text for c in r.cells).strip()), None)
        if target is None:
            new_tr = copy.deepcopy(tbl.rows[-1]._tr)
            for t in new_tr.iter(qn('w:t')):
                t.text = ''
            tbl._tbl.append(new_tr)
            target = tbl.rows[-1]
        cells = target.cells
        if len(row_vals) > len(cells):
            self.warnings.append('version_row 有 %d 个值，版本表只有 %d 列（%s），多出的值被丢弃。'
                                 % (len(row_vals), len(cells), ' | '.join(head)))
        for cell, val in zip(cells, row_vals):
            cell.paragraphs[0].add_run(str(val))

    def _toc_field(self, levels):
        p = self.para('normal')
        flat(p)
        parts = (('begin', None), (None, ' TOC \\o "%s" \\h \\z \\u ' % levels), ('separate', None),
                 ('text', '（打开文档后在此处右键选择“更新域”生成目录）'), ('end', None))
        for kind, text in parts:
            run = p.add_run()
            if kind in ('begin', 'separate', 'end'):
                fc = OxmlElement('w:fldChar')
                fc.set(qn('w:fldCharType'), kind)
                if kind == 'begin':
                    fc.set(qn('w:dirty'), 'true')
                run._element.append(fc)
            elif kind == 'text':
                run.text = text
            else:
                it = OxmlElement('w:instrText')
                it.set(qn('xml:space'), 'preserve')
                it.text = text
                run._element.append(it)

    # 基本块
    def para(self, key):
        p = self.doc.add_paragraph()
        p.style = self.st[key]
        self.sect.addprevious(p._element)
        return p

    def add_runs(self, par, text, size=None, bold=None, color=None):
        """解析 **加粗**、`等宽` 和 [文字](链接)（链接只保留文字）。"""
        text = re.sub(r'(?<!!)\[([^\]]+)\]\([^)]*\)', r'\1', text)
        for tok in re.split(r'(\*\*.+?\*\*|`[^`]+`)', text):
            if not tok:
                continue
            if tok.startswith('**') and tok.endswith('**') and len(tok) > 4:
                run = par.add_run(tok[2:-2])
                run.bold = True
            elif tok.startswith('`') and tok.endswith('`') and len(tok) > 2:
                run = par.add_run(tok[1:-1])
                set_font(run, self.mono)
                run.font.size = Pt(size - 1 if size else 10.5)
                continue
            else:
                run = par.add_run(tok)
                if bold:
                    run.bold = True
            if size:
                run.font.size = Pt(size)
            if color:
                run.font.color.rgb = color
        return par

    def page_break(self):
        p = self.para('normal')
        flat(p)
        p.add_run().add_break(WD_BREAK.PAGE)

    def heading(self, level, text):
        level = min(level, 4)
        mode = self.tpl.number_mode.get(level, 'keep')
        m = re.match(r'^(\d+(?:\.\d+)*)[.．、]?\s+(.*)$', text)
        suppress_auto = False
        if mode == 'strip':
            if m:
                text = m.group(2)
            else:
                suppress_auto = True
        elif mode != 'keep' and m:
            text = m.group(1) + mode + m.group(2)
        if level == 1 and self.cfg.get('h1_page_break', True):
            self.page_break()
        p = self.para('h%d' % level)
        if suppress_auto:
            ppr = p._element.get_or_add_pPr()
            numpr = OxmlElement('w:numPr')
            numid = OxmlElement('w:numId')
            numid.set(qn('w:val'), '0')
            numpr.append(numid)
            ppr.append(numpr)
        self.add_runs(p, text)
        self.stats['h%d' % level] += 1

    def paragraph(self, text):
        self.add_runs(self.para('body'), text)
        self.stats['paragraphs'] += 1

    def bullet(self, text, ordered=None, depth=0):
        p = self.para('normal')
        flat(p, left=840 + 420 * min(depth, 2), first=-420, before=3, after=3)
        self.add_runs(p, ('（%d）' % ordered if ordered else '●  ') + text)

    def code(self, lines):
        for line in lines:
            p = self.para('normal')
            flat(p, left=420, first=0, before=0, after=0, line=1.15)
            shade(p._element.get_or_add_pPr(), 'F2F2F2')
            run = p.add_run(line if line else ' ')
            set_font(run, self.mono)
            run.font.size = Pt(8.5)
        self.stats['code_blocks'] += 1

    def image(self, alt, path, base, attrs=''):
        f = (base / path)
        p = self.para('normal')
        flat(p, before=6, after=3)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        m = re.search(r'width\s*=\s*(\d+)\s*%', attrs or '')
        ratio = min(int(m.group(1)), 100) / 100 if m else 1.0
        if f.exists():
            shape = p.add_run().add_picture(str(f), width=Cm(self.width_cm * ratio))
            if shape.height > self.max_img_h:
                k = self.max_img_h / shape.height
                shape.height = int(self.max_img_h)
                shape.width = int(shape.width * k)
                self.warnings.append('图 %s 太高，已按页高缩小到宽 %.1f cm，图中文字会更小，考虑拆图。'
                                     % (path, Emu(shape.width).cm))
            self.stats['figures'] += 1
        else:
            self.fig_missing.append(str(path))
            self.add_runs(p, '【图待插入：%s】' % path, color=RGBColor(0xC0, 0x00, 0x00))
        c = self.para('normal')
        flat(c, before=0, after=8)
        c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.add_runs(c, alt, size=10.5, bold=True)

    def table(self, rows, aligns):
        tcfg = dict(DEFAULTS['table'], **(self.cfg.get('table') or {}))
        ncol = max(len(r) for r in rows)
        rows = [r + [''] * (ncol - len(r)) for r in rows]
        t = self.doc.add_table(rows=len(rows), cols=ncol)
        if 'table' in self.st:
            t.style = self.st['table']
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        self.sect.addprevious(t._element)
        weights = []
        for c in range(ncol):
            w = max(min(text_len(r[c]), 60) for r in rows)
            weights.append(max(w, 6) ** 0.75)
        total = sum(weights)
        widths = [Cm(self.width_cm * w / total) for w in weights]
        size = 9 if ncol <= 5 else 8
        for ri, r in enumerate(rows):
            for ci, val in enumerate(r):
                cell = t.cell(ri, ci)
                cell.width = widths[ci]
                p = cell.paragraphs[0]
                flat(p, before=2, after=2, line=1.2)
                for k, part in enumerate(re.split(r'<br\s*/?>', val)):
                    if k:
                        p = cell.add_paragraph()
                        flat(p, before=2, after=2, line=1.2)
                    self.add_runs(p, part.strip(), size=size, bold=(ri == 0))
                    if ri and ci < len(aligns) and aligns[ci] == 'right':
                        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                if ri == 0:
                    shade(cell._element.get_or_add_tcPr(), tcfg['header_fill'])
                    for hp in cell.paragraphs:
                        hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # 表宽、边框、列宽显式写入：只靠表格样式时，部分阅读器（如 macOS 预览）不画边框
        tblpr = t._element.tblPr
        total_tw = int(self.width_cm / 2.54 * 1440)
        for old in tblpr.findall(qn('w:tblW')) + tblpr.findall(qn('w:tblBorders')):
            tblpr.remove(old)
        tblw = OxmlElement('w:tblW')
        tblw.set(qn('w:w'), str(total_tw))
        tblw.set(qn('w:type'), 'dxa')
        tblpr.append(tblw)
        borders = OxmlElement('w:tblBorders')
        for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            b = OxmlElement('w:' + side)
            b.set(qn('w:val'), 'single')
            b.set(qn('w:sz'), '4')
            b.set(qn('w:space'), '0')
            b.set(qn('w:color'), tcfg['border_color'])
            borders.append(b)
        tblpr.append(borders)
        grid = t._element.find(qn('w:tblGrid'))
        if grid is not None:
            for gc, w in zip(grid.findall(qn('w:gridCol')), weights):
                gc.set(qn('w:w'), str(int(total_tw * w / total)))
        th = OxmlElement('w:tblHeader')
        th.set(qn('w:val'), 'true')
        t.rows[0]._tr.get_or_add_trPr().append(th)
        layout = OxmlElement('w:tblLayout')
        layout.set(qn('w:type'), 'fixed')
        tblpr.append(layout)
        sp = self.para('normal')
        flat(sp, before=0, after=0, line=0.6)
        self.stats['tables'] += 1

    # Markdown 子集
    def feed(self, text, base):
        lines = text.split('\n')
        i = 0
        while i < len(lines):
            raw = lines[i]
            s = raw.strip()
            if not s:
                i += 1
                continue
            if s.startswith('```'):
                i += 1
                buf = []
                while i < len(lines) and not lines[i].strip().startswith('```'):
                    buf.append(lines[i])
                    i += 1
                self.code(buf)
                i += 1
                continue
            if s.startswith('<!--'):
                while i < len(lines) and '-->' not in lines[i]:
                    i += 1
                i += 1
                continue
            m = re.match(r'^(#{1,6})\s+(.*)$', s)
            if m:
                self.heading(len(m.group(1)), m.group(2).strip())
                i += 1
                continue
            m = re.match(r'^!\[(.*?)\]\((.*?)\)\s*(\{.*\})?$', s)
            if m:
                self.image(m.group(1), m.group(2), base, m.group(3))
                i += 1
                continue
            if s.startswith('|'):
                rows, aligns = [], []
                while i < len(lines) and lines[i].strip().startswith('|'):
                    cells = [c.strip() for c in re.split(r'(?<!\\)\|', lines[i].strip().strip('|'))]
                    if cells and all(re.fullmatch(r':?-{2,}:?', c) for c in cells):
                        aligns = ['right' if c.endswith(':') and not c.startswith(':') else 'left' for c in cells]
                    else:
                        rows.append([c.replace('\\|', '|') for c in cells])
                    i += 1
                if rows:
                    self.table(rows, aligns)
                continue
            depth = (len(raw) - len(raw.lstrip(' '))) // 2
            m = re.match(r'^[-*+]\s+(.*)$', s)
            if m:
                self.bullet(m.group(1), depth=depth)
                i += 1
                continue
            m = re.match(r'^(\d+)[.．)]\s+(.*)$', s)
            if m:
                self.bullet(m.group(2), ordered=int(m.group(1)), depth=depth)
                i += 1
                continue
            if s.startswith('>'):
                s = s.lstrip('> ').strip()
            self.paragraph(s)
            i += 1


# ---------- 入口 ----------

def load_config(args):
    cfg = copy.deepcopy(DEFAULTS)
    base = Path.cwd()
    if args.config:
        cpath = Path(args.config).resolve()
        if not cpath.exists():
            raise BuildError('找不到配置文件：%s' % cpath)
        user = json.loads(cpath.read_text(encoding='utf-8'))
        unknown = [k for k in user if k not in DEFAULTS and not k.startswith('_')]
        if unknown:
            raise BuildError('配置文件里有不认识的键：%s。可用的键：%s' % (' '.join(unknown), ' '.join(DEFAULTS)))
        cfg.update({k: v for k, v in user.items() if not k.startswith('_')})
        base = cpath.parent
    for key in ('template', 'src_dir', 'output'):
        if cfg.get(key):
            cfg[key] = str((base / cfg[key]).resolve())
    cwd = Path.cwd()
    if args.template:
        cfg['template'] = str((cwd / args.template).resolve())
    if args.src_dir:
        cfg['src_dir'] = str((cwd / args.src_dir).resolve())
    if args.output:
        cfg['output'] = str((cwd / args.output).resolve())
    if args.chapters:
        cfg['chapters'] = args.chapters
    if args.version_row:
        cfg['version_row'] = [x.strip() for x in args.version_row.split('|')]
    for item in args.style or []:
        if '=' not in item:
            raise BuildError('--style 的写法是 键=样式名或id，例如 --style body="正文缩进"')
        k, v = item.split('=', 1)
        cfg.setdefault('styles', {})[k.strip()] = v.strip()
    if args.allow_missing:
        cfg['allow_missing'] = True
    if not cfg.get('template'):
        raise BuildError('没有指定模板。用 --template 或在配置文件里写 "template"。')
    return cfg


def main():
    ap = argparse.ArgumentParser(description='把各章 Markdown 套用客户 docx 模板生成 Word。')
    ap.add_argument('--config', help='JSON 配置文件；其中的相对路径相对于配置文件所在目录')
    ap.add_argument('--template', help='作样式模板的 docx（客户上一版或空白模板）')
    ap.add_argument('--src-dir', help='Markdown 源文件目录；图片路径相对各 Markdown 文件所在目录')
    ap.add_argument('--chapters', nargs='+', help='章节文件名，按成文顺序')
    ap.add_argument('--output', help='输出 docx 路径')
    ap.add_argument('--version-row', help='写入版本历史表首个空行，各列用 | 分隔')
    ap.add_argument('--style', action='append', help='手工指定样式：键=样式名或id，可重复。键：' + ' '.join(STYLE_KEYS))
    ap.add_argument('--inspect', action='store_true', help='只打印模板探测结果，不生成')
    ap.add_argument('--allow-missing', action='store_true', help='缺章节或缺图时仍返回 0（图位留红字占位）')
    args = ap.parse_args()
    try:
        cfg = load_config(args)
        if args.inspect:
            print(Template(cfg).report(full=True))
            return 0
        if not cfg.get('chapters'):
            raise BuildError('没有指定章节文件。用 --chapters 或在配置文件里写 "chapters"。')
        if not cfg.get('output'):
            raise BuildError('没有指定输出路径。用 --output 或在配置文件里写 "output"。')
        if Path(cfg['output']).resolve() == Path(cfg['template']).resolve():
            raise BuildError('输出路径和模板是同一个文件，会覆盖客户原件。请换一个输出路径。')
        b = Builder(cfg)
        missing = []
        for name in cfg['chapters']:
            f = Path(cfg['src_dir']) / name
            if not f.exists():
                missing.append(name)
                continue
            b.feed(f.read_text(encoding='utf-8'), f.parent)
        Path(cfg['output']).parent.mkdir(parents=True, exist_ok=True)
        b.doc.save(cfg['output'])
    except BuildError as e:
        print('错误：%s' % e, file=sys.stderr)
        return 2
    print('样式：' + '，'.join('%s=“%s”' % (k, b.st[k].name) for k in STYLE_KEYS if k in b.st)
          + '；版心宽 %.2f cm（完整探测结果用 --inspect 查看）' % b.width_cm)
    for n in b.tpl.notes:
        print('注意：' + n)
    print('已生成：%s' % cfg['output'])
    print('章节文件 %d 个；标题 h1=%d h2=%d h3=%d h4=%d；正文表格 %d 张；图 %d 张；代码块 %d 个'
          % (len(cfg['chapters']) - len(missing), b.stats['h1'], b.stats['h2'], b.stats['h3'], b.stats['h4'],
             b.stats['tables'], b.stats['figures'], b.stats['code_blocks']))
    for w in b.warnings:
        print('警告：' + w)
    if missing:
        print('缺章节文件：%s' % ' '.join(missing))
    if b.fig_missing:
        print('缺图（图位已留红字占位）：%s' % ' '.join(b.fig_missing))
    print('提醒：目录是域，需在 Word / WPS 里更新一次；并用 verify_docx.py 核对图数、表数、批注与修订。')
    return 0 if (cfg.get('allow_missing') or not (missing or b.fig_missing)) else 1


if __name__ == '__main__':
    sys.exit(main())
