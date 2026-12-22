"""用 Python 3.10+ 在仓库根目录执行 python docs/site/build.py。仅用标准库。"""
from pathlib import Path
from hashlib import sha256
from html import escape
from urllib.parse import quote
import json
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GIT = 'https://github.com/AIT-Community/code-to-video'
HOST = 'https://ait-community.github.io/code-to-video/'
CHECK = '--check' in sys.argv
FILMS = json.loads((HERE/'films.json').read_text(encoding='utf-8-sig'))
SKILLS = {
    'photoreal-tourism': '写实文旅', 'threejs-scenic-camera': '镜头运动',
    'threejs-living-book': '立体几何', 'threejs-breeze-trees': '树木与枝叶',
    'threejs-scenic-materials': '材质与光影', 'threejs-nature-motion': '风雨与海浪',
    'video-music-direction': '配乐与卡点', 'scenic-film-review': '音画复核',
    'motion-language-studio': '教程动效', 'wechat-article-cover': '封面设计',
    'wechat-cover-reframe': '多比例构图', 'blender-picturebook': 'Blender 逐帧绘本'
}
GROUPS = [
    ('场景与材质', '从一张实拍照片出发，把光线、树木和建筑放回同一片空间。', [0, 2, 3, 4]),
    ('运镜与动画', '让列车超过镜头，让船身跟着浪走，让小兔在院子里量影子。', [1, 5, 11]),
    ('配乐与剪辑', '把节拍换成帧号，安排乐器进场，再对照转场听一遍。', [6, 7, 8]),
    ('封面与排版', '为同一支片子挑选主画面，在横屏和竖屏里重新构图。', [9, 10])
]

def icon(name, size=20):
    paths = {
        'play':'<path fill="currentColor" stroke="none" d="M5 4.4c0-1.2 1.3-1.96 2.34-1.35l13 7.6a1.56 1.56 0 0 1 0 2.7l-13 7.6C6.3 21.56 5 20.8 5 19.6Z"/>',
        'code':'<path d="m7 7-5 5 5 5M17 7l5 5-5 5m-3-13-4 16"/>',
        'external':'<path d="M5 19 19 5M6 5h13v13"/>',
        'next':'<path d="m9 5 7 7-7 7"/>',
        'prev':'<path d="M15 5 8 12l7 7"/>',
        'close':'<path d="m5 5 14 14M5 19 19 5"/>',
        'left':'<path d="M21 12H3m7-7-7 7 7 7"/>',
        'right':'<path d="M3 12h18m-7-7 7 7-7 7"/>',
        'plus':'<path d="M4 12h16m-8-8v16"/>',
        'copy':'<rect width="13" height="13" x="8" y="8" rx="2"/><path d="M16 5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2"/>',
        'film':'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M2 9h20M7 4v5m5-5v5m5-5v5"/>',
        'time':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
        'grid':'<path fill="currentColor" stroke="none" d="M2 2h8.5v8.5H2zm11.5 0H22v8.5h-8.5zM2 13.5h8.5V22H2zm11.5 0H22V22h-8.5z"/>',
        'list':'<path d="M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13"/>',
        'book':'<path d="M12 6c-4-3-7-2-10-2v15c3-1 6-1 10 1 4-2 7-2 10-1V4c-3 0-6-1-10 2Zm0 0v14"/>',
        'folder':'<path d="M2 7V5a1 1 0 0 1 1-1h6l2 3h10l1 1v10l-1 2H3l-1-2V7Z"/>',
        'git':'<path stroke="none" fill="currentColor" d="M12 .9a11.35 11.35 0 0 0-3.59 22.12c.57.1.78-.24.78-.54v-2.1c-3.16.69-3.83-1.34-3.83-1.34-.52-1.31-1.26-1.66-1.26-1.66-1.03-.71.08-.69.08-.69 1.14.08 1.74 1.17 1.74 1.17 1.01 1.74 2.65 1.24 3.3.95.1-.74.4-1.24.72-1.52-2.52-.29-5.18-1.26-5.18-5.62 0-1.25.44-2.26 1.17-3.05-.12-.28-.51-1.44.11-3.01 0 0 .95-.31 3.12 1.16A10.86 10.86 0 0 1 12 6.39c.97 0 1.94.13 2.84.38 2.17-1.47 3.12-1.16 3.12-1.16.62 1.57.23 2.73.11 3.01.73.79 1.17 1.8 1.17 3.05 0 4.37-2.66 5.33-5.19 5.61.41.36.77 1.04.77 2.11v3.09c0 .3.21.65.79.54A11.35 11.35 0 0 0 12 .9Z"/>'
    }
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>'

