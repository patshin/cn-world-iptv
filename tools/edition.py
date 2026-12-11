"""Render the bilingual directory and its citable evidence pages."""
import json
import posixpath
import re
from html import escape
from xml.etree import ElementTree as ET

SECTIONS_EN = dict(cctv='CCTV and CGTN', provincial='Chinese provincial satellite TV', local='Local TV in China',
                   specialty='Education and specialty TV in China', hmt='Hong Kong, Macao and Taiwan',
                   us='United States', apac='Asia Pacific', international='International TV')
GUIDES = {'repeat-tested': ('两次实测均可播放的 IPTV 频道', 'IPTV channels that passed two playback tests'),
          'us-news': ('美国英语新闻', 'US news in English'),
          'import-m3u': ('如何导入 M3U 订阅', 'Import an M3U playlist'),
          'verification': ('如何验证直播源', 'How playback is verified')}
def path_for(key, en):
    prefix = 'en/' if en else ''
    if not key:
        return prefix
    folder = 'guides' if key in GUIDES else 'channels'
    return f'{prefix}{folder}/{key}/'

def relative(source, target):
    value = posixpath.relpath(target or '.', source or '.')
    return value + '/' if (not target or target.endswith('/')) and not value.endswith('/') else value

def link(href, label):
    return f'<a href="{escape(href)}">{escape(label)}</a>'

def render_row(c, feed, en, date, network, topics, regions, player, detailed, prior, outcomes):
    name = c.get('name_en', c['name']) if en else c['name']
    key = c['id']
    info = [c['publisher']]
    if en and name != c['name']:
        info.append(c['name'])
    region = regions[c['region']][en]
    topic = topics[c['topic']][en]
    kind = 'm3u' if feed else 'web'
    detail = ''
    if detailed:
        note = c.get('note_en' if en else 'note')
        if note:
            info.append(note)
        if outcomes and not feed:
            tried = sum(outcomes.values())
            info.append((f'{date}: 0 of {tried} candidate feeds passed' if en else f'{date} 实测 {tried} 条候选，均未通过'))
        if feed:
            mode = network if en else {'direct': '直连', 'proxy': '代理'}[network]
            startup = f'{feed["startup"]:g} s to start' if en else f'{feed["startup"]:g} 秒起播'
            detail = f'<small class="measurement">M3U · {mode} · {feed["width"]}×{feed["height"]} · {startup} · {date}</small>'
    if feed:
        elapsed = f"{feed['seconds']:g} s decoded" if en else f"音画解码 {feed['seconds']:g} 秒"
        if detailed:
            gap = f"max progress gap {feed['longest_gap']:g} s" if en else f"最长进度间隔 {feed['longest_gap']:g} 秒"
            prior_note = ('Also passed ' if en else '上次同线通过 ') + prior[:10] if prior else ''
            detail += '<small>' + ' · '.join(filter(None, (elapsed, gap, prior_note))) + '</small>'
        else:
            startup = f"{feed['startup']:g} s to start" if en else f"{feed['startup']:g} 秒起播"
            info.extend((startup, elapsed))
    mobile_format = '<span class="mobile-format"> · M3U</span>' if feed and not detailed else ''
    source = 'Official site' if en else '去官网'
    config = ''
    if player:
        play_label = ('Official player' if en else '官方播放') if player[0] == 'embed' else ('Play' if en else '播放')
        config = f' data-player="{player[0]}" data-url="{escape(player[1])}" data-label="{play_label}"'
    prior_attr = f' data-previous-pass="{prior[:10]}"' if prior else ''
    return f'''<li class="channel" id="{key}" data-region="{c['region']}" data-section="{c['section']}" data-topic="{c['topic']}" data-kind="{kind}"{prior_attr}>
<a class="channel-link" href="{escape(c['page'])}"{config} aria-label="{escape(name)} · {source}">
<span class="channel-name"><strong>{escape(name)}</strong><small>{escape(' · '.join(info))}{mobile_format}</small>{detail}</span>
<span class="channel-category">{escape(region)} <span>· {escape(topic)}</span></span>
<span class="channel-format">{'M3U' if feed else '—'}</span>
<span class="row-action"><i aria-hidden="true">↗</i><span>{source}</span></span></a></li>'''

