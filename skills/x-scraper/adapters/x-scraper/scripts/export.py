"""Apify 单次有界导出。默认仅预览，启动失败不重试。"""
import argparse
import json
import math
import os
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

ACTOR = 'nfp1fpt5gUlBwPcor'
BASE = 'https://api.apify.com/v2/'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch('[a-zA-Z0-9_-]+', value):
        raise ValueError('无效的任务或数据集 ID')
    return value


def request(path, body, timeout):
    token = os.environ.get('APIFY_TOKEN')
    if not token:
        raise ValueError('未配置 APIFY_TOKEN')
    req = Request(BASE + path, data=json.dumps(body).encode() if body is not None else None,
                  headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
    with build_opener(NoRedirect).open(req, timeout=timeout) as response:
        return json.load(response)


def export(query, limit, budget, seconds, execute=False):
    if not query.strip() or limit < 1 or not math.isfinite(budget) or budget <= 0 or seconds < 1:
        raise ValueError('查询、数量、美元预算和超时必须有效')
    body = dict(searchTerms=[query], sort='Latest', maxItems=limit, skill=True)
    params = urlencode(dict(maxTotalChargeUsd=budget, timeout=seconds))
    path = f'acts/{ACTOR}/runs?{params}'
    if not execute:
        return {'status': 'preview', 'url': BASE + path, 'input': body}
    deadline = time.monotonic() + seconds

    def call(route, payload=None):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError
        return request(route, payload, min(remaining, 45))

    run = call(path, body)['data']
    rid = identifier(run['id'])
    print('Apify run ID:', rid, file=sys.stderr)
    while run['status'] in ('READY', 'RUNNING', 'TIMING-OUT', 'ABORTING'):
        time.sleep(min(1, max(0, deadline - time.monotonic())))
        run = call(f'actor-runs/{rid}?waitForFinish=20')['data']
        if identifier(run['id']) != rid:
            raise ValueError('任务 ID 不一致')
    if run['status'] != 'SUCCEEDED':
        raise ValueError('任务未成功，不读取数据集')
    dataset = identifier(run['defaultDatasetId'])
    items = {}
    offset = 0
    while offset < limit:
        count = min(100, limit - offset)
        page = call(f'datasets/{dataset}/items?offset={offset}&limit={count}&format=json')
        if not isinstance(page, list) or len(page) > count:
            raise ValueError('数据页结构异常')
        for row in page:
            if not isinstance(row, dict) or not row.get('id'):
                raise ValueError('返回项缺少帖子 ID，请检查服务提示或限制')
            items.setdefault(str(row['id']), row)
        offset += len(page)
        if len(page) < count:
            break
    return dict(status='success' if items else 'no_results', run_id=rid, received=offset,
                limit_reached=offset == limit, items=list(items.values()))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--query', required=True)
    p.add_argument('--limit', type=int, required=True)
    p.add_argument('--budget-usd', type=float, required=True)
    p.add_argument('--timeout', type=int, default=300)
    p.add_argument('--execute', action='store_true')
    a = p.parse_args()
    try:
        print(json.dumps(export(a.query, a.limit, a.budget_usd, a.timeout, a.execute), ensure_ascii=False))
    except HTTPError as exc:
        sys.exit(f'Apify HTTP {exc.code}，请查任务状态，不自动重提')
    except (TimeoutError, URLError, OSError):
        sys.exit('超时或网络失败，远端任务可能仍在执行，请核对后再操作')
    except (KeyError, TypeError, json.JSONDecodeError):
        sys.exit('Apify 响应结构异常，请核对任务状态')
    except ValueError as exc:
        sys.exit(str(exc))
