"""Read the published catalog or a local snapshot and print matching channel records."""
import argparse
import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen

SITE = 'https://patshin.github.io/cn-world-iptv/'

def normalize(text):
    return re.sub(r'[\s_-]+', '', text.casefold())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('query')
    parser.add_argument('--catalog', type=Path)
    args = parser.parse_args()
    term = normalize(args.query)
    if not term:
        parser.error('Enter a channel name or ID.')
    if args.catalog:
        catalog = json.loads(args.catalog.read_text(encoding='utf-8'))
    else:
        with urlopen(SITE + 'catalog.json', timeout=20) as response:
            catalog = json.load(response)
    matches = []
    exact = []
    for channel in catalog['channels']:
        names = [channel.get(key, '') for key in ('id', 'name', 'name_en')]
        if not any(term in normalize(name) for name in names):
            continue
        record = dict(channel)
        record['permalink'] = SITE + 'channels/' + channel['section'] + '/#' + channel['id']
        if channel['watch'] == 'm3u':
            record['subscription'] = SITE + 'live.m3u'
        matches.append(record)
        if term in map(normalize, names):
            exact.append(record)
    print(json.dumps(dict(checked_at=catalog['checked_at'], network=catalog['network'],
                          matches=exact or matches), ensure_ascii=False, indent=2))

if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f'Catalog lookup failed: {error}')
