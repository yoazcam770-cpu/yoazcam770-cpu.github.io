# בונה את דף המאמרים (articles.html) ודף לכל מאמר (article-*.html) מתוך src/articles.txt,
# ומוסיף את הלשונית "מאמרים" לתפריט ולכותרת התחתונה בכל דפי האתר.
# משתמש בדף ask.html הבנוי כתבנית (תפריט, כותרת תחתונה וחלונות), ומחליף רק את התוכן.
# הרצה: python make_articles.py
import os, re, json, html, math, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_URL = 'https://yoazcampbell.com/'
e = html.escape

DOC_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7M9 16h7"/></svg>')


def rd(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def wr(p, s):
    open(os.path.join(ROOT, p), 'w', encoding='utf-8', newline='\n').write(s)


# ---------- קריאת המאמרים ----------
def load():
    arts = []
    for chunk in re.split(r'^=== ', rd('src/articles.txt'), flags=re.M)[1:]:
        head, _, body = chunk.partition('\n')
        slug, title, desc, excerpt = [x.strip() for x in head.split('|')]
        arts.append(dict(slug=slug, file=f'article-{slug}.html', title=title, desc=desc, excerpt=excerpt, src=body.strip()))
    return arts


def inline(t):
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', t)


def to_html(src):
    out = []
    for block in re.split(r'\n\s*\n', src):
        lines = [l.rstrip() for l in block.strip().split('\n') if l.strip()]
        if not lines:
            continue
        if lines[0] == '***':
            out.append('<hr>')
        elif lines[0].startswith('## '):
            out.append(f'<h2>{inline(lines[0][3:])}</h2>')
        elif lines[0].startswith('> '):
            out.append('<blockquote>' + ''.join(f'<p>{inline(l[2:])}</p>' for l in lines) + '</blockquote>')
        elif lines[0].startswith('- '):
            out.append('<ul>' + ''.join(f'<li>{inline(l[2:])}</li>' for l in lines) + '</ul>')
        else:
            out.append(f'<p>{inline(" ".join(lines))}</p>')
    return '\n          '.join(out)


def minutes(src):
    return max(2, math.ceil(len(re.findall(r'\S+', src)) / 170))


# ---------- סימון טקסטים לאזור הניהול (כמו ב-build.py) ----------
LEAF = re.compile(r'<(h1|h2|h3|p|li|b|span|summary|small|blockquote)((?:\s+(?!data-edit)[\w:-]+(?:="[^"]*")?)*)\s*>([^<>]{2,})</\1>')


def tag_leaves(body, key):
    n = [0]

    def rep(m):
        tag, attrs, text = m.groups()
        if 'acard__' in attrs or 'kicker' in attrs or text.strip() in ('←', '?'):
            return m.group(0)
        n[0] += 1
        label = re.sub(r'\s+', ' ', html.unescape(text.strip()))[:40]
        typ = ' data-type="long"' if len(text) > 70 else ''
        return f'<{tag}{attrs} data-edit="{key}.t{n[0]}" data-label="{e(label)}"{typ}>{text}</{tag}>'
    return LEAF.sub(rep, body)


# ---------- תפריט: הוספת "מאמרים" בכל הדפים ----------
def add_nav(page):
    if 'href="articles.html"' in page:
        return page
    page = re.sub(r'(\n(\s*)<a href="ask.html"[^>]*>שאל את יועז</a>\n\s*</nav>)',
                  lambda m: f'\n{m.group(2)}<a href="articles.html">מאמרים</a>{m.group(1)}', page, count=1)
    page = re.sub(r'(\n(\s*)<a href="ask.html"[^>]*><svg)',
                  lambda m: f'\n{m.group(2)}<a href="articles.html">{DOC_ICON}מאמרים</a>{m.group(1)}', page, count=1)
    page = page.replace('<li><a href="gift.html">המדריך החינמי</a></li>',
                        '<li><a href="gift.html">המדריך החינמי</a></li>\n          <li><a href="articles.html">מאמרים</a></li>', 1)
    return page


def shell(tpl, key, fname, title, desc, ogimg, main, ld):
    p = re.sub(r'(<title data-edit=")seo\.ask\.title(" [^>]*>)[^<]*', lambda m: f'{m.group(1)}seo.{key}.title{m.group(2)}{e(title)}', tpl)
    p = re.sub(r'(<meta name="description" data-edit-meta=")seo\.ask\.description("[^>]*content=")[^"]*', lambda m: f'{m.group(1)}seo.{key}.description{m.group(2)}{e(desc)}', p)
    p = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(title), p)
    p = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(desc), p)
    p = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m.group(1) + 'assets/' + ogimg, p)
    if key != 'articles':
        p = p.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">')
    p = p.replace(SITE_URL + 'ask.html', SITE_URL + fname)
    p = p.replace('<body data-page="ask">', f'<body data-page="{key}">')
    p = p.replace(' aria-current="page"', '')
    p = p.replace('<a href="articles.html">', '<a href="articles.html" aria-current="page">')
    p = p.replace('</head>', f'  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n</head>', 1)
    a, b = p.index('<main id="main">') + len('<main id="main">'), p.index('</main>')
    return p[:a] + '\n' + main + '\n  ' + p[b:]


