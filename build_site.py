# -*- coding: utf-8 -*-
"""X 长读 · 静态收录站生成器

用法（在本目录下）：
    python build_site.py

输入：
    content/site.json                 站点信息
    content/articles/<slug>.json      每篇文章一份数据
输出：
    index.html                        收录目录首页
    articles/<slug>/index.html        文章长读页
    sitemap.xml                       站点地图
    README.md                         仓库说明

新增文章：把 <slug>.json 放进 content/articles/，在站点根执行 python build_site.py 即可。
"""
import json, os, glob, html, re
from datetime import date

BASE = os.path.dirname(os.path.abspath(__file__))
CONTENT = os.path.join(BASE, 'content')

def esc(s):
    return html.escape(str(s), quote=False)

def esc_attr(s):
    return html.escape(str(s), quote=True)

_SEC_NUM = re.compile(r'^\s*(?:\d{1,2}\s*[|｜丨]\s*|\d{1,2}\s*[.、．]\s*|\d{2}\s+)')

def clean_sec_title(t):
    """剥掉标题自带的前导编号（模板会统一补 01/02…），避免「01 01｜…」重复"""
    t = (t or '').strip()
    s = _SEC_NUM.sub('', t, count=1).strip()
    return s or t

def load_site():
    return json.load(open(os.path.join(CONTENT, 'site.json'), encoding='utf-8'))

def load_articles():
    arts = []
    for p in sorted(glob.glob(os.path.join(CONTENT, 'articles', '*.json'))):
        a = json.load(open(p, encoding='utf-8'))
        a.setdefault('slug', os.path.splitext(os.path.basename(p))[0])
        arts.append(a)
    arts.sort(key=lambda a: (a.get('source', {}).get('date') or a.get('collected') or '', a['slug']), reverse=True)
    return arts

# ---------------------------------------------------------------- helpers
def plain(b):
    if 'text' in b:
        return b['text']
    return ''.join(r['t'] for r in b.get('runs', []))

def runs_html(runs):
    out = []
    for r in runs:
        t = esc(r['t']).replace('\n', '<br>')
        if '**' in t:  # 原文残留的 Markdown 粗体标记
            t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
        if r.get('l'):
            t = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc_attr(r['l']), t)
        if r.get('b'):
            t = '<strong>%s</strong>' % t
        out.append(t)
    return ''.join(out)

def article_metrics(a):
    blocks = list(a.get('intro', [])) + [b for s in a.get('sections', []) for b in s['blocks']]
    chars = 0
    figs = 0
    for b in blocks:
        t = b['type']
        if t == 'p':
            chars += len(plain(b))
        elif t in ('ul', 'ol'):
            chars += sum(len(plain({'runs': r})) for r in b['items'])
        elif t == 'img':
            figs += 1
    return {'chars': chars, 'figures': figs, 'sections': len(a.get('sections', []))}

def fmt_num(n):
    return '{:,}'.format(n)

def date_dot(d):
    return (d or '').replace('-', '.')