def external(url, label, style='', extra=''):
    return f'<a class="{style}" href="{escape(url)}" target="_blank" rel="noopener noreferrer" {extra}>{label}</a>'

def github(path, label, style=''):
    p = path.partition('#')[0]
    assert (ROOT/p).exists(), p
    kind = 'tree' if (ROOT/p).is_dir() else 'blob'
    return external(f'{GIT}/{kind}/main/{quote(path,safe="/#")}', label, style)

def stamp(n):
    result = f'{int(n)//60:02d}:{int(n)%60:02d}'
    return result if n == int(n) else result + f'{n%1:.2f}'[1:].rstrip('0')

def safe(f):
    dest = ROOT/f
    if not dest.is_file():
        raise FileNotFoundError(f)
    return f

def media(f, suffix='.jpg'):
    return safe(f'docs/site/media/{f["slug"]}{suffix}')

def clip(f):
    return safe(f['clip']) if 'clip' in f else media(f, '.mp4')

def prepare():
    actual = {p.parent.relative_to(ROOT/'works').as_posix() for p in (ROOT/'works').rglob('prompt.md')}
    assert {f['id'] for f in FILMS} == actual, '请更新 films.json，作品目录与清单不一致'
    assert len({f['slug'] for f in FILMS}) == len(FILMS) == len(actual)
    assert set(SKILLS) == {p.parent.name for p in (ROOT/'skills').glob('*/SKILL.md')}
    for f in FILMS:
        assert re.fullmatch(r'[a-z0-9-]+',f['slug'])
        assert len(f.get('shots',[])) == len(f.get('frames',[]))
        f['path'] = 'works/'+f['id']
        f['prompt'] = safe(f['path']+'/prompt.md')
        original = (ROOT/f['prompt']).read_text(encoding='utf-8-sig')
        f['text'] = re.search(r'```text\s*\n(.*?)\n```',original,re.S)[1].strip()
        assert (not f.get('bili') or f['bili'] in original) and f['text']
        if f.get('mini'):
            f['gif'] = safe(f'{f["path"]}/{f["slug"]}.gif')
        safe(f'docs/site/media/{f["slug"]}.jpg')
        f['url'] = f.get('bili','') + ('?t='+str(f['start']) if f.get('start') else '')
        f['label'] = f['title'] + (' '+f['version'] if f.get('version') else '')
        f['link'] = 'films/'+f['slug']+'/'
        for label, link in f.get('sources',[]):
            filename, _, target = link.partition('#')
            src = ROOT/safe(filename)
            if target:
                assert max(map(int, re.findall(r'L(\d+)',target))) <= len(src.read_text(encoding='utf8').splitlines()), link

def brand(root):
    return f'<a class="brand" href="{root or "./"}" aria-label="Code to Video 首页"><img src="{root}docs/site/mark.svg" width="36" height="36" alt="">Code to Video</a>'

