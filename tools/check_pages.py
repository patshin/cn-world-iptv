"""Check static HTML, localized navigation, evidence and playlist parity."""
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.attrs = []
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        self.attrs.append((tag, dict(attrs)))

    def elements(self, tag):
        return [attrs for name, attrs in self.attrs if name == tag]


def check():
    catalog = json.loads((DOCS / 'catalog.json').read_text())
    report = json.loads((DOCS / 'verification.json').read_text())
    channels = catalog['channels']
    selected = set(report['feeds'])
    browser = json.loads((DOCS / 'browser-check.json').read_text())
    players = {c['id']: c['browser_player'] for c in channels if 'browser_player' in c}
    for key, mode in players.items():
        record = browser['results' if mode == 'hls' else 'embeds'][key]
        assert record['result'] == 'passed' and record['seconds'] >= 45 and record['frames'] > 0
        if mode == 'hls':
            assert record['url'] == report['feeds'][key]['url']
    assert catalog['network'] == report['network']
    repeated = {c['id']: c['previous_pass_date'] for c in channels if 'previous_pass_date' in c}
    if repeated:
        previous = json.loads((ROOT / 'data/previous-verification.json').read_text())
        assert previous['network'] == report['network']
        for key in repeated:
            assert previous['feeds'][key]['url'] == report['feeds'][key]['url']
    if 'outcomes' in report:
        assert sum(sum(counts.values()) for counts in report['outcomes'].values()) == report['tested']
        assert sum(counts.get('passed', 0) for counts in report['outcomes'].values()) == report['passed']
        assert {k for k,v in report['outcomes'].items() if v.get('passed')} == selected
    assert catalog['checked_at'] == report['checked_at']
    assert {c['id'] for c in channels if c['watch'] == 'm3u'} == selected
    for name in ['live.m3u', 'by-genre.m3u']:
        lines = (DOCS / name).read_text().splitlines()
        assert len(lines) == 1 + 2 * len(selected)
        assert set(lines[2::2]) == {f['url'] for f in report['feeds'].values()}
    pages = {}
    for path in DOCS.rglob('index.html'):
        page = Document(path)
        links = page.elements('link')
        canonical, = [a['href'] for a in links if a.get('rel') == 'canonical']
        assert canonical not in pages
        pages[canonical] = page
        nodes = [a for a in page.elements('li') if 'data-kind' in a]
        for a in nodes:
            assert a.get('data-previous-pass') == repeated.get(a['id'])
            assert (a['data-kind'] == 'm3u') == (a['id'] in selected)
        ids = [a['id'] for _, a in page.attrs if 'id' in a]
        assert len(ids) == len(set(ids))
        section = path.parent.name
        if section in catalog['sections']:
            expected = {c['id'] for c in channels if c['section'] == section}
        elif section == 'repeat-tested':
            expected = set(repeated)
        elif section == 'us-news':
            expected = {c['id'] for c in channels if c['section'] == 'us' and c['topic'] in ('news','business') and c.get('language') == 'en'}
        elif section in ('verification', 'import-m3u'):
            expected = set()
        else:
            expected = {c['id'] for c in channels}
        assert {a['id'] for a in nodes} == expected
        actions = [a for a in page.elements('a') if 'data-player' in a]
        expected_actions = {(players[k], browser['results' if players[k] == 'hls' else 'embeds'][k]['url'])
                            for k in expected if k in players}
        assert {(a['data-player'], a['data-url']) for a in actions} == expected_actions
        assert all(a['data-url'].startswith('https://') for a in actions)
        publisher_links = [a for a in page.elements('a') if a.get('class') == 'channel-link']
        assert len(publisher_links) == len(expected)
        assert [a['href'] for a in publisher_links] == [next(c['page'] for c in channels if c['id'] == node['id']) for node in nodes]
        for script in page.elements('script'):
            if 'src' in script:
                assert (path.parent / script['src']).is_file()
    sitemap = ElementTree.parse(DOCS / 'sitemap.xml')
    assert {e.text for e in sitemap.findall('.//{*}loc')} == set(pages) and len(pages) == 26
    for url, page in pages.items():
        alternates = {a['hreflang']: a['href'] for a in page.elements('link') if 'hreflang' in a}
        assert set(alternates) == {'en', 'zh-CN', 'x-default'}
        language, = [a['lang'] for a in page.elements('html')]
        assert alternates[language] == url
        for tag in ('en', 'zh-CN'):
            assert pages[alternates[tag]].elements('html')[0]['lang'] == tag
            assert any(a.get('hreflang') == language and a['href'] == url for a in pages[alternates[tag]].elements('link'))
        for a in page.elements('a'):
            href = a['href']
            if urlsplit(href).scheme:
                continue
            target, _, anchor = urljoin(url, href).partition('#')
            if target in pages:
                if anchor:
                    assert any(el.get('id') == anchor for _, el in pages[target].attrs), (url, href)
            else:
                assert (DOCS / urlsplit(target).path.split('/')[-1]).is_file(), (url, href)
    print(f'{len(pages)} static pages, {len(channels)} channels, {len(selected)} playlist entries. All localized links and anchors passed.')


if __name__ == '__main__':
    check()