# ---------------------------------------------------------------- blocks
def render_blocks(blocks, prefix, fig_counter, is_intro=False):
    out = []
    lead_done = False
    for b in blocks:
        t = b['type']
        if t == 'p':
            txt = plain(b)
            cls = 'p'
            if b.get('kicker'):
                cls += ' kicker'
            if is_intro and not lead_done and 'kicker' not in cls and len(txt) > 18:
                cls += ' lead'
                lead_done = True
            out.append('<p class="%s">%s</p>' % (cls, runs_html(b['runs'])))
        elif t == 'h3':
            out.append('<h3 class="subsec">%s</h3>' % esc(b['text']))
        elif t == 'quote':
            cite = b.get('cite')
            cite_html = '<footer>%s</footer>' % esc(cite) if cite else ''
            out.append('<blockquote class="bq"><p>%s</p>%s</blockquote>' % (runs_html(b['runs']), cite_html))
        elif t == 'tweet':
            out.append('<p class="tref"><a href="%s" target="_blank" rel="noopener">查看这条帖子 ↗</a></p>' % esc_attr(b['url']))
        elif t in ('ul', 'ol'):
            tag = 'ul' if t == 'ul' else 'ol'
            lis = ''.join('<li>%s</li>' % runs_html(r) for r in b['items'])
            out.append('<%s class="lst %s">%s</%s>' % (tag, tag, lis, tag))
        elif t == 'img':
            fig_counter[0] += 1
            n = '%02d' % fig_counter[0]
            src = prefix + 'assets/img/%s.jpg' % b['mediaId']
            cap = b.get('caption', '')
            dims = ''
            if b.get('w') and b.get('h'):
                dims = ' width="%d" height="%d"' % (int(b['w']), int(b['h']))
            out.append(
                '<figure class="fig reveal" id="fig-%s">'
                '<a class="fig-frame" href="%s" aria-label="放大查看图 %s">'
                '<img src="%s" alt="%s"%s loading="lazy" decoding="async"></a>'
                '<figcaption><span class="fig-no">图 %s</span><span>%s</span></figcaption>'
                '</figure>' % (n, src, n, src, esc_attr(cap[:60]), dims, n, esc(cap))
            )
    return '\n'.join(out)

# ---------------------------------------------------------------- shared chrome
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='12' fill='%231c1915'/%3E"
           "%3Ctext x='30' y='45' font-family='Georgia,serif' font-style='italic' font-weight='700' "
           "font-size='38' text-anchor='middle' fill='%23e0704f'%3EX%3C/text%3E%3C/svg%3E")

def topbar(site, home_href, with_toc=False):
    toc = ('<button class="toc-btn" id="tocBtn" type="button" aria-label="打开目录">'
           '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
           '<path d="M4 7h16M4 12h16M4 17h10"/></svg>目录</button>') if with_toc else ''
    return f'''<header class="topbar" id="topbar">
  <a class="brand" href="{home_href}" aria-label="{esc_attr(site['name'])} 首页">
    <span class="brand-badge">X</span>
    <span class="brand-sep"></span>
    <span class="brand-name">{esc(site['name'].replace('X ', ''))}</span>
    <span class="brand-sep"></span>
    <span class="brand-sub">{esc(site.get('name_en', ''))} · 收录</span>
  </a>
  <div class="topbar-right">
    <button class="icon-btn" id="themeBtn" type="button" aria-label="切换深浅色主题" title="切换主题">
      <svg class="i-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
      <svg class="i-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M4.2 4.2l1.6 1.6M18.2 18.2l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.2 19.8l1.6-1.6M18.2 5.8l1.6-1.6"/></svg>
    </button>
    {toc}
  </div>
</header>'''

def footer(site, articles, home_href, current_slug=None):
    rows = ['<a href="%s">全部长读 · 收录目录</a>' % home_href]
    for a in articles:
        href = home_href + 'articles/%s/' % a['slug']
        label = esc(a['title'])
        if a['slug'] == current_slug:
            rows.append('<a href="%s" aria-current="page">%s</a>' % (href, label))
        else:
            rows.append('<a href="%s">%s</a>' % (href, label))
    repo = site.get('repo', '')
    repo_link = ('<a href="%s" target="_blank" rel="noopener">项目仓库 GitHub ↗</a>' % esc_attr(repo)) if repo else ''
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand-col">
        <p class="foot-brand"><span class="fb-badge">X</span>{esc(site['name'].replace('X ', ''))} · {esc(site.get('name_en', ''))}</p>
        <p class="foot-desc">{esc(site.get('tagline', ''))}。{esc(site.get('desc', ''))}</p>
      </div>
      <div class="foot-col">
        <h4>收录目录</h4>
        {''.join(rows)}
      </div>
      <div class="foot-col">
        <h4>版权与说明</h4>
        <span>原文版权归原作者所有</span>
        <span>中文翻译版权归译者所有</span>
        <span>全文仅供学习交流，非商业用途</span>
        <span>如原作者或译者要求，即行下架</span>
        {repo_link}
      </div>
    </div>
    <div class="foot-bottom">
      <span>仅供学习交流 · 版权归原作者所有</span>
      <span>静态页面 · GitHub Pages</span>
    </div>
  </div>
  <div class="foot-mark" aria-hidden="true">X</div>