def card(a, i=None):
    num = f'<span class="acard__n">{i:02d}</span>' if i else ''
    return f'''<a class="acard rv" href="{a["file"]}">
            {num}<h3 class="acard__title">{a["title"]}</h3>
            <p class="acard__text">{a["excerpt"]}</p>
            <span class="acard__meta"><span class="acard__time">{a["min"]} דקות קריאה</span><span class="acard__go">לקריאה ←</span></span>
          </a>'''


GIFT_CTA = '''    <section class="sec sec--paper sec--tight" data-section="המדריך החינמי">
      <div class="wrap split">
        <div class="rv">
          <span class="kicker">רוצה עוד?</span>
          <h2 class="t t--md">המאמרים הבאים <em>ישר למייל</em></h2>
          <p class="p lead">המאמרים כאן נשלחו קודם במייל. משאירים פרטים, מקבלים את המדריך החינמי "5 הטעויות שגורמות להסתבך בקריאת התורה", ומעכשיו גם כל מאמר חדש.</p>
        </div>
        <div class="rv" style="display:flex;gap:14px;flex-wrap:wrap">
          <a class="btn btn--lg" href="gift.html">למדריך החינמי</a>
          <a class="btn btn--line btn--lg" href="ask.html">שאל את יועז</a>
        </div>
      </div>
    </section>'''


def index_main(arts):
    cards = '\n          '.join(card(a) for a in arts)
    return f'''
    <section class="hero hero--page" data-section="פתיחה">
      <img class="hero__bg" src="assets/parchment.jpg" data-edit-img="articles.hero_bg" data-label="תמונת רקע בפתיחה" alt="" width="1600" height="900" fetchpriority="high">
      <div class="wrap hero__in">
        <div class="rv" style="max-width:760px">
          <span class="hero__crumb">בטעם המקרא · מאמרים</span>
          <h1>מאמרים על <em>קריאת התורה</em></h1>
          <p class="hero__p">תובנות, טיפים וכלים מעשיים לקריאה בתורה: איך מכינים קריאה בלי לשנן בלי סוף, אילו טעויות הכי חשוב להכיר, ואיך עומדים מול ספר התורה בביטחון.</p>
        </div>
      </div>
    </section>

    <section class="sec" data-section="המאמרים">
      <div class="wrap">
        <div class="acards">
          {cards}
        </div>
      </div>
    </section>

{GIFT_CTA}
'''


def article_main(a, arts):
    i = arts.index(a)
    others = [arts[(i + k) % len(arts)] for k in (1, 2, 3)]
    more = '\n          '.join(card(o) for o in others)
    return f'''
    <section class="hero hero--page hero--article" data-section="פתיחה">
      <img class="hero__bg" src="assets/parchment.jpg" alt="" width="1600" height="900" fetchpriority="high">
      <div class="wrap hero__in">
        <div class="rv" style="max-width:820px">
          <a class="hero__crumb hero__crumb--link" href="articles.html">→ כל המאמרים</a>
          <h1>{a["title"]}</h1>
          <p class="art-meta">יועז קמפבל · {a["min"]} דקות קריאה</p>
        </div>
      </div>
    </section>

    <section class="sec sec--tight" data-section="המאמר">
      <div class="wrap wrap--narrow">
        <article class="prose">
          {a["html"]}
        </article>

        <aside class="author rv">
          <img class="author__img" src="assets/yoaz-synagogue.jpg" alt="יועז קמפבל" width="160" height="160" loading="lazy">
          <div>
            <p class="author__name">יועז קמפבל</p>
            <p class="author__bio">קורא בתורה כבר יותר מ־15 שנה, ומלמד קריאה בתורה יותר מ־10 שנים. מתוך העבודה עם עשרות תלמידים נולדה שיטת קמפבל.</p>
            <div class="author__acts">
              <a class="btn btn--sm" href="gift.html">למדריך החינמי</a>
              <a class="btn btn--line btn--sm" href="method.html">על הקורס המלא</a>
            </div>
          </div>
        </aside>
      </div>
    </section>

    <section class="sec sec--paper sec--tight" data-section="עוד מאמרים">
      <div class="wrap">
        <h2 class="t t--md" style="margin-bottom:28px">עוד <em>מאמרים</em></h2>
        <div class="acards acards--3">
          {more}
        </div>
        <p style="margin-top:28px"><a class="link-arrow" href="articles.html">לכל המאמרים ←</a></p>
      </div>
    </section>
'''


