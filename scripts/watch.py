#!/usr/bin/env python3
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

try:
    import fcntl
except ImportError:  # Windows 没有 fcntl，用 msvcrt 文件锁代替
    fcntl = None
    import msvcrt

URL = 'https://good1uck.github.io/xiaodou-codes/codes.json'
FORMAT = re.compile(r'(?=.*[A-Z])(?=.*[0-9])[A-Z0-9]{6}')
BAD = {'ABC123', '123ABC'}

def select(data, now, minutes):
    if not isinstance(data.get('codes'), list):
        raise ValueError('数据源缺少 codes 数组')
    result = {}
    for row in data['codes']:
        if not isinstance(row, dict) or row.get('status') != 'maybe_available':
            continue
        code = str(row.get('code', '')).strip().upper()
        if code in BAD or not FORMAT.fullmatch(code):
            continue
        try:
            stamp = datetime.fromisoformat(row['postedAtUtc'].replace('Z', '+00:00'))
            age = (now - stamp).total_seconds()
        except (KeyError, TypeError, AttributeError, ValueError):
            continue
        if 0 <= age <= minutes * 60 and (code not in result or stamp > result[code][0]):
            url = row.get('postUrl')
            url = url if isinstance(url, str) and re.fullmatch(r'https://(?:x\.com|twitter\.com)/[a-zA-Z0-9_]+/status/\d+', url) else None
            result[code] = (stamp, dict(code=code, published_at=stamp.isoformat(), source=url, availability='未核实'))
    return [event for _, event in sorted(result.values(), key=lambda x: x[0], reverse=True)]

def test():
    now = datetime.fromisoformat('2026-01-01T01:00:00+00:00')
    good = dict(code='T9Q2B7', postedAtUtc='2026-01-01T00:55:00Z', status='maybe_available')
    rows = [good, good, dict(good, code='MYWORD'), dict(good, code='N9T8S7', status='confirmed_used'),
            dict(good, code='M8T7S6', postedAtUtc='2026-01-01T00:20:00Z')]
    assert [x['code'] for x in select(dict(codes=rows), now, 15)] == ['T9Q2B7']
    print('OK: 格式、发布时效、状态和重复项过滤')

def write_state(path, seen):
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(seen, f)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--watch', action='store_true')
    p.add_argument('--notify', action='store_true')
    p.add_argument('--interval', type=int, default=60)
    p.add_argument('--fresh-minutes', type=int, default=15)
    p.add_argument('--self-test', action='store_true')
    p.add_argument('--state', type=Path, default=Path.home()/'.local/state/xiaodou-invite-watch/seen.json')
    a = p.parse_args()
    if a.self_test:
        return test()
    if a.interval < 30 or not 1 <= a.fresh_minutes <= 1440:
        p.error('轮询至少间隔 30 秒；新码时间窗口 1–1440 分钟')
    def fetch():
        req = Request(f'{URL}?t={int(time.time())}', headers={'Cache-Control': 'no-cache'})
        with urlopen(req, timeout=15) as response:
            return json.load(response)
    if not a.watch:
        data = fetch()
        events = select(data, datetime.now(timezone.utc), a.fresh_minutes)
        print(json.dumps(dict(upstream_updated=data.get('lastUpdated'), raw_entries=len(data['codes']), candidates=events), ensure_ascii=False))
        return
    os.umask(0o077)
    a.state.parent.mkdir(parents=True, exist_ok=True)
    with a.state.with_suffix('.lock').open('a') as lock:
        if fcntl is not None:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                p.error('已有实例使用此状态文件')
        else:
            try:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                p.error('已有实例使用此状态文件')
        seen = json.loads(a.state.read_text()) if a.state.exists() else {}
        delay = a.interval
        while True:
            try:
                data = fetch()
                now = datetime.now(timezone.utc)
                seen = {code: ts for code, ts in seen.items() if now.timestamp() - ts < 172800}
                events = [x for x in select(data, now, a.fresh_minutes) if x['code'] not in seen]
                for e in events:
                    print(json.dumps(e, ensure_ascii=False), flush=True)
                    seen[e['code']] = now.timestamp()
                write_state(a.state, seen)
                if events and a.notify and sys.platform == 'darwin':
                    subprocess.run(['/usr/bin/osascript', '-e',
                                    'display notification "终端有新候选，是否可用未核实。" with title "小豆邀请码提醒"'], check=False)
                delay = a.interval
            except (OSError, ValueError) as e:
                print(f'监控读取失败：{e}', file=sys.stderr, flush=True)
                delay = min(max(a.interval, 900), delay * 2)
            time.sleep(delay)

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except (OSError, ValueError) as exc:
        sys.exit(f'读取失败：{exc}')
