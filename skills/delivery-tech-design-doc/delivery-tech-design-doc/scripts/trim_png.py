#!/usr/bin/env python3
"""裁掉 PNG 四周的白边，保留固定留白。原地覆盖，或用 --out-dir 另存。

用法:
    trim_png.py <a.png> [b.png ...] [--pad 24] [--out-dir DIR]

白边越少，同样的版心宽度下图中文字越大，所以出图后先裁边再插入 Word。
依赖 Pillow（pip install pillow）。
"""
import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:
    if not {'-h', '--help'} & set(sys.argv[1:]):
        sys.exit('缺少 Pillow。在虚拟环境里安装：.venv/bin/pip install pillow')


def trim(path, pad, out_dir):
    im = Image.open(path).convert('RGB')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    box = ImageChops.difference(im, bg).point(lambda v: 255 if v > 8 else 0).getbbox()
    dest = (Path(out_dir) / Path(path).name) if out_dir else Path(path)
    if not box:
        print('%s：整张都是白色，未处理' % Path(path).name)
        return
    l, t, r, b = box
    box = (max(l - pad, 0), max(t - pad, 0), min(r + pad, im.width), min(b + pad, im.height))
    if box != (0, 0, im.width, im.height):
        im.crop(box).save(dest)
    elif out_dir:
        im.save(dest)
    print('%s：%s -> %s' % (Path(path).name, im.size, (box[2] - box[0], box[3] - box[1])))


def main():
    ap = argparse.ArgumentParser(description='裁掉 PNG 四周白边。')
    ap.add_argument('files', nargs='+')
    ap.add_argument('--pad', type=int, default=24, help='保留的留白像素，默认 24')
    ap.add_argument('--out-dir', help='另存到该目录；不给则原地覆盖')
    args = ap.parse_args()
    if args.out_dir:
        Path(args.out_dir).mkdir(parents=True, exist_ok=True)
    rc = 0
    for f in args.files:
        if not Path(f).is_file():
            print('错误：找不到 %s' % f, file=sys.stderr)
            rc = 2
            continue
        trim(f, args.pad, args.out_dir)
    return rc


if __name__ == '__main__':
    sys.exit(main())
