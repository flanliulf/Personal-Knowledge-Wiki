"""只向固定引擎传入所选来源和明确允许的服务凭据。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ASSET = Path(__file__).resolve().parents[3]
MANIFEST = 'be544734a9aec5102312468ae62b6289f75b14076d48578add6452a207681974'


def engine():
    root = ASSET / 'last30days'
    data = (ASSET / 'upstream/UPSTREAM-MANIFEST.json').read_bytes()
    if hashlib.sha256(data).hexdigest() != MANIFEST:
        raise ValueError('引擎清单不匹配')
    for entry in json.loads(data)['files']:
        path = root / entry['path']
        if (path.is_symlink() or not path.resolve().is_relative_to(root)
                or hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']):
            raise ValueError('引擎文件校验失败')
    return root / 'scripts/last30days.py'


def environment(scratch, sources, use_sc):
    child = {k: os.environ[k] for k in ('PATH', 'LANG', 'LC_ALL', 'TMPDIR', 'HTTPS_PROXY',
             'HTTP_PROXY', 'NO_PROXY', 'SSL_CERT_FILE', 'SSL_CERT_DIR') if k in os.environ}
    child.update(LAST30DAYS_CONFIG_DIR=str(scratch), LAST30DAYS_TRUST_PROJECT_CONFIG='0',
                 LAST30DAYS_SKIP_KEYCHAIN='1', PASSWORD_STORE_DIR=str(scratch / 'empty-pass'),
                 LAST30DAYS_DISABLE_BROWSER_COOKIES='1', BROWSER_CONSENT='false',
                 REDDIT_BROWSER_CONSENT='false', FROM_BROWSER='off', AGENTCOOKIE='off',
                 LAST30DAYS_LIBRARY_CONTEXT='off', LAST30DAYS_MEMORY_DIR='',
                 INCLUDE_SOURCES=','.join(sources), LAST30DAYS_NATIVE_SEARCH='1',
                 APIFY_API_TOKEN='')
    if use_sc:
        key = os.environ.get('SCRAPECREATORS_API_KEY')
        if not key:
            raise ValueError('缺少 ScrapeCreators 专用密钥')
        child['SCRAPECREATORS_API_KEY'] = key
    return child


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--topic', required=True)
    parser.add_argument('--sources', required=True, help='逗号分隔的非 X 来源')
    parser.add_argument('--query', action='append', default=[])
    parser.add_argument('--days', type=int, default=30)
    parser.add_argument('--use-scrapecreators', action='store_true')
    args = parser.parse_args()
    sources = list(dict.fromkeys(x.strip().lower() for x in args.sources.split(',')))
    queries = list(dict.fromkeys(args.query or [args.topic]))
    if not args.topic.strip() or args.days < 1 or len(queries) > 4 or any(not q.strip() for q in queries):
        parser.error('请提供主题、有效天数和一至四组查询')
    allowed = {'reddit', 'hackernews', 'youtube', 'github', 'bluesky', 'arxiv', 'tiktok',
               'instagram', 'polymarket', 'devto', 'techmeme', 'threads', 'pinterest',
               'truthsocial', 'digg'}
    if not set(sources) <= allowed:
        parser.error('请明确非 X 来源，X 由单独授权的入口处理')
    if 'tiktok' in sources and not args.use_scrapecreators:
        parser.error('TikTok 需要明确启用 ScrapeCreators，不复用 Apify 凭据')
    plan = dict(intent='concept', freshness_mode='strict_recent', cluster_mode='story',
                subqueries=[dict(label=f'q{i}', search_query=q, ranking_query=args.topic,
                                 sources=sources, weight=1.0) for i, q in enumerate(queries, 1)])
    with tempfile.TemporaryDirectory() as tmp:
        env = environment(Path(tmp), sources, args.use_scrapecreators)
        cmd = [sys.executable, '-I', '-B', str(engine()), '--research-only', '--no-browser-cookies',
               '--search=' + ','.join(sources), '--plan=-', '--emit=json', '--save-dir=',
               '--days=' + str(args.days), '--', args.topic]
        result = subprocess.run(cmd, input=json.dumps(plan).encode(), cwd=tmp, env=env,
                                stderr=subprocess.PIPE, timeout=360)
        if result.returncode:
            print('引擎未完成，核对来源、网络和专用凭据，未自动切换服务', file=sys.stderr)
        return result.returncode


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        sys.exit(str(exc) if isinstance(exc, ValueError) else '引擎缺失、不可读或超时')