def head(label, desc, root, page, poster, home=False):
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
  <title>{escape(label)} | Code to Video</title>
  <meta name="description" content="{escape(desc)}">
  <meta property="og:site_name" content="Code to Video">
  <meta property="og:title" content="{escape(label)} | AIT Community">
  <meta property="og:type" content="website">
  <meta property="og:description" content="{escape(desc)}">
  <meta property="og:image" content="{HOST}{poster}">
  <meta property="og:url" content="{HOST}{page}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#090e16">
  <link rel="canonical" href="{HOST}{page}">
  <link rel="icon" href="{root}docs/site/mark.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}docs/site/gallery.css">
  <script defer src="{root}docs/site/gallery.js"></script>
</head>
<body id="top" class="{'home' if home else 'detail'}">
<a class="skip" href="#main">跳到正文</a>
<header class="topbar">
  <div class="wrap navline">
    {brand(root)}
    <nav aria-label="主导航">
      <a href="{root}#works" {'aria-current="page"' if home else ''}>作品集</a>
      <a href="{root}#craft">创作技能</a>
      <a href="{root}#community">交流群</a>
    </nav>
    {external(GIT,icon('git',20)+'<span>GitHub</span>'+icon('external',14),'github','aria-label="GitHub 仓库"')}
  </div>
