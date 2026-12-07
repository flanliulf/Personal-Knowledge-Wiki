"""从固定快照运行官方 X CLI。只复制已核验代码，状态留在本机。"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ASSET = Path(__file__).resolve().parents[3]
MANIFEST = '7b59898fa6ec98aa2acded488ba63a01f6251ae6663b6b696bafb94d6cc24881'


def token():
    value = os.environ.get('X_BEARER_TOKEN')
    if value:
        return value
    path = Path.home() / '.config/env/global.env'
    if path.is_file():
        for line in path.read_text().splitlines():
            match = re.fullmatch(r"""\s*(?:export\s+)?X_BEARER_TOKEN\s*=\s*(['"]?)([A-Za-z0-9._~%+/=-]+)\1\s*""", line)
            if match:
                return match[2]
    raise ValueError('未配置 X_BEARER_TOKEN')


def validate(args):
    if not args or args[0] not in ('search', 'tweet', 'thread', 'profile', 'watchlist', 'cache'):
        raise ValueError('请指定 search、tweet、thread、profile、watchlist 或 cache')
    if '--save' in args:
        raise ValueError('请将标准输出保存到指定位置，禁用上游固定草稿路径')
    if args[0] in ('tweet', 'thread', 'profile'):
        pattern = r'@?[a-zA-Z0-9_]{1,15}' if args[0] == 'profile' else r'[0-9]{1,20}'
        if len(args) < 2 or not re.fullmatch(pattern, args[1]):
            raise ValueError('账号或帖子 ID 无效')
    if any(arg.startswith('--since=') for arg in args):
        raise ValueError('请使用 --since 3d 形式显式指定窗口')
    if args.count('--since') > 1:
        raise ValueError('只能提供一个时间窗口')
    if '--since' in args:
        pos = args.index('--since') + 1
        m = re.fullmatch(r'([1-9][0-9]*)([mhd])', args[pos] if pos < len(args) else '')
        if not m or int(m[1]) * {'m': 1, 'h': 60, 'd': 1440}[m[2]] > 10080:
            raise ValueError('recent 只支持最近七天，请用 m、h 或 d 表示窗口')


def main(args):
    validate(args)
    bun = shutil.which('bun')
    if not bun:
        raise ValueError('需要 Bun')
    manifest = (ASSET / 'upstream/UPSTREAM-MANIFEST.json').read_bytes()
    if hashlib.sha256(manifest).hexdigest() != MANIFEST:
        raise ValueError('官方 API 工具清单不匹配')
    env = {k: os.environ[k] for k in ('PATH', 'HOME', 'LANG', 'TMPDIR', 'HTTPS_PROXY', 'NO_PROXY') if k in os.environ}
    if args[0] not in ('watchlist', 'cache') or args[:2] == ['watchlist', 'check']:
        env['X_BEARER_TOKEN'] = token()
    state = ASSET / 'work/official-data'
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    if state.is_symlink() or not state.resolve().is_relative_to(ASSET / 'work'):
        raise ValueError('状态目录不能重定向')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for entry in json.loads(manifest)['files']:
            name = entry['path']
            if not name.endswith('.ts'):
                continue
            data = (ASSET / 'x-research' / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != entry['sha256']:
                raise ValueError('官方 API 工具源码不匹配')
            (root / name).parent.mkdir(exist_ok=True)
            (root / name).write_bytes(data)
        (root / 'data').symlink_to(state, target_is_directory=True)
        result = subprocess.run([bun, '--no-env-file', str(root / 'x-search.ts'), *args],
                                cwd=root, env=env, timeout=180, stderr=subprocess.PIPE)
        if result.returncode:
            print('官方 API 工具失败，请检查查询、令牌、配额及网络', file=sys.stderr)
        return result.returncode


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc) if isinstance(exc, ValueError) else '官方 API 工具不可读或超时')