</footer>'''

def to_top():
    return ('<button class="to-top" id="toTop" type="button" aria-label="回到顶部">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="M12 19V5M6 11l6-6 6 6"/></svg></button>')

# ---------------------------------------------------------------- article page
def render_article(site, a, articles):
    prefix = '../../'
    home_href = '../../'
    m = article_metrics(a)
    title = a['title']
    author = a.get('author') or {}
    translator = a.get('translator') or {}
    source = a.get('source') or {}

    # --- byline
    byline = [
        '<li><span class="k">作者</span>%s</li>' % (
            '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc_attr(author['url']), esc(author['name'])) if author.get('url') else esc(author.get('name', ''))),
    ]
    if translator.get('name'):
        byline.append('<li><span class="k">译者</span>%s</li>' % (
            '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc_attr(translator['url']), esc(translator['name'])) if translator.get('url') else esc(translator.get('name', ''))))
    byline += [
        '<li><span class="k">出处</span><span>%s</span></li>' % esc(source.get('text', '')),
        '<li class="opt"><span class="k">整理</span><span>可视化长读</span></li>',
    ]
    byline_html = '\n          '.join(byline)

    # --- hero stats
    stats_html = []
    for s in a.get('hero_stats', []):
        long_cls = ' long' if s.get('long') else ''
        num = esc(s.get('num', ''))
        if s.get('suffix'):
            num = esc(s['num']) + ' <span class="unit">%s</span>' % esc(s['suffix'])
        stats_html.append(f'<div class="stat"><span class="stat-num{long_cls}">{num}</span><span class="stat-label">{esc(s.get("label", ""))}</span></div>')
    stats_html = '\n        '.join(stats_html)

    # --- brief
    brief = a.get('brief', {})
    cards_html = '\n'.join(
        f'''<article class="card reveal">
  <div class="card-top"><span class="card-no">{i + 1:02d}</span><span class="card-tag">{esc(c.get("tag", ""))}</span></div>
  <h3>{esc(c.get("title", ""))}</h3>
  <p>{esc(c.get("text", ""))}</p>
  <span class="card-more">阅读该节 <span aria-hidden="true">→</span></span>
  <a class="card-link" href="#{esc_attr(c.get("href", ""))}" aria-label="跳转到 {esc_attr(c.get('title', ''))}"></a>