</header>
"""

def meta(f):
    return f"""<div class="meta">
      <span>{icon('film',16)}{f['category']}</span>
      <span>{icon('code',17)}{f['engine'].split(' / ')[0]}</span>
      <span>{icon('time',16)}{stamp(f['seconds'])}</span>
    </div>"""

def hero():
    items=[]
    selected = [f for f in FILMS if not f.get('mini')]
    for i,f in enumerate(selected):
        title = f['title']
        version = f'<span class="version">{f["version"]}</span>' if f.get('version') else ''
        level = "h1" if not i else "h2"
        items.append(f"""<article class="feature {f['slug']}" aria-label="{escape(f['label'])}" {'' if not i else 'hidden'}>
    <img class="backdrop" src="{media(f)}" alt="{f['alt']}" {'fetchpriority="high"' if not i else 'loading="lazy"'} width="1920" height="1080">
    <div class="wrap feature-inner">
      <div class="intro">
        <div class="title-line"><{level} class="feature-title">{title}</{level}>{version}</div>
        {meta(f)}
        <p class="synopsis">{escape(f['lead'])}</p>
        <div class="actions">
          <a class="btn primary preview" href="{clip(f)}" data-name="{escape(f['label'])}" data-link="{f['link']}" data-start="{f['clipStart']}">{icon('play',18)}播放片段</a>
          <a class="btn outline" href="{f['link']}">{icon('code')}创作拆解</a>
        </div>
      </div>
    </div>
  </article>""")
    marks=''.join(f'<button aria-label="选择{escape(f["label"])}" aria-pressed="{"true" if i==0 else "false"}" data-pick="{i}"></button>' for i,f in enumerate(selected))
    return f"""<main id="main">
  <section class="cinema" aria-label="精选短片" aria-roledescription="轮播">
  {chr(10).join(items)}
  <div class="wrap remote js-only">
    <div class="chooser">
      <span class="index num">01</span>
      <div class="chapters">{marks}</div>
      <span class="total num">{len(selected):02}</span>
      <button class="circle prev" aria-label="上一部">{icon('prev')}</button>
      <button class="circle next" aria-label="下一部">{icon('next')}</button>
      <span class="sr" aria-live="polite" id="announce"></span>
    </div>
  </div>
  </section>"""

def tiles():
    filters = ['全部', '短片', '立体书', '手卷', '桌面微景']
    tabs = ''.join(f'<button data-filter="{key}" aria-pressed="{str(not n).lower()}">{key}</button>' for n,key in enumerate(filters))
    rows=[]
    shorts = [f for f in FILMS if not f.get('mini')]
    ordered = shorts[1:] + shorts[:1] + [f for f in FILMS if f.get('mini')]
    for f in ordered:
        mini = f.get('mini')
        category = f['category'] if mini else '短片'
        source = f['gif'] if mini else clip(f)
        sub = f['version'] if f.get('version') else f['engine']
        rows.append(f"""<article class="tile {f['slug']}" data-kind="{category}">
      <a href="{f['link']}" aria-label="查看{escape(f['label'])}的创作拆解">
        <div class="still" data-media="{source}">
          <img src="{media(f)}" loading="lazy" decoding="async" alt="{escape(f.get('alt',f['lead']))}" width="640" height="360">
          <span class="length num" title="正片时长">{stamp(f['seconds'])}</span>
        </div>
        <div class="tile-text">
          <h3>{escape(f['title'])}</h3>
          <div class="caption"><span>{f['category']}</span><span>{escape(sub)}</span></div>
          <p class="tile-note">{escape(f['lead'])}</p>
        </div>
        <span class="tile-open">{icon('right')}</span>
      </a>
    </article>""")
    return f"""<section id="works" class="wrap catalogue" aria-labelledby="works-title">
    <div class="toolbar">
      <div class="total-title"><h2 id="works-title">作品展映</h2><span class="count num" aria-live="polite">{len(FILMS)}</span></div>
      <div class="filters js-only" role="group" aria-label="作品类别">{tabs}</div>
      <div class="views js-only" role="group" aria-label="展示方式">
        <button data-view="grid" aria-label="网格视图" aria-pressed="true">{icon('grid',18)}</button>
        <button data-view="list" aria-label="列表视图" aria-pressed="false">{icon('list')}</button>
      </div>
    </div>
    <div class="collection" data-layout="grid" data-all="true">
    {chr(10).join(rows)}
    </div>
  </section>"""

def skill_link(slug):
    return github('skills/'+slug+'/SKILL.md',SKILLS[slug]+icon('external',14),'out')

def craft():
    groups=[]
    for label,desc,ids in GROUPS:
        links = ''.join(skill_link(list(SKILLS)[i]) for i in ids)
        groups.append(f"""<div class="group">
          <h3>{label}</h3><p>{desc}</p>
          <div class="links">{links}</div>
        </div>""")
    return f"""<section class="wrap band" id="craft" aria-labelledby="skills-title">
      <div class="tagline"><h2 id="skills-title"><span>从一个镜头，</span><br><span>学一门创作技能。</span></h2>
      {github('skills/README.md','全部 '+str(len(SKILLS))+' 个 Skills'+icon('external',16),'out accent')}</div>
      <div class="groups">{chr(10).join(groups)}</div>
    </section>"""

def community(root):
    path = safe('docs/assets/wechat-group.png')
    version = sha256((ROOT/path).read_bytes()).hexdigest()[:12]
    qr = f'{root}{path}?v={version}'
    return f"""<section id="community" class="club" aria-labelledby="club-title">
    <div class="wrap club-inner">
      <div>
        <h2 id="club-title">微信交流群</h2>
        <p>小雨AI验货局 &amp; AIT社区 1 群</p>
        <p class="muted">带上你正在做的镜头，一起聊运镜、配乐和实现它的代码。</p>
        <p class="deadline" data-until="2026-12-29T00:00:00+08:00">请在 2026 年 12 月 29 日前用微信扫码，或保存原图后在微信中识别。</p>
        <a class="btn outline" href="{qr}" download="wechat-group.png">保存二维码</a>
      </div>
      <a class="qr" href="{qr}" aria-label="查看入群二维码原图"><img src="{qr}" width="444" height="462" loading="lazy" alt="小雨AI验货局与 AIT社区 1 群微信二维码"></a>
    </div>
  </section>"""

def foot(root):
    return f"""</main>
<footer>
  <div class="wrap footline">
    <a href="{root}#top" class="brand"><img src="{root}docs/site/mark.svg" alt="" width="28" height="28">Code to Video</a>
    <div class="links">
      {external('https://github.com/AIT-Community','AIT Community')}
      {external(GIT,'GitHub')}
      {external(GIT+'/issues','反馈建议')}
      {github('README.zh-CN.md#素材来源','短片署名')}
      {github('works/miniatures/README.md#素材署名','微景署名')}
      {github('LICENSE','MIT 许可')}
    </div>
  </div>
