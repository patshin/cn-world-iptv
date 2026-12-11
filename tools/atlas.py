#!/usr/bin/env python3
"""Verify publisher feeds and build the CN World IPTV static edition."""
import argparse
import concurrent.futures
import datetime as dt
import json
import os
from pathlib import Path
import re
import statistics
import selectors
import shutil
import subprocess
import tempfile
import time
from urllib.parse import urlsplit
from edition import publish as publish_edition

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
REGIONS = {
    'mainland': ('中国大陆', 'Mainland China'),
    'hmt': ('港澳台', 'Hong Kong, Macao & Taiwan'),
    'us': ('美国', 'United States'),
    'apac': ('亚太', 'Asia Pacific'),
    'international': ('国际', 'International'),
}
TOPICS = {
    'general': ('综合', 'General'), 'news': ('新闻', 'News'), 'business': ('财经', 'Business'),
    'sports': ('体育', 'Sports'), 'documentary': ('纪录片', 'Documentary'),
    'movies': ('电影剧集', 'Film & TV'), 'entertainment': ('综艺娱乐', 'Entertainment'),
    'lifestyle': ('生活', 'Lifestyle'), 'travel': ('美食旅行', 'Food & Travel'),
    'culture': ('文化艺术', 'Arts & Culture'), 'education': ('科教', 'Education'),
    'family': ('少儿', 'Children'),
}
SECTIONS = {
    'cctv': '央视与 CGTN', 'provincial': '国内卫视', 'local': '国内地方台',
    'specialty': '国内教育与专业频道', 'hmt': '港澳台', 'us': '美国',
    'apac': '亚太', 'international': '国际',
}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def checked_date(stamp):
    return dt.datetime.fromisoformat(stamp).astimezone(dt.timezone(dt.timedelta(hours=8))).date().isoformat()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def atomic_text(path, value):
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                     prefix='.' + path.name, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(value)
            handle.close()
            temporary.chmod(0o644)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def public_url(value, *, stream=False):
    if any(ord(char) <= 32 for char in value):
        raise ValueError('URLs must use percent encoding')
    url = urlsplit(value)
    if (url.scheme not in ('https', 'http') or not url.hostname or url.username
            or url.password or not re.fullmatch(r'[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', url.hostname)
            or url.hostname.endswith(('.local', '.localhost', '.internal'))):
        raise ValueError('Expected a public broadcaster hostname')
    if stream and (url.query or url.fragment or not url.path.endswith('.m3u8')):
        raise ValueError('Expected a token-free HLS manifest')


def load_channels():
    channels = read_json(DATA / 'channels.json')
    ids = set()
    urls = set()
    for channel in channels:
        key = channel['id']
        if key in ids or not re.fullmatch(r'[a-z0-9][a-z0-9-]+', key):
            raise ValueError(f'Invalid or duplicate channel ID {key}')
        ids.add(key)
        if channel['region'] not in REGIONS or channel['topic'] not in TOPICS:
            raise ValueError(f'Unknown category for {key}')
        if channel['section'] not in SECTIONS:
            raise ValueError(f'Unknown section for {key}')
        public_url(channel['page'])
        for stream in channel.get('streams', []):
            public_url(stream, stream=True)
            if stream in urls:
                raise ValueError(f'Duplicate stream for {key}')
            urls.add(stream)
    return channels


def verify_stream(ffmpeg, url, *, seconds, network):
    args = [ffmpeg, '-nostdin', '-hide_banner', '-nostats', '-loglevel', 'info',
            '-stats_period', '0.25', '-rw_timeout', '10000000', '-threads', '2',
            '-re', '-i', url, '-map', '0:v:0', '-map', '0:a:0', '-t', str(seconds + 1),
            '-af', 'astats=metadata=0:measure_perchannel=none:measure_overall=Number_of_samples',
            '-progress', 'pipe:1', '-f', 'null', '-']
    env = os.environ.copy()
    if network == 'direct':
        env = {key: value for key, value in env.items() if not key.lower().endswith('_proxy')}
    frames = media = 0
    last_advance = start_delay = longest_gap = 0.0
    timed_out = False
    with tempfile.TemporaryFile() as diagnostics, selectors.DefaultSelector() as stream:
        start = time.monotonic()
        with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=diagnostics, env=env) as proc:
            stream.register(proc.stdout, selectors.EVENT_READ)
            pending = b''
            try:
                while True:
                    remaining = start + seconds + 33 - time.monotonic()
                    if remaining <= 0 or not stream.select(remaining):
                        timed_out = True
                        break
                    chunk = os.read(proc.stdout.fileno(), 65536)
                    if not chunk:
                        break
                    pending += chunk
                    lines = pending.split(b'\n')
                    pending = lines.pop()
                    for line in lines:
                        key, _, value = line.partition(b'=')
                        try:
                            if key == b'frame':
                                frames = max(frames, int(value))
                            if key == b'out_time_us':
                                new_time = int(value) / 1_000_000
                                if frames and new_time > media:
                                    now = time.monotonic()
                                    if not last_advance:
                                        start_delay = now - start
                                    else:
                                        longest_gap = max(longest_gap, now - last_advance)
                                    last_advance = now
                                    media = new_time
                        except ValueError:
                            continue
            finally:
                if timed_out:
                    proc.kill()
                return_code = proc.wait()
        diagnostics.seek(0)
        log = diagnostics.read().decode('utf-8', errors='replace')
    audited_video = re.search(r'Stream #0:.*?Video: [^\n]*?(\d{2,5})x(\d{2,5})[^\n]*?(?:, ([\d.]+) fps)', log)
    audio_samples = re.search(r'Number of samples:\s*(\d+)', log)
    if timed_out or return_code != 0:
        return None, 'timeout' if timed_out else 'decode error'
    if media < seconds or not frames or not audio_samples or not int(audio_samples[1]):
        return None, 'insufficient video or audio'
    if not audited_video:
        return None, 'missing video metadata'
    if start_delay > 20 or longest_gap > 12:
        return None, 'slow start or stalled'
    return dict(seconds=round(media, 2), startup=round(start_delay, 2),
                longest_gap=round(longest_gap, 2), width=int(audited_video[1]),
                height=int(audited_video[2]), fps=float(audited_video[3]),
                audio_samples=int(audio_samples[1]), frames=frames), None