def main():
    arts = load()
    for a in arts:
        a['html'] = to_html(a['src'])
        a['min'] = minutes(a['src'])

    # תפריט בכל הדפים הקיימים
    pages = [f for f in os.listdir(ROOT) if f.endswith('.html') and not f.startswith('article')]
    for f in pages:
        s = rd(f)
        if '<nav class="tabs"' in s:
            wr(f, add_nav(s))
    tpl = rd('ask.html')
    assert 'href="articles.html"' in tpl

    author = {"@type": "Person", "name": "יועז קמפבל", "url": SITE_URL}
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "מאמרים על קריאת התורה", "url": SITE_URL + 'articles.html',
          "hasPart": [{"@type": "Article", "headline": a['title'], "url": SITE_URL + a['file']} for a in arts]}
    body = tag_leaves(index_main(arts), 'articles')
    wr('articles.html', shell(tpl, 'articles', 'articles.html', 'מאמרים על קריאת התורה – טיפים וכלים מעשיים | בטעם המקרא',
                              'מאמרים של יועז קמפבל על קריאת התורה: איך מכינים קריאה בלי לשנן בלי סוף, טעויות שמשנות משמעות, טעמים, ניקוד וביטחון מול ספר התורה.',
                              'parchment.jpg', body, ld))
    print('נבנה: articles.html')
    for a in arts:
        key = a['file'][:-5]
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": a['title'], "description": a['desc'],
              "author": author, "publisher": {"@type": "Organization", "name": "בטעם המקרא"},
              "inLanguage": "he", "url": SITE_URL + a['file'], "image": SITE_URL + 'assets/parchment.jpg'}
        body = tag_leaves(article_main(a, arts), key)
        wr(a['file'], shell(tpl, key, a['file'], f'{a["title"]} | בטעם המקרא', a['desc'], 'parchment.jpg', body, ld))
        print('נבנה:', a['file'])

    # שלושת המאמרים האחרונים בדף הבית (מתחלף בכל הרצה)
    cards = '\n          '.join(card(a) for a in arts[:3])
    block = f'''<!-- מאמרים אחרונים -->
    <section class="sec" id="latest-articles" data-section="מאמרים אחרונים">
      <div class="wrap">
        <div class="head head--c rv">
          <span class="kicker">מאמרים</span>
          <h2 class="t">טיפים ותובנות <em>לקריאה בתורה</em></h2>
        </div>
        <div class="acards acards--3">
          {cards}
        </div>
        <p class="rv" style="margin-top:32px;text-align:center"><a class="btn btn--line" href="articles.html"><span>לכל המאמרים</span></a></p>
      </div>
    </section>
    <!-- /מאמרים אחרונים -->'''
    home = rd('index.html')
    if '<!-- מאמרים אחרונים -->' in home:
        home = re.sub(r'<!-- מאמרים אחרונים -->.*?<!-- /מאמרים אחרונים -->', lambda m: block, home, flags=re.S)
    else:
        home = home.replace('\n  </main>', '\n    ' + block + '\n\n  </main>', 1)
    wr('index.html', home)
    print('עודכן: index.html')

    # מפת האתר
    sm = rd('sitemap.xml')
    sm = re.sub(r'  <url><loc>[^<]*article[^<]*</loc>.*?</url>\n', '', sm)
    today = datetime.date.today().isoformat()
    add = ''.join(f'  <url><loc>{SITE_URL}{f}</loc><lastmod>{today}</lastmod></url>\n'
                  for f in ['articles.html'] + [a['file'] for a in arts])
    wr('sitemap.xml', sm.replace('</urlset>', add + '</urlset>'))
    print('עודכן: sitemap.xml')


if __name__ == '__main__':
    main()
