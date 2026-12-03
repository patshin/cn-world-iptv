"""Render the bilingual directory and its citable evidence pages."""
import json
import posixpath
import re
from html import escape
from xml.etree import ElementTree as ET

SECTIONS_EN = dict(cctv='CCTV and CGTN', provincial='Chinese provincial satellite TV', local='Local TV in China',
                   specialty='Education and specialty TV in China', hmt='Hong Kong, Macao and Taiwan',
                   us='United States', apac='Asia Pacific', international='International TV')
GUIDES = {'us-news': ('美国英语新闻', 'US news in English'),
          'import-m3u': ('如何导入 M3U 订阅', 'Import an M3U playlist'),
          'verification': ('如何验证直播源', 'How playback is verified')}
INTRO = {
 'cctv': ('按台号查找体育、纪录、新闻频道及 CGTN。央视的不同频道各有自己的观看入口和实测状态。',
          'Look up a CCTV channel by number or find a CGTN service. Each entry identifies its viewing source and whether it qualified for the public playlist.'),
 'provincial': ('可按台名查找湖南卫视、东方卫视、浙江卫视等。下方列出首个解码进度及画面尺寸，便于选择线路。',
                'Find Hunan TV, Dragon TV from Shanghai and other provincial broadcasters. Compare measured startup times and video sizes for the feeds that passed.'),
 'local': ('按城市或台名查找苏州、吴江、湖南、广东等地的频道。有些电视台通过自家应用提供直播。',
           'Look up local broadcasters in Suzhou, Wujiang, Hunan, Guangdong and other areas. Some stations direct viewers to their own apps.'),
 'specialty': ('教育、电影、文化与专业频道按播出平台列出。免费时段、账号和订阅要求以发行方说明为准。',
               'Find education, film, arts and specialist channels by distributor. Check the provider for free viewing windows, login and subscription requirements.'),
 'hmt': ('从港台电视、澳视澳门和台湾公视等入口查找对应频道。共用观看页可能需要手动选台。',
         'Find RTHK, TDM and Taiwan Public Television Service among the broadcaster links below. Shared players may ask you to choose a channel.'),
 'us': ('查找美国新闻、体育、娱乐与地方新闻。频道名称会区分 NBC Sports NOW 等免费流媒体服务与相关电视品牌。',
        'Browse US news, sports and entertainment, including local news feeds. Use the full service name to distinguish streaming channels such as NBC Sports NOW from related networks.'),
 'apac': ('本组包含新加坡 CNA、日本 NHK World-Japan、韩国 Arirang TV 及澳大利亚新闻频道。',
          'Find services from Singapore, Japan, South Korea and Australia, including CNA and NHK World-Japan.'),
 'international': ('查找跨国新闻、纪录片、美食和旅游节目。可从每台的来源页核对地区限制。',
                   'Explore international news, documentaries, food and travel. Follow the publisher link to check availability in your region.'),
 'us-news': ('按频道语言筛选美国新闻和财经频道，同时列出地方新闻与全国性服务。',
             'Compare English-language US news and business services, including national outlets and local NBC newsrooms.'),
 'import-m3u': ('电视、手机和电脑都可以使用支持远程 M3U 与 HLS 的播放器。', 'Use a TV, phone or desktop player that supports remote M3U playlists and HLS.'),
 'verification': ('查看每条入选线路的测量依据，并在自己的网络上重跑检测。','Read the measurements behind each selected feed and repeat the check on your own network.')}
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

def render_row(c, feed, en, date, network, topics, regions, permalink, player):
    name = c.get('name_en', c['name']) if en else c['name']
    subtitle = c['publisher']
    if en and name != c['name']:
        subtitle = c['name'] + ' · ' + subtitle
    note = c.get('note_en' if en else 'note')
    if note:
        subtitle += ' · ' + note
    if c.get('language') == 'en':
        subtitle += ' · ' + ('English audio' if en else '英语节目')
    key = c['id']
    kind = 'm3u' if feed else 'web'
    status = 'M3U' if feed else ('Source page' if en else '网页入口')
    metric = ''
    if feed:
        mode = network if en else {'direct':'直连模式','proxy':'代理模式'}[network]
        metric = (f'<small class="line-meta">{mode} · {feed["width"]}×{feed["height"]} · '
                  f'{feed["startup"]:g} s · {date}</small>')
    source = 'Official site ↗' if en else '去官网 ↗'
    action = ''
    if player:
        label = ('Official player' if en else '官方播放器') if player[0] == 'embed' else ('Watch here' if en else '网页播放')
        action = f'<button type="button" hidden class="watch-button" data-player="{player[0]}" data-url="{escape(player[1])}" aria-haspopup="dialog">{label}</button>'
    return f'''<li class="channel" id="{key}" data-region="{c['region']}" data-section="{c['section']}" data-topic="{c['topic']}" data-kind="{kind}">
<div class="channel-name"><strong>{link(permalink, name)}</strong><small>{escape(subtitle)}</small>{action}</div>
<span class="channel-region">{escape(regions[c['region']][en])}</span><span class="channel-topic">{escape(topics[c['topic']][en])}</span>
<div class="channel-access"><span class="type type-{kind}">{status}</span>{metric}</div><a class="channel-link" href="{escape(c['page'])}">{source}</a></li>'''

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