def guide(key, en, sub, mirror):
    if key == 'import-m3u':
        lines = [
            ('复制公开订阅地址，在 IPTV 应用里选择「远程 M3U」或「添加播放列表」。', 'Copy the public playlist URL. In an IPTV app, choose a remote M3U playlist and paste it.'),
            ('VLC 可从「打开网络串流」载入地址。Kodi 使用 IPTV Simple Client，在播放列表位置选择远程地址。','In VLC, choose Open Network Stream. In Kodi, configure IPTV Simple Client, set the playlist location to a remote URL and paste the address.'),
            ('如果 GitHub Raw 连接失败，试用 Pages 镜像或下载文件后打开。列表已加载但某台无画面时，核对该台的来源入口与检测日期。','If GitHub Raw is unreachable, try the Pages mirror or download the file. If one channel fails after the list loads, check its publisher page and the test date.')]
        return '<ol>'+''.join('<li>'+line[en]+'</li>' for line in lines)+'</ol><p>'+link(sub,'GitHub Raw M3U')+' · '+link(mirror,'Pages M3U')+'</p>'
    if key == 'verification':
        text = [
          ('FFmpeg 按播放速度解码，同时检查视频帧和音频样本。起播耗时从启动检测计至首个有视频帧且媒体时间前进的进度报告。','FFmpeg decodes at playback speed and counts video frames and audio samples. Startup is the time to the first progress report with frames and advancing media time.'),
          ('直连模式清除检测进程的代理环境变量。系统 VPN、透明代理及其他地区的接收情况需要另行核实。','Direct mode clears proxy environment variables for the decoder. System VPNs, transparent proxies and reception in other regions require separate checks.'),
          ('同台有多条合格线路时，先选最长进度间隔较短者，再比较起播和分辨率。可下载原始结果检查每条线路。','For multiple passing feeds, selection favors the shortest maximum progress gap, then startup time and resolution. The report includes the measurements for each selected feed.')]
        return ''.join('<p>'+line[en]+'</p>' for line in text)+'<pre><code>python3 tools/atlas.py refresh --network direct --workers 6</code></pre>'
    return ''