</footer>
</body>
</html>
"""

def theatre():
    return f"""<dialog id="theatre" aria-labelledby="now">
  <div class="dialog-top"><h2 id="now">片段预览</h2><button class="close circle" aria-label="关闭预览">{icon('close')}</button></div>
  <video controls playsinline preload="none" poster="{media(FILMS[0])}" aria-label="有声预览"></video>
  <p class="error" hidden>预览加载失败。可在创作拆解页查看分镜和播放链接。</p>
  <div class="dialog-bottom"><span class="clip-note"></span><a class="out accent" href="#works">创作拆解{icon('right',16)}</a></div>
</dialog>"""

def home():
    title='代码视频作品集'
    desc='观看 AIT Community 的代码短片、立体书与手卷。对照分镜找源码，复制创作提示词，探索 Three.js、Python 和配乐技巧。'
    return head(title, desc, '', '', media(FILMS[0]), True)+hero()+tiles()+craft()+community('')+theatre()+foot('')

def player(f):
    poster = '../../'+media(f)
    if f.get('mini'):
        return f"""<figure class="movie small-movie">
          <div class="screen"><img class="loop" data-poster="{poster}" src="../../{f['gif']}" alt="{escape(f['lead'])}"></div>
          <figcaption><a href="../../{f['gif']}" class="out">原速动图{icon('external',14)}</a>
          <button class="js-only still-toggle">暂停动图</button></figcaption></figure>"""
    a = f['clipStart']
    note = 'G 版有声片段' if f['slug']=='astra63' else '有声片段'
    return f"""<figure class="movie"><div class="screen">
          <video controls preload="none" playsinline poster="{poster}" aria-label="{escape(f['label'])}片段" src="../../{clip(f)}"></video></div>
          <figcaption><span>{note}　{stamp(a)} 至 {stamp(a+10)}</span><a href="../../{clip(f)}" class="out">单独打开{icon('external',14)}</a></figcaption></figure>"""

def sequence(f):
    if f.get('mini'):
        return ''
    cards=[]
    for i,((t,caption),frame) in enumerate(zip(f['shots'],f['frames'])):
        src = '../../'+media(f,f'-{i+1}.jpg')
        cards.append(f"""<li><a href="{src}" class="enlarge" aria-label="放大查看第 {frame} 秒画面">
            <img src="{src}" width="640" height="360" alt="{escape(caption)}" loading="lazy"></a>
            <span class="num">{t}</span><p>{escape(caption)}</p></li>""")
    return f"""<section class="sequence">
      <h2>分镜时间线</h2>
      <p class="muted">时间从正片开头计算。下方标注每段的起点，画面取自该段。</p>
      <ol>{chr(10).join(cards)}</ol>
    </section>"""

def sources(f):
    mini=f.get('mini')
    sky=f['slug'].startswith('astra')
    path=f['path']
    links=[]
    for label, ref in f.get('sources',[]):
        name=ref.rsplit('/',1)[-1].replace('#', ' ')
        text = f'{icon("code")}<span>{label}<small>{name}</small></span>{icon("external",16)}'
        links.append(github(ref,text,'resource'))
    if mini:
        links.append(github('works/miniatures/README.md#素材署名',icon('book')+'<span>纸上微景系列与素材署名</span>'+icon('external',16),'resource'))
    note = '仓库提供原速动图与完整提示词，尚未收录本片的独立工程。' if mini else '本片开放了创作提示词，下方列出共用实现和制作资料。' if sky else '打开文件可跳到对应的实现位置。仓库收录了关键片段的示例。'
    return f"""<aside id="sources">
      <h2>{'创作资料' if mini or sky else '源码与资料'}</h2>
      <p class="muted">{note}</p>
      {''.join(links)}
      {github(f['prompt'],icon('book')+'<span>提示词原文<small>prompt.md</small></span>'+icon('external',16),'resource')}
      {github(path,icon('folder')+'<span>作品目录</span>'+icon('external',16),'resource')}
      <h3>相关技能</h3>
      <div class="links">{''.join(skill_link(key) for key in f['skills'])}</div>
    </aside>"""

def page(f,nxt):
    teaser = head(f['label'],f['lead'],'../../',f['link'],media(f))
    action = external(f['url'],icon('play',16)+f['videoLabel'],'btn primary') if f.get('bili') else '<a href="#prompt" class="btn primary">查看完整提示词</a>'
    jump = '制作资料' if f.get('mini') or f['slug'].startswith('astra') else '查看源码'
    tips = ''.join(f'<div class="tip"><h3>{escape(name)}</h3><p>{escape(text)}</p></div>' for name,text in f['tips'])
    credit = '<p class="credit">地图数据 © '+external('https://www.openstreetmap.org/copyright','OpenStreetMap contributors')+'</p>' if f['slug']=='changchun-winter' else ''
    heading = f['title']
    fps = f'<span>{f["fps"]} fps</span>' if f.get('fps') else ''
    duration = f'<span>片长 {f["seconds"]} 秒</span>' if f.get('seconds') else ''
    return teaser+f"""<main id="main" class="wrap work">
  <a class="out back" href="../../#works">{icon('left',18)}返回作品集</a>
  <section class="spread">
    {player(f)}
    <div class="brief">
      <h1>{escape(heading)}</h1>
      <p class="subtitle">{escape(f['subtitle'])}</p>
      <div class="facts"><span>{f['engine']}</span>{duration}{fps}</div>
      <p>{escape(f['story'])}</p>
      <div class="actions">{action}<a href="#sources" class="btn outline">{icon('code',18)}{jump}</a></div>
      {credit}
    </div>
  </section>
  {sequence(f)}
  <div class="notes">
    <div>
      <section class="tips"><h2>镜头怎么做</h2>{tips}</section>
      <section id="prompt">
        <div class="line"><h2>完整提示词</h2><button class="out accent js-only" data-copy>{icon('copy',18)}<span aria-live="polite">复制提示词</span></button></div>
        <pre tabindex="0">{escape(f['text'])}</pre>
      </section>
    </div>
    {sources(f)}
  </div>
  <div class="chain">
    <a href="../../#works" class="out">{icon('left',18)}作品集</a>
    <a href="../../{nxt['link']}" class="out">下一部　{escape(nxt['label'])}{icon('right',18)}</a>
  </div>
  <dialog class="lightbox"><button class="circle close" aria-label="关闭大图">{icon('close')}</button></dialog>
"""+foot('../../')

def save(file, content):
    content = '\n'.join(line.rstrip() for line in content.splitlines())+'\n'
    dest=ROOT/file
    if CHECK:
        if not dest.exists() or dest.read_text(encoding='utf-8') != content:
            raise SystemExit('页面待重新生成 '+file)
    else:
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(content,encoding='utf8',newline='\n')

if __name__=='__main__':
    prepare()
    save('index.html',home())
    for i,film in enumerate(FILMS):
        save(film['link']+'index.html',page(film,FILMS[(i+1)%len(FILMS)]))
    save('404.html',head('找不到这部作品','返回 Code to Video 作品集。',HOST,'404.html',media(FILMS[0]))+f'<main id="main" class="wrap missing"><h1>这帧走丢了。</h1><p>链接可能已经变更。</p><a class="btn primary" href="{HOST}">返回作品集</a></main>'+foot(HOST))
    print('已核对' if CHECK else '已生成', len(FILMS),'部作品，',len(SKILLS),'个创作技能')