def publish(channels, report, out, base, repo, subscription, date, sections, topics, regions, web, write, players):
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
            elif key=='us-news':
                indices = [c for c in channels if c['section']=='us' and c['topic'] in ('news','business') and c.get('language')=='en']
            n=len(indices)
            m=sum(c['id'] in feeds for c in indices)
            label=labels.get(key,'China and world live TV' if en else '中外电视直播实测')
            scope = (f'{n} channels · {m} in M3U · {sum(c["id"] in players for c in indices)} with in-page playback' if en else f'收录 {n} 台 · M3U 实测 {m} 台 · 站内播放 {sum(c["id"] in players for c in indices)} 台')
            heading=label if m or any(c['id'] in players for c in indices) else label+(' — official viewing links' if en else ' · 官方观看入口')
            title=heading+' | CN World IPTV'
            summary=f'{label}. {scope}. Playback check {date}.' if en else f'{label}。{scope}。最近音画检测 {date}。'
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
            meta+='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')+'</script>'
            browse='<nav class="browse" aria-label="'+('Browse topics' if en else '分组与指南')+'">'+' '.join(link(route(k),v) for k,v in labels.items() if k!=key)+'</nav>'
            rows='\n'.join(render_row(c,feeds.get(c['id']),en,date,report['network'],topics,regions,route(c['section'])+'#'+c['id'],players.get(c['id'])) for c in indices) if key not in ('verification','import-m3u') else ''
            if not key:
                def options(items):
                    return ''.join(f'<option value="{k}">{escape(v)}</option>' for k,v in items)
                values=dict(channels=n,onsite=len(players),m3u=m,web=n-m,verified=date,title=escape(title),description=escape(summary),subscription=escape(sub),repository=escape(repo),meta=meta,browse=browse,rows=rows,
                            sections=options((k,labels[k]) for k in sections),topics=options((k,v[en]) for k,v in topics.items()),regions='<button type="button" data-filter="all" aria-pressed="true">All</button>'+''.join(f'<button type="button" data-filter="{k}" aria-pressed="false">{escape(v[en])}</button>' for k,v in regions.items()))
                template=(web/('index.en.html' if en else 'index.html')).read_text()
                page=re.sub(r'\{\{(\w+)\}\}',lambda m:str(values[m[1]]),template)
            else:
                home=link(route(''),'CN World IPTV')
                other=link(route(key,not en),'中文' if en else 'English')
                evidence=repo+'/blob/main/'+('tools/atlas.py' if key=='verification' else 'data/verification.json' if key=='us-news' else 'data/channels.json')
                sources=link(evidence,'Evidence on GitHub' if en else '在 GitHub 查看依据')+' · '+link(local('verification.json'),'Playback report' if en else '实测数据')+' · '+link(local('browser-check.json'),'Browser playback checks' if en else '网页播放实测')+' · '+link(sub,'M3U')
                body=guide(key,en,sub,local('live.m3u'))
                legend=('Feed details show network mode, frame size, startup time and test date.' if en else '线路数据依次为网络模式、画面尺寸、起播耗时和检测日期。') if m and rows else ''
                page=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(summary)}">{meta}<link rel="stylesheet" href="{local('styles.css')}"><link rel="icon" href="{local('mark.png')}"></head><body><header class="masthead wrap">{home}<nav>{other} {link(repo,'GitHub ↗')}</nav></header><main class="wrap edition"><h1>{escape(heading)}</h1><p class="scope-count">{scope} · <time>{date}</time></p><p>{INTRO[key][en]}</p>{body}<p>{sources}</p><p>{legend}</p><ul class="channel-list">{rows}</ul>{browse}</main></body></html>'''
            if rows:
                script = f'<script src="{local("player.js")}" defer></script>'
                page = page.replace('</head>', script + '</head>')
            dest=out/path/'index.html'
            dest.parent.mkdir(parents=True,exist_ok=True)
            write(dest,page)
    if base:
        write(out/'sitemap.xml',ET.tostring(urls,encoding='utf-8',xml_declaration=True).decode()+'\n')