</article>''' for i, c in enumerate(brief.get('cards', [])))
    pull = brief.get('pull')
    pull_html = ''
    if pull:
        pull_html = f'''<blockquote class="pull reveal">
      <p>{esc(pull.get("text", ""))}</p>
      <footer>{esc(pull.get("cite", ""))}</footer>
    </blockquote>'''
    brief_html = ''
    if brief.get('cards'):
        brief_html = f'''<section class="brief wrap" id="brief">
    <div class="brief-head">
      <div>
        <p class="eyebrow">{esc(brief.get('label', "Editor's Brief · 编者速览"))}</p>
        <h2>{esc(brief.get('title', '一分钟看懂这篇长文'))}</h2>
      </div>
      <p class="brief-note">{esc(brief.get('note', ''))}</p>
    </div>
    <div class="cards">
{cards_html}
    </div>
    {pull_html}
  </section>'''

    # --- toc
    toc_items = ['<a href="#brief" data-target="brief"><span class="n">✦</span><span>编者速览</span></a>',
                 '<a href="#intro" data-target="intro"><span class="n">00</span><span>引言</span></a>']
    for i, s in enumerate(a.get('sections', []), 1):
        toc_items.append('<a href="#s%02d" data-target="s%02d"><span class="n">%02d</span><span>%s</span></a>' % (i, i, i, esc(clean_sec_title(s['title']))))
    toc_html = '\n          '.join(toc_items)

    # --- source card
    src_rows = []
    for r in a.get('source_rows', []):
        v = esc(r['v'])
        if r.get('url'):
            v = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc_attr(r['url']), v)
        src_rows.append('<div class="src-row"><span class="k">%s</span><span class="v">%s</span></div>' % (esc(r['k']), v))
    src_html = '\n          '.join(src_rows)
    disclaimer = esc(a.get('disclaimer', '仅供学习交流，版权归原作者所有。'))

    # --- intro + sections
    fig_counter = [0]
    intro_html = render_blocks(a.get('intro', []), prefix, fig_counter, is_intro=True)
    sec_html = []
    for i, s in enumerate(a.get('sections', []), 1):
        sec_html.append(
            '<section class="sec reveal" id="s%02d">\n  <div class="sec-head"><span class="sec-no">%02d</span><h2>%s</h2></div>\n%s\n</section>'
            % (i, i, esc(clean_sec_title(s['title'])), render_blocks(s['blocks'], prefix, fig_counter)))
    sec_html = '\n\n'.join(sec_html)

    sig = a.get('signature', {})
    sig_html = ''
    if sig:
        sig_html = f'''<div class="sig">
        <div>
          <div class="sig-name">{esc(sig.get("name", ""))}</div>
          <div class="sig-role">{esc(sig.get("role", ""))}</div>
        </div>
        <div class="sig-note">{sig.get("note", "")}</div>
      </div>'''

    title_tag = '%s · %s' % (title, site['name'])
    desc = a.get('summary', '')
    og_image = prefix + a.get('cover', '')
    cover_src = prefix + a.get('cover', '')
    cover_alt = a.get('cover_alt', title)
    cw, ch = (a.get('cover_size') or [1600, 800])[:2]
    src_date = date_dot(source.get('date'))
    post_url = source.get('translated_post') or source.get('original_post') or '#'
    if a.get('title_year'):
        h1_html = ('<h1><span class="h1-year"><i>%s</i><span class="yr-cn">年，</span></span>'
                   '<span class="h1-main">%s</span></h1>') % (esc(a.get('title_year', '')), esc(a.get('title_rest', title)))
    else:
        h1_html = '<h1 class="h1-plain"><span class="h1-main">%s</span></h1>' % esc(title)
    hero_en = ('<p class="hero-en">%s</p>' % esc(a['title_en'])) if a.get('title_en') else ''
    if translator.get('name'):
        meta_author = '%s（原著）· %s（中译）' % (author.get('name', ''), translator.get('name', ''))
        disclaimer_full = ('%s　原文版权归原作者 %s 所有，中文翻译由 %s 完成；本页为静态阅读整理，无任何商业用途。'
                           % (disclaimer, author.get('name', ''), translator.get('name', '')))
    else:
        meta_author = author.get('name', '')
        disclaimer_full = ('%s　版权归原作者 %s 所有；本页为静态阅读整理，无任何商业用途。'
                           % (disclaimer, author.get('name', '')))

    html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title_tag)}</title>
<meta name="description" content="{esc_attr(desc)}">
<meta name="author" content="{esc_attr(meta_author)}">
<meta name="theme-color" content="#f2e9d8">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc_attr(title)}">
<meta property="og:description" content="{esc_attr(desc)}">
<meta property="og:image" content="{esc_attr(og_image)}">
<link rel="icon" href="{FAVICON}">
<script>document.documentElement.classList.add('js');</script>
<link rel="stylesheet" href="{prefix}assets/site.css">
</head>
<body class="page-article">
<div class="progress" id="bar"></div>

{topbar(site, home_href, with_toc=True)}

<main id="top">
  <section class="hero">
    <div class="hero-bg" aria-hidden="true">
      <svg viewBox="0 0 700 440" fill="none" stroke="var(--accent)" stroke-width="1.1" preserveAspectRatio="xMaxYMax slice">{''.join('<path d="M -20 %d C 260 %d, 430 %d, 520 %d S 640 %d, 700 %d" />' % (420 - i * 38, 420 - i * 38, 408 - i * 34, 372 - i * 30, 250 - i * 24, 40 - i * 26) for i in range(7))}</svg>
    </div>
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <a class="back-link" href="{home_href}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 18l-6-6 6-6"/></svg>收录目录</a>
        <p class="eyebrow">{esc(a.get('eyebrow', 'X Long Read · 中文翻译版'))}</p>
        {h1_html}
        {hero_en}
        <ul class="byline">
          {byline_html}
        </ul>
        <div class="hero-actions">
          <a class="btn btn-primary" href="#intro">开始阅读
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v14M6 13l6 6 6-6"/></svg>
          </a>
          <a class="btn btn-ghost" href="{esc_attr(post_url)}" target="_blank" rel="noopener">查看原帖
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 17L17 7M8 7h9v9"/></svg>
          </a>
        </div>
      </div>
      <figure class="hero-cover">
        <img src="{esc_attr(cover_src)}" alt="{esc_attr(cover_alt)}" width="{cw}" height="{ch}">
        <figcaption><span>ORIGINAL COVER</span><span>{src_date}</span></figcaption>
      </figure>
    </div>
    <div class="wrap">
      <div class="stats reveal">
        {stats_html}
      </div>
    </div>
  </section>

  {brief_html}

  <div class="wrap layout">
    <aside class="toc" aria-label="文章目录">
      <p class="toc-title">Contents · 目录</p>
      <nav class="toc-list">
          {toc_html}
      </nav>
    </aside>

    <article class="paper" id="article">
      <div class="src">
        <div class="src-grid">
          {src_html}
        </div>
        <p class="disclaimer">{disclaimer_full}</p>
      </div>

      <div id="intro">
        <p class="intro-label">PROLOGUE · 引言</p>
{intro_html}
      </div>

{sec_html}

      {sig_html}
    </article>
  </div>
</main>

{footer(site, articles, home_href, current_slug=a['slug'])}

<div class="drawer" id="drawer" aria-hidden="true">
  <div class="drawer-bg" data-close></div>
  <div class="drawer-panel" role="dialog" aria-modal="true" aria-label="文章目录">
    <div class="drawer-top">
      <span>Contents · 目录</span>
      <button class="icon-btn" type="button" data-close aria-label="关闭目录">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>
      </button>
    </div>
    <nav class="toc-list">
          {toc_html}
    </nav>
  </div>
</div>

<div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="图片预览">
  <button class="lb-close" type="button" id="lbClose" aria-label="关闭预览">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>
  </button>
  <img id="lbImg" alt="">
  <p class="lb-cap" id="lbCap"></p>
</div>

{to_top()}

<script src="{prefix}assets/site.js" defer></script>
</body>
</html>
'''
    out_dir = os.path.join(BASE, 'articles', a['slug'])
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8').write(html_doc)
    return m