def refresh(channels, args):
    ffmpeg = shutil.which(args.ffmpeg)
    if not ffmpeg:
        raise ValueError('FFmpeg is required. Install it or pass --ffmpeg /path/to/ffmpeg')
    candidates = [(c, url) for c in channels if c.get('network') == args.network
                  for url in c.get('streams', [])]
    if not candidates:
        raise ValueError('No candidates for this network profile')
    results = {}
    outcomes = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        jobs = {pool.submit(verify_stream, ffmpeg, url, seconds=args.seconds,
                            network=args.network): (channel, url) for channel, url in candidates}
        for job in concurrent.futures.as_completed(jobs):
            channel, url = jobs[job]
            result, error = job.result()
            print(f"{channel['name']} · {error or str(result['seconds'])+'s'}", flush=True)
            counts = outcomes.setdefault(channel['id'], {})
            outcome = error or 'passed'
            counts[outcome] = counts.get(outcome, 0) + 1
            if result:
                results.setdefault(channel['id'], []).append(dict(url=url, **result))
    if not results:
        raise ValueError('No feeds passed. The previous verification remains in place.')
    selected = {key: min(feeds, key=lambda f: (f['longest_gap'], f['startup'], -f['height']))
                for key, feeds in results.items()}
    verified = dict(checked_at=dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
                    method='ffmpeg decode: video and audio', network=args.network,
                    seconds=args.seconds, tested=len(candidates),
                    passed=sum(map(len, results.values())), feeds=selected, outcomes=outcomes)
    current = DATA / 'verification.json'
    if current.exists():
        prior = read_json(current)
        if prior['network'] == verified['network'] and checked_date(prior['checked_at']) < checked_date(verified['checked_at']):
            atomic_text(DATA / 'previous-verification.json', encoded(prior))
    atomic_text(current, encoded(verified))


def checked_release(channels):
    report = read_json(DATA / 'verification.json')
    by_id = {c['id']: c for c in channels}
    if not report['feeds'] or report['seconds'] < 45:
        raise ValueError('A release requires a successful 45-second video and audio check')
    for key, feed in report['feeds'].items():
        channel = by_id.get(key, {})
        if (feed['url'] not in channel.get('streams', [])
                or feed['seconds'] < report['seconds'] or feed['audio_samples'] < 1):
            raise ValueError(f'Invalid report entry {key}')
    return report


def m3u(channels, feeds, groups, group_key):
    lines = ['#EXTM3U']
    def attribute(value):
        return value.replace('"', "'").replace('\n', ' ').replace('\r', ' ')

    ordered = sorted(channels, key=lambda channel: list(groups).index(channel[group_key]))
    for c in ordered:
        if c['id'] in feeds:
            name = attribute(c['name'])
            epg_id = attribute(c.get('tvg', c['id']))
            group = groups[c[group_key]]
            logo = ' tvg-logo="' + attribute(c['logo']) + '"' if c.get('logo') else ''
            lines.extend([f'#EXTINF:-1 tvg-id="{epg_id}" tvg-name="{name}"{logo} group-title="{group}",{name}',
                          feeds[c['id']]['url']])
    return '\n'.join(lines) + '\n'