def publish(channels, report, out, base, repo, subscription, date, sections, topics, regions, web, write, players, repeat, median_start):
    keys = ['', *sections, *GUIDES]
    urls = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    feeds = report['feeds']
    for en in (False, True):
        labels = (dict(SECTIONS_EN) if en else dict(sections)) | {k:v[en] for k,v in GUIDES.items()}
        for key in keys:
            path = path_for(key,en)
            def local(target):
                return relative(path,target)
            def route(k, english=en):
                return local(path_for(k,english))
            indices = channels
            if key in sections:
                indices = [c for c in channels if c['section']==key]
            elif key == 'repeat-tested':
                indices = sorted((c for c in channels if c['id'] in repeat),
                                 key=lambda c: (feeds[c['id']]['longest_gap'], feeds[c['id']]['startup'], c['id']))
            elif key=='us-news':
                indices = [c for c in channels if c['section']=='us' and c['topic'] in ('news','business') and c.get('language')=='en']
            if not key:
                indices = sorted(indices, key=lambda c: c['id'] not in players)
            n=len(indices)
            m=sum(c['id'] in feeds for c in indices)
            label=labels.get(key,'Playback-tested IPTV playlists for Chinese and international TV' if en else '中外 IPTV 直播源实测与 M3U 订阅')
            scope = (f'{n} channels · {m} in M3U · {sum(c["id"] in players for c in indices)} with in-page playback' if en else f'收录 {n} 台 · M3U 实测 {m} 台 · 站内播放 {sum(c["id"] in players for c in indices)} 台')
            heading=label if m or any(c['id'] in players for c in indices) else label+(' — official viewing links' if en else ' · 官方观看入口')
            if key == 'repeat-tested':
                heading = label
            title=heading+' | CN World IPTV'
            summary=f'{label}. {scope}. Playback check {date}.' if en else f'{label}。{scope}。最近音画检测 {date}。'
            if not key or key == 'verification':
                summary = (f'{date}: {len(feeds)} channels passed {report["seconds"]} seconds of audio and video decoding. Median startup {median_start:g} s. Compare measurements and get the M3U playlist.'
                           if en else f'{date} 实测：{len(feeds)} 个频道通过 {report["seconds"]} 秒音画解码，起播耗时中位数 {median_start:g} 秒。查看每台的起播速度、最长进度间隔及 M3U 订阅。')
            repeat_intro = ''
            if key == 'repeat-tested':
                if repeat:
                    first = next(iter(repeat.values()))
                    repeat_intro = (f'{n} channels passed on both {first} and {date}, using the same feed URL and network mode. Each test decoded at least 45 seconds of audio and video. Channels are ordered by the latest maximum gap in decoder progress.'
                                    if en else f'{n} 个频道在 {first} 和 {date} 使用相同线路、相同网络模式，两次均通过至少 45 秒音画解码。按本次解码进度的最长间隔从短到长排列。')
                else:
                    repeat_intro = 'No feed has two comparable passing checks in this edition.' if en else '本期还没有同一线路通过两次可比测试的记录。'
                summary = repeat_intro
            lang='en' if en else 'zh-CN'
            meta = f'<meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(summary)}"><meta property="og:type" content="website"><meta name="twitter:card" content="summary_large_image">'
            if base:
                meta += f'<link rel="canonical" href="{escape(base+path)}"><meta property="og:url" content="{escape(base+path)}"><meta property="og:image" content="{escape(base)}cover.png">'
                for tag,alt in [('zh-CN',False),('en',True),('x-default',False)]:
                    meta += f'<link rel="alternate" hreflang="{tag}" href="{escape(base+path_for(key,alt))}">'
                ET.SubElement(ET.SubElement(urls,'url'),'loc').text=base+path
            sub = subscription or local('live.m3u')
            schema={'@context':'https://schema.org','@type':'Dataset' if not key else 'WebPage','name':title,'description':summary,'inLanguage':lang,'isBasedOn':repo}
            if base: schema['url']=base+path
            if not key:
                schema['distribution']=[{'@type':'DataDownload','encodingFormat':mime,'contentUrl':url} for mime,url in [('audio/x-mpegurl',sub),('application/json',base+'catalog.json')]]
                schema['dateModified']=date
                schema['measurementTechnique']='FFmpeg real-time audio and video decoding'
                schema['variableMeasured']=['Startup time (s)', 'Decoded media duration (s)', 'Longest progress interval (s)']
                schema['distribution'].append({'@type':'DataDownload','encodingFormat':'application/json','contentUrl':base+'verification.json'})
            meta+='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')+'</script>'
            browse='<nav class="browse" aria-label="'+('Browse topics' if en else '分组与指南')+'">'+' '.join(link(route(k),v) for k,v in labels.items() if k!=key)+'</nav>'
            rows='\n'.join(render_row(c,feeds.get(c['id']),en,date,report['network'],topics,regions,players.get(c['id']),bool(key),repeat.get(c['id']),report.get('outcomes', {}).get(c['id'])) for c in indices) if key not in ('verification','import-m3u') else ''
            if not key:
                def options(items):
                    return ''.join(f'<option value="{k}">{escape(v)}</option>' for k,v in items)
                repeat_label = ('Passed both tests' if en else '两次实测均通过')
                repeat_filter = ''
                if repeat:
                    comparison_date = next(iter(repeat.values()))
                    repeat_filter = (f'<label title="{comparison_date} · {date}"><input id="repeat-only" '
                                     f'type="checkbox"> {repeat_label} ({len(repeat)})</label>')
                values=dict(channels=n, repeat_filter=repeat_filter, onsite=len(players),m3u=m,web=n-m,verified=date,title=escape(title),description=escape(summary),subscription=escape(sub),repository=escape(repo),meta=meta,browse=browse,rows=rows,
                            sections=options((k,labels[k]) for k in sections),topics=options((k,v[en]) for k,v in topics.items()),regions=options((k,v[en]) for k,v in regions.items()))
                template=(web/('index.en.html' if en else 'index.html')).read_text()
                page=re.sub(r'\{\{(\w+)\}\}',lambda m:str(values[m[1]]),template)
            else:
                other=link(route(key,not en),'中文' if en else 'English')
                evidence=repo+'/blob/main/'+('tools/atlas.py' if key=='verification' else 'data/verification.json' if key in ('us-news','repeat-tested') else 'data/channels.json')
                sources=link(evidence,'Evidence on GitHub' if en else '在 GitHub 查看依据')+' · '+link(local('verification.json'),'Playback report' if en else '实测数据')+' · '+link(local('browser-check.json'),'Browser playback checks' if en else '网页播放实测')+' · '+link(sub,'M3U')
                body=guide(key,en,sub,local('live.m3u'))
                if key == 'verification':
                    mode = report['network'] if en else {'direct':'直连','proxy':'代理'}[report['network']]
                    prior_date = next(iter(repeat.values()), '')[:10]
                    comparison = ''
                    if repeat:
                        comparison = (f' {len(repeat)} selected URLs also passed on {prior_date} in the same network mode.' if en else f' 其中 {len(repeat)} 条相同地址也在 {prior_date} 的同模式检测中通过。')
                    facts = (f'{date} · {mode} mode. Of {report["tested"]} candidate feeds, {report["passed"]} passed. The playlist includes {len(feeds)} channels. Median startup across selected feeds was {median_start:g} s.'
                             if en else f'{date} · {mode}模式。{report["tested"]} 条候选线路中有 {report["passed"]} 条通过，订阅选入 {len(feeds)} 个频道，入选线路起播中位数为 {median_start:g} 秒。')
                    gap_note = ('Each feed must start within 20 s and decode at least 45 s with video frames and audio samples. The longest gap between advancing FFmpeg progress reports must be at most 12 s. A player’s buffer can mask a decoder pause.'
                                if en else '每条线路须在 20 秒内起播，至少解码 45 秒并产生视频帧和音频样本。两次解码进度前进的最长间隔须在 12 秒以内；播放器的缓冲可能吸收这段停顿。')
                    body = '<p>'+facts+comparison+'</p><p>'+gap_note+'</p>'+body
                    order = sorted((c for c in channels if c['id'] in feeds),
                                   key=lambda c: (feeds[c['id']]['longest_gap'], feeds[c['id']]['startup'], c['id']))
                    caption = ('Six feeds with the shortest gaps in decoder progress' if en else '本期解码进度间隔最短的六条线路') if len(order) >= 6 else ('Selected feeds' if en else '本期入选线路')
                    columns = ('Channel', 'Startup', 'Longest gap', 'Decoded') if en else ('频道', '起播', '最长进度间隔', '音画时长')
                    cells = []
                    for channel in order[:6]:
                        feed = feeds[channel['id']]
                        name = channel.get('name_en', channel['name']) if en else channel['name']
                        target = route(channel['section'])+'#'+channel['id']
                        metrics = ''.join(f'<td>{feed[field]:g} s</td>' for field in ('startup','longest_gap','seconds'))
                        cells.append('<tr><th scope="row">'+link(target,name)+'</th>'+metrics+'</tr>')
                    body += ('<table class="sample"><caption>'+caption+'</caption><thead><tr>'
                             + ''.join('<th scope="col">'+col+'</th>' for col in columns)
                             + '</tr></thead><tbody>'+''.join(cells)+'</tbody></table>')
                    if repeat:
                        body += '<p>'+link(repo+'/blob/main/data/previous-verification.json', 'Previous test data' if en else '上一次的逐台实测数据')+'</p>'
                content = f'<ul class="channel-list">{rows}</ul>' if rows else body
                if key == 'repeat-tested':
                    content = '<p>'+repeat_intro+'</p>'+content
                navigation = 'All channels' if en else '全部频道'
                page_scope = f'<p class="scope-count">{scope} · <time>{date}</time></p>' if rows else ''
                page=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(summary)}">{meta}<link rel="stylesheet" href="{local('styles.css')}"><link rel="icon" href="{local('mark.png')}"></head><body>
<header class="masthead wrap"><a class="brand" href="{route('')}"><img src="{local('mark.png')}" alt="" width="28" height="28">CN World IPTV</a><nav>{other} {link(repo,'GitHub ↗')}</nav></header>
<main class="wrap edition"><a class="back" href="{route('')}">← {navigation}</a><h1>{escape(label)}</h1>{page_scope}{content}<p class="resources">{sources}</p>{browse}</main></body></html>'''
            if rows:
                script = f'<script src="{local("player.js")}" defer></script>'
                page = page.replace('</head>', script + '</head>')
            dest=out/path/'index.html'
            dest.parent.mkdir(parents=True,exist_ok=True)
            write(dest,page)
    if base:
        write(out/'sitemap.xml',ET.tostring(urls,encoding='utf-8',xml_declaration=True).decode()+'\n')