# ---------------------------------------------------------------- home (catalog)
def render_home(site, articles, metrics):
    total_sections = sum(metrics[a['slug']]['sections'] for a in articles)
    total_figs = sum(metrics[a['slug']]['figures'] for a in articles)
    total_chars = sum(metrics[a['slug']]['chars'] for a in articles)
    n = len(articles)

    def tags_html(a):
        return '<ul class="card-tags">%s</ul>' % ''.join('<li>%s</li>' % esc(t) for t in a.get('tags', []))

    def q_attr(a):
        s = ' '.join([a['title'], a.get('title_en', ''), a.get('summary', ''),
                      (a.get('author') or {}).get('name', ''), (a.get('translator') or {}).get('name', ''),
                      ' '.join(a.get('tags', []))])
        return esc_attr(s)

    def tags_attr(a):
        return esc_attr('|'.join(a.get('tags', [])))

    def meta_html(a):
        tr = (a.get('translator') or {}).get('name')
        rows = ['<li><span class="k">作者</span>%s</li>' % esc((a.get('author') or {}).get('name', ''))]
        if tr:
            rows.append('<li><span class="k">译者</span>%s</li>' % esc(tr))
        rows.append('<li><span class="k">原文</span>%s</li>' % date_dot(a.get('source', {}).get('date')))
        rows.append('<li><span class="k">收录</span>%s</li>' % date_dot(a.get('collected')))
        return '<ul class="cat-meta">%s</ul>' % ''.join(rows)

    def en_html(a):
        return ('<p class="cat-en">%s</p>' % esc(a['title_en'])) if a.get('title_en') else ''

    def stats_line(a):
        m = metrics[a['slug']]
        seg = []
        if m['sections']:
            seg.append('%d 节' % m['sections'])
        if m['figures']:
            seg.append('%d 图' % m['figures'])
        seg.append('约 %d 分钟' % a.get('read_minutes', 10))
        return ' · '.join(seg)

    feature_html = ''
    grid_html = ''
    if articles:
        f = articles[0]
        fm = metrics[f['slug']]
        feature_html = f'''<article class="cat-feature catalog-item reveal" data-tags="{tags_attr(f)}" data-q="{q_attr(f)}">
      <a class="cat-feature-cover" href="articles/{f['slug']}/" aria-label="进入长读：{esc_attr(f['title'])}">
        <img src="{esc_attr(f.get('cover', ''))}" alt="{esc_attr(f.get('cover_alt', f['title']))}" width="{f.get('cover_size', [1600, 800])[0]}" height="{f.get('cover_size', [1600, 800])[1]}">
        <span class="plate">NO. 01 · 最新收录</span>
      </a>
      <div class="cat-feature-body">
        {tags_html(f)}
        <h3><a href="articles/{f['slug']}/">{esc(f['title'])}</a></h3>
        {en_html(f)}
        <p class="cat-summary">{esc(f.get('summary', ''))}</p>
        {meta_html(f)}
        <div class="cat-foot">
          <span class="cat-stats">{stats_line(f)} · 约 {fmt_num(fm['chars'])} 字</span>
          <a class="btn btn-primary" href="articles/{f['slug']}/">进入长读
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
          </a>
        </div>
      </div>
    </article>'''

        rest = articles[1:]
        if rest:
            cards = []
            for a in rest:
                cards.append(f'''<a class="cat-card catalog-item reveal" href="articles/{a['slug']}/" data-tags="{tags_attr(a)}" data-q="{q_attr(a)}">
        <div class="cat-card-cover"><img src="{esc_attr(a.get('cover', ''))}" alt="{esc_attr(a.get('cover_alt', a['title']))}" loading="lazy" width="{a.get('cover_size', [1600, 800])[0]}" height="{a.get('cover_size', [1600, 800])[1]}"></div>
        <div class="cat-card-body">
          {tags_html(a)}
          <h3>{esc(a['title'])}</h3>
          {en_html(a)}
          <p class="cat-summary">{esc(a.get('summary', ''))}</p>
          <div class="cat-foot">
            <span class="cat-stats">{stats_line(a)}</span>
            <span class="cat-stats">进入长读 →</span>
          </div>
        </div>
      </a>''')
            grid_html = '<div class="cat-grid">\n      %s\n    </div>' % '\n      '.join(cards)

    # filters only when there is something to filter
    filters_html = ''
    if n > 1:
        tag_count = {}
        for a in articles:
            for t in a.get('tags', []):
                tag_count[t] = tag_count.get(t, 0) + 1
        tags = sorted(tag_count.items(), key=lambda kv: (-kv[1], kv[0]))
        chips = ['<button class="tag-btn on" type="button" data-tag="">全部 %d</button>' % n]
        chips += ['<button class="tag-btn" type="button" data-tag="%s">%s</button>' % (esc_attr(t), esc(t)) for t, _ in tags]
        filters_html = f'''<div class="filter-row" id="filterRow">
      <div class="tag-filters">{''.join(chips)}</div>
      <label class="search-box">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>
        <input id="searchInput" type="search" placeholder="搜索标题、作者、标签…" aria-label="搜索文章">
      </label>
    </div>'''

    about_items = [
        ('01', '收录标准', '只收值得反复回看的长文与长帖：有完整论证、有第一手图表、过半年再看仍有信息量。快讯、情绪贴、标题党不进目录。'),
        ('02', '整理方式', '正文按原帖段落完整还原，图表下载到本地，避免外链失效；再补上目录锚点、编者速览、深色模式与手机阅读——单篇也是一个小型杂志专题。'),
        ('03', '署名与边界', '每篇保留原文链接、作者与译者，全文仅作学习交流、非商业用途；原作者或译者要求下架时，删掉对应的数据文件即可。'),
    ]
    about_html = '\n'.join(
        f'<div class="about-item"><span class="no">{no}</span><h3>{t}</h3><p>{esc(d)}</p></div>' for no, t, d in about_items)

    title_tag = '%s · %s' % (site['name'], site.get('tagline', '收录 X 上值得精读的长文'))
    html_doc = f'''<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title_tag)}</title>
<meta name="description" content="{esc_attr(site.get('desc', ''))}">
<meta name="theme-color" content="#f2e9d8">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc_attr(site['name'])} · {esc_attr(site.get('tagline', ''))}">
<meta property="og:description" content="{esc_attr(site.get('desc', ''))}">
<meta property="og:image" content="{esc_attr(articles[0].get('cover', '') if articles else '')}">
<link rel="icon" href="{FAVICON}">
<script>document.documentElement.classList.add('js');</script>
<link rel="stylesheet" href="assets/site.css">
</head>
<body class="page-home">

{topbar(site, './', with_toc=False)}

<main id="top">
  <section class="home-hero">
    <div class="home-curves" aria-hidden="true">
      <svg viewBox="0 0 700 440" fill="none" stroke="var(--accent)" stroke-width="1.1" preserveAspectRatio="xMaxYMax slice">{''.join('<path d="M -20 %d C 260 %d, 430 %d, 520 %d S 640 %d, 700 %d" />' % (420 - i * 38, 420 - i * 38, 408 - i * 34, 372 - i * 30, 250 - i * 24, 40 - i * 26) for i in range(7))}</svg>
    </div>
    <div class="wrap home-wrap">
      <p class="eyebrow">Curated Longreads From X</p>
      <h1>X 上值得精读的<span class="hl">长文</span><span class="h1-en">Longreads from X, kept readable.</span></h1>
      <p class="home-lead">{esc(site.get('desc', ''))}</p>
      <ul class="home-meta">
        <li><b>{n:02d}</b> 篇已收录</li>
        <li><b>{total_sections}</b> 节正文</li>
        <li><b>{total_figs}</b> 张图表</li>
        <li><b>{fmt_num(total_chars)}</b> 字</li>
      </ul>
    </div>
  </section>

  <section class="catalog wrap" id="catalog">
    <div class="cat-head">
      <div>
        <p class="eyebrow">Catalog · 收录目录</p>
        <h2>全部长读</h2>
      </div>
      <p class="cat-count">共 {n} 篇 · 最新收录在前</p>
    </div>
    {filters_html}
    <div id="catalogList">
    {feature_html}
    {grid_html}
    </div>
    <div class="empty-state" id="emptyState">没有匹配的长读，换个关键词或标签试试。</div>
  </section>

  <section class="about wrap">
    <p class="eyebrow">About · 关于本页</p>
    <div class="about-grid">
      {about_html}
    </div>
  </section>
</main>

{footer(site, articles, './')}

{to_top()}

<script src="assets/site.js" defer></script>
</body>
</html>
'''
    open(os.path.join(BASE, 'index.html'), 'w', encoding='utf-8').write(html_doc)