def build(channels, report, destination, base, repository, subscription):
    web = ROOT / 'web'
    destination.mkdir(parents=True, exist_ok=True)
    feeds = report['feeds']
    date = checked_date(report['checked_at'])
    if base:
        public_url(base)
        if urlsplit(base).query or urlsplit(base).fragment:
            raise ValueError('Base URL must be a site root')
        base = base.rstrip('/') + '/'
    public_url(repository)
    if subscription:
        public_url(subscription)
    browser = read_json(DATA / 'browser-check.json')
    players = {}
    for key, feed in feeds.items():
        rec = browser['results'].get(key, {})
        if (rec.get('url') == feed['url'] and feed['url'].startswith('https://')
                and rec.get('result') == 'passed' and rec['seconds'] >= 45 and rec['frames'] > 0):
            players[key] = ('hls', feed['url'])
    for c in channels:
        embed = browser['embeds'].get(c['id'], {})
        if (embed.get('result') == 'passed' and embed['source'] == c['page']
                and embed['seconds'] >= 45 and embed['frames'] > 0):
            public_url(embed['url'])
            if not embed['url'].startswith('https://'):
                raise ValueError('Official embeds require HTTPS')
            players[c['id']] = ('embed', embed['url'])
    previous_file = DATA / 'previous-verification.json'
    previous = read_json(previous_file) if previous_file.exists() else {}
    repeat = {}
    if (previous.get('network') == report['network'] and previous.get('seconds', 0) >= 45
            and checked_date(previous['checked_at']) < checked_date(report['checked_at'])):
        for key, feed in feeds.items():
            if previous['feeds'].get(key, {}).get('url') == feed['url']:
                repeat[key] = checked_date(previous['checked_at'])
    median_start = round(statistics.median(feed['startup'] for feed in feeds.values()), 2)
    public_channels = []
    for c in channels:
        public = {k: v for k, v in c.items() if k not in ('streams', 'network')}
        public['watch'] = 'm3u' if c['id'] in feeds else 'web'
        if c['id'] in feeds:
            public['verification'] = {k: v for k, v in feeds[c['id']].items() if k != 'url'}
        if c['id'] in report.get('outcomes', {}):
            public['test_outcomes'] = report['outcomes'][c['id']]
        if c['id'] in repeat:
            public['previous_pass_date'] = repeat[c['id']]
        if c['id'] in players:
            public['browser_player'] = players[c['id']][0]
            if public['browser_player'] == 'hls':
                public['browser_checked_at'] = browser['checked_at']
            else:
                embed_date = browser['embeds'][c['id']].get('checked_at')
                if embed_date:
                    public['browser_checked_at'] = embed_date
        public_channels.append(public)
    publish_edition(channels, report, destination, base, repository, subscription, date,
                    SECTIONS, TOPICS, REGIONS, web, atomic_text, players, repeat, median_start)
    atomic_text(destination / 'browser-check.json', encoded(browser))
    atomic_text(destination / 'live.m3u', m3u(channels, feeds, SECTIONS, 'section'))
    atomic_text(destination / 'by-genre.m3u', m3u(channels, feeds, {k: v[0] for k, v in TOPICS.items()}, 'topic'))
    atomic_text(destination / 'verification.json', encoded(report))
    atomic_text(destination / 'catalog.json', encoded({
        'checked_at': report['checked_at'], 'network': report['network'], 'regions': REGIONS, 'sections': SECTIONS, 'topics': TOPICS,
        'channels': public_channels,
    }))
    if destination.resolve() == ROOT / 'docs' and base:
        readme_values = dict(home=base, subscription=subscription or base + 'live.m3u',
                             median_start=median_start, repeat=len(repeat), date=date, count=len(channels), passed=len(feeds),
                             web=len(channels)-len(feeds), tested=report['tested'], seconds=report['seconds'])
        for lang, name in [('zh', 'README.md'), ('en', 'README.en.md')]:
            template = (web / f'readme.{lang}.md').read_text(encoding='utf-8')
            atomic_text(ROOT / name, re.sub(r'\{\{(\w+)\}\}', lambda m: str(readme_values[m[1]]), template))
    for asset in ('styles.css', 'app.js', 'player.js', 'mark.png'):
        if (web / asset).exists():
            shutil.copyfile(web / asset, destination / asset)
    shutil.copytree(web / 'vendor', destination / 'vendor', dirs_exist_ok=True)
    cover = ROOT / 'assets' / 'cover.png'
    if cover.exists():
        shutil.copyfile(cover, destination / 'cover.png')
    atomic_text(destination / '.nojekyll', '')
    if base:
        if urlsplit(base).path == '/':
            atomic_text(destination / 'robots.txt', f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    check = commands.add_parser('refresh', help='Check candidate streams using FFmpeg')
    check.add_argument('--ffmpeg', default='ffmpeg')
    check.add_argument('--seconds', type=int, choices=range(45, 121), metavar='45–120', default=45)
    check.add_argument('--workers', type=int, choices=range(1, 13), metavar='1–12', default=6)
    check.add_argument('--network', choices=['direct', 'proxy'], default='direct')
    publish = commands.add_parser('build', help='Generate the standalone site and M3U')
    publish.add_argument('--output', type=Path, default=ROOT / 'dist')
    publish.add_argument('--base-url', default='')
    publish.add_argument('--repository-url', default='https://github.com/patshin/cn-world-iptv')
    publish.add_argument('--subscription-url', default='')
    commands.add_parser('check', help='Validate catalog and committed release offline')
    args = parser.parse_args()
    try:
        channels = load_channels()
        if args.command == 'refresh':
            refresh(channels, args)
        else:
            report = checked_release(channels)
            if args.command == 'build':
                build(channels, report, args.output, args.base_url, args.repository_url, args.subscription_url)
            print(f"{len(channels)} channels, {len(report['feeds'])} verified feeds")
    except (KeyError, OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