# ---------------------------------------------------------------- sitemap + readme
SITE_BASE = 'https://yun-ai-base.github.io/x-longreads/'

def write_sitemap(articles):
    urls = ['  <url><loc>%s</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>' % SITE_BASE]
    for a in articles:
        urls.append('  <url><loc>%sarticles/%s/</loc><lastmod>%s</lastmod><priority>0.8</priority></url>' % (
            SITE_BASE, a['slug'], a.get('collected') or a.get('source', {}).get('date') or date.today().isoformat()))
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join(urls)
    open(os.path.join(BASE, 'sitemap.xml'), 'w', encoding='utf-8').write(xml)

def write_readme(site, articles, metrics):
    rows = []
    for a in articles:
        m = metrics[a['slug']]
        by = (a.get('author') or {}).get('name', '')
        tr = (a.get('translator') or {}).get('name', '')
        who = by + (' · ' + tr if tr else '')
        seg = []
        if m['sections']:
            seg.append('%d 节' % m['sections'])
        if m['figures']:
            seg.append('%d 图' % m['figures'])
        seg.append('%s 字' % fmt_num(m['chars']))
        rows.append('- [%s](articles/%s/) — %s · %s' % (a['title'], a['slug'], who, ' / '.join(seg)))
    rows = '\n'.join(rows)
    readme = f'''# {site['name']} · {site.get('name_en', '')}

> {site.get('tagline', '')}

{site.get('desc', '')}

**在线访问：** {SITE_BASE}

## 收录目录

{rows}

## 目录结构

```
index.html                      收录目录首页（由生成器输出）
articles/<slug>/index.html      每篇文章的长读页（由生成器输出）
assets/site.css                 全站样式（暖纸 / 朱红 / 深浅主题）
assets/site.js                  全站脚本（主题、进度、目录高亮、灯箱、首页筛选）
assets/img/                     文章图表与封面（本地化，避免外链失效）
content/site.json               站点信息
content/articles/<slug>.json    每篇文章数据（元信息 + 正文 blocks + 图片 + 速览）
build_site.py                   生成器
```

## 新增一篇收录

1. 在 `content/articles/` 新建 `<slug>.json`，字段可参照 `content/articles/2026-x-best-reads.json`（`title / title_en / author / translator / source / tags / summary / cover / hero_stats / brief / source_rows / intro / sections / signature`）——`title_en`、`translator`、`sections`、`signature` 可为空。
2. 图片放到 `assets/img/`，正文图片 block 写 `{{"type": "img", "mediaId": "...", "caption": "..."}}`，生成器会引用 `assets/img/<mediaId>.jpg`。
3. 在仓库根目录执行：

```bash
python build_site.py
```

生成器会重建 `index.html`、全部 `articles/<slug>/index.html` 与 `sitemap.xml`。首页按原文日期倒序排列，最新一篇作为头条卡片，其后的进入两列卡片，并提供标签筛选与关键词搜索。

## 版权说明

- 原文版权归原作者所有，中文翻译版权归译者所有。
- 每篇文章在 `source_rows` 与页脚保留原文链接、作者、译者与「仅供学习交流」声明。
- 如需下架某篇，删除 `content/articles/<slug>.json`、对应 `articles/<slug>/` 与图片后重新生成并提交即可。
'''
    open(os.path.join(BASE, 'README.md'), 'w', encoding='utf-8').write(readme)

# ---------------------------------------------------------------- main
def main():
    site = load_site()
    articles = load_articles()
    metrics = {}
    for a in articles:
        metrics[a['slug']] = render_article(site, a, articles)
    render_home(site, articles, metrics)
    write_sitemap(articles)
    write_readme(site, articles, metrics)
    print('site.json:', site['name'], '| articles:', len(articles))
    for a in articles:
        m = metrics[a['slug']]
        print('  article %-14s sections=%d figures=%d chars=%d -> articles/%s/index.html' % (
            a['slug'], m['sections'], m['figures'], m['chars'], a['slug']))
    print('  home -> index.html | sitemap.xml | README.md')

if __name__ == '__main__':
    main()
