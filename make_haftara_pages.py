# יוצר דפי נחיתה לכל נוסח הפטרה (src/pages) ובונה רק אותם + haftara.html, בלי לגעת בשאר הדפים.
import sys, os, re, json, importlib.util
from urllib.parse import quote

ROOT = sys.argv[1]
spec = importlib.util.spec_from_file_location('sitebuild', os.path.join(ROOT, 'build.py'))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

WA_NUM = B.WA_NUM
NUS = [
    # key, שם, מספר תבניות, משפט על הנוסח, תמונה
    ('chabad', 'חב"ד', 43, 'הכל בנוסח ובהגייה המקובלים בקהילות חב"ד, בהגייה אשכנזית (לשון הקודש).', 'parchment.jpg'),
    ('ashkenaz', 'אשכנזי', 43, 'הכל בנוסח המקובל בקהילות אשכנז.', 'bimah.jpg'),
    ('maroko', 'מרוקאי', 45, 'הכל בנוסח המקובל בקהילות מרוקו.', 'torah-scroll.jpg'),
    ('yerushalmi', 'ירושלמי', 42, 'הכל בנוסח הירושלמי.', 'synagogue.jpg'),
]


def wa(msg):
    return f'https://wa.me/{WA_NUM}?text=' + quote(msg)


def page(key, name, n, about, img):
    others = ''.join(
        f'\n          <a class="btn btn--line" href="haftara-{k}.html">הפטרה בנוסח {nm}</a>' for k, nm, *_ in NUS if k != key)
    title = f'קורס קריאת ההפטרה בנוסח {name} | בטעם המקרא'
    desc = f'קורס קצר וממוקד לקריאת ההפטרה בנוסח {name}: מבוא וטעמי ההפטרה, {n} תבניות מוקלטות לשינון וקריאה משותפת של הפטרת פנחס.'
    meta = json.dumps({"title": title, "desc": desc, "ogimg": "parchment.jpg", "tab": "haftara"}, ensure_ascii=False)
    notify = wa(f'שלום יועז, אשמח לעדכון כשקורס ההפטרה בנוסח {name} נפתח')
    return f'''<!--{meta}-->

    <section class="hero hero--split" data-section="פתיחה">
      <img class="hero__bg" src="assets/{img}" alt="" width="1600" height="900" fetchpriority="high" style="object-position:70% 50%">
      <div class="wrap hero__in">
        <div class="rv">
          <span class="hero__crumb">שיטת קמפבל · קורס הפטרה · נוסח {name}</span>
          <h1>קריאת ההפטרה <em>בנוסח {name}</em></h1>
          <p class="hero__sub">ללמוד את טעמי ההפטרה בנוסח {name}, לשנן עם {n} תבניות מוקלטות ולקרוא יחד את הפטרת פנחס.</p>
          <p class="hero__p">בהפטרה הניקוד והטעמים כבר כתובים מולך, אבל המנגינה שונה מטעמי התורה. הקורס מלמד אותך את המנגינה של טעמי ההפטרה ואיך להתכונן לקריאה בצורה מסודרת. {about}</p>
          <div class="hero__acts">
            <a class="btn btn--lg" href="#join"><span>אני רוצה להצטרף לקורס</span></a>
            <a class="link-arrow link-arrow--light" href="#learn">מה לומדים? ↓</a>
          </div>
          <ul class="hero__ticks">
            <li>נוסח {name}</li>
            <li>{n} תבניות מוקלטות</li>
            <li>גישה למשך שנה</li>
          </ul>
        </div>

        <div class="price rv" id="join">
          <span class="price__tag">מחיר השקה</span>
          <p class="price__name">קורס קריאת ההפטרה בנוסח {name}</p>
          <p class="price__num">67<small>ש"ח</small></p>
          <p class="price__once">תשלום חד פעמי</p>
          <ul class="price__incl">
            <li>מבוא וטעמי ההפטרה בנוסח {name}</li>
            <li>{n} תבניות מוקלטות לשינון</li>
            <li>קריאה משותפת של הפטרת פנחס</li>
            <li>גישה למשך שנה</li>
          </ul>
          <div class="rm-slot" data-pay-form data-nusach="{name}">
            <!-- טופס רב מסר: הרשמה לקורס ההפטרה. הקונה בוחר נוסח, משלם, ונכנס לרשימת הרוכשים של הנוסח -->
            <script type="text/javascript" src="//form2.ravpage.co.il/c8da7c05a57197fcdedc7f2bfc0efc366AE70B96" charset="UTF-8"></script>
          </div>
          <p class="price__secure">{{{{ic:lock}}}}<span>התשלום מתבצע בדף תשלום מאובטח. הרכישה כפופה ל<a href="#" data-modal="terms">תקנון</a>.</span></p>
        </div>
      </div>
    </section>

    <section class="sec" id="learn" data-section="מה לומדים">
      <div class="wrap">
        <div class="head head--c rv">
          <span class="kicker">תוכן הקורס</span>
          <h2 class="t">מה לומדים <em>בקורס?</em></h2>
          <p class="lead">שלושה שיעורים קצרים, לפי הסדר.</p>
        </div>
        <ol class="steps steps--light" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">
          <li class="step rv"><span class="step__n">01</span><h3>מבוא וטעמי ההפטרה</h3><p>שיעור וידאו: איך מתכוננים לקריאת ההפטרה, והסימנים, השמות והמנגינה של טעמי ההפטרה בנוסח {name}.</p></li>
          <li class="step rv"><span class="step__n">02</span><h3>תבניות מוקלטות</h3><p>{n} תבניות טעמים, כל אחת בהקלטה קצרה וברורה. שומעים, חוזרים בקול, ומסמנים מה כבר יושב טוב בראש.</p></li>
          <li class="step rv"><span class="step__n">03</span><h3>קריאת הפטרת פנחס</h3><p>שיעור וידאו: קוראים יחד את הפטרת פנחס, פסוק אחרי פסוק, עם כל סוגי הטעמים.</p></li>
        </ol>
      </div>
    </section>

    <section class="sec sec--photo" data-section="הקלטות">
      <img class="sec__bg" src="assets/torah-scroll.jpg" alt="" loading="lazy" width="1200" height="1600" style="object-position:center 40%">
      <div class="wrap split">
        <div class="rv">
          <span class="kicker kicker--light">לתרגל מתי שנוח</span>
          <h2 class="t t--md">{n} תבניות <em>לחזרה ולשינון</em></h2>
          <p class="lead">לוחצים על תבנית, מקשיבים וחוזרים כמה שרוצים, מתי שנוח לך. ככה המנגינה נכנסת לאוזן לפני שפותחים את ההפטרה.</p>
        </div>
        <div class="rv">
          <span class="kicker kicker--light">לפני שעולים לקרוא</span>
          <p class="lead" style="margin-top:0">גם אחרי הקורס חשוב לעבור על ההפטרה ולהכין אותה לפני הקריאה. הקורס מלמד אותך איך לעשות את זה נכון.</p>
          <ul class="checks checks--light" style="color:rgba(250,246,238,.9)">
            <li>טעמי ההפטרה בנוסח {name}</li>
            <li>הבחנה בין טעמי ההפטרה לטעמי התורה</li>
            <li>הכנה מסודרת לקריאה</li>
          </ul>
        </div>
      </div>
    </section>

    <section class="sec cta-band" data-section="סיום">
      <div class="wrap wrap--narrow rv">
        <div class="ornament" aria-hidden="true"><i></i></div>
        <h2>רוצה לקרוא הפטרה <em>בנוסח {name}?</em></h2>
        <p class="lead">יש שאלה? אפשר לפנות ליועז בוואטסאפ או במייל.</p>
        <div class="center-acts">
          <a class="btn btn--lg" href="#join"><span>אני רוצה להצטרף לקורס</span></a>
          <a class="btn btn--line btn--lg" href="{{{{wa}}}}" target="_blank" rel="noopener"><span>שאלה בוואטסאפ</span></a>
        </div>
        <p class="lead" style="margin-top:28px">נוסח אחר?</p>
        <div class="center-acts">{others}
        </div>
      </div>
    </section>
'''


PICKER = '''
    <section class="sec sec--paper" id="nusach" data-section="בחירת נוסח">
      <div class="wrap">
        <div class="head head--c rv">
          <span class="kicker">קורס לכל נוסח</span>
          <h2 class="t">באיזה נוסח <em>אתה קורא?</em></h2>
          <p class="lead" data-edit="haftara.n1" data-label="כל נוסח מקבל קורס משלו">כל נוסח מקבל קורס משלו, עם המנגינה והתבניות של הנוסח שלך.</p>
        </div>
        <div class="course-cards course-cards--4">'''
for k, nm, n, about, img in NUS:
    PICKER += f'''
          <a class="ccard rv" href="haftara-{k}.html">
            <span class="ccard__img"><img src="assets/{img}" alt="" loading="lazy" width="1600" height="900"><span class="ccard__label" data-edit="haftara.n_{k}_tag" data-label="תגית {nm}">פתוח להרשמה</span></span>
            <span class="ccard__body">
              <h3 data-edit="haftara.n_{k}_h" data-label="כותרת {nm}">הפטרה בנוסח {nm}</h3>
              <p data-edit="haftara.n_{k}_p" data-label="תיאור {nm}">מבוא וטעמי ההפטרה, {n} תבניות מוקלטות וקריאה משותפת של הפטרת פנחס.</p>
              <span class="ccard__meta"><span class="ccard__go">לפרטים ←</span></span>
            </span>
          </a>'''
PICKER += '''
        </div>
        <p class="lead rv" style="text-align:center;margin-top:24px">נוסח ירושלמי? הקורס בהכנה. <a href="{{wa}}" target="_blank" rel="noopener">כתבו ליועז</a> ונעדכן אותך.</p>
      </div>
    </section>
'''

pages_dir = os.path.join(ROOT, 'src', 'pages')
for k, nm, n, about, img in NUS:
    open(os.path.join(pages_dir, f'haftara-{k}.html'), 'w', encoding='utf-8', newline='\n').write(page(k, nm, n, about, img))

# בורר נוסח בדף ההפטרה הראשי: הוסר לבקשת יועז (2026-11-30). הנוסח נבחר רק בטופס ההרשמה.
hp = os.path.join(pages_dir, 'haftara.html')
src = open(hp, encoding='utf-8').read()
if False and 'id="nusach"' not in src:
    src = src.replace('    <section class="sec" id="learn"', PICKER.lstrip('\n') + '\n    <section class="sec" id="learn"', 1)
    assert 'id="nusach"' in src
    open(hp, 'w', encoding='utf-8', newline='\n').write(src)

# בנייה של הדפים האלה בלבד, בדיוק כמו build.py
ONLY = {'haftara.html'} | {f'haftara-{k}.html' for k, *_ in NUS}
layout = open(os.path.join(ROOT, 'src', 'layout.html'), encoding='utf-8').read()
e = B.e
for fn in sorted(ONLY):
    raw = open(os.path.join(pages_dir, fn), encoding='utf-8').read()
    m = re.match(r'\s*<!--(\{.*?\})-->', raw, re.S)
    meta = json.loads(m.group(1))
    body = raw[m.end():]
    key = fn[:-5]
    body = B.tag_leaves(body, key)
    tabs = '\n'.join(f'        <a href="{f}"{" aria-current=\"page\"" if meta["tab"] == kk else ""}{" class=\"tabs__gift\"" if kk == "gift" else ""}>{nn}</a>' for kk, f, nn, _ in B.TABS)
    drawer = '\n'.join(f'        <a href="{f}"{" aria-current=\"page\"" if meta["tab"] == kk else ""}>{B.IC[i]}{nn}</a>' for kk, f, nn, i in B.TABS)
    head = B.jsonld(meta)
    url = B.SITE_URL + fn
    head += f'\n  <link rel="canonical" href="{url}">\n  <meta property="og:url" content="{url}">'
    out = (layout.replace('{{body}}', body).replace('{{tabs}}', tabs).replace('{{drawer}}', drawer)
           .replace('{{title}}', e(meta['title'])).replace('{{desc}}', e(meta['desc']))
           .replace('{{ogimg}}', meta.get('ogimg', 'synagogue.jpg')).replace('{{key}}', key).replace('{{head}}', head))
    out = out.replace('{{wa_usb}}', B.WA_USB).replace('{{mail_usb}}', B.MAIL_USB).replace('{{wa}}', B.WA.replace('&', '&amp;'))
    left = re.findall(r'\{\{[^}]+\}\}', out)
    assert not left, (fn, left)
    open(os.path.join(ROOT, fn), 'w', encoding='utf-8', newline='\n').write(out)
    print('built', fn)

# מפת אתר
sm = os.path.join(ROOT, 'sitemap.xml')
s = open(sm, encoding='utf-8').read()
for k, *_ in NUS:
    loc = f'{B.SITE_URL}haftara-{k}.html'
    if loc not in s:
        s = s.replace('</urlset>', f'  <url><loc>{loc}</loc><lastmod>2026-11-29</lastmod></url>\n</urlset>')
open(sm, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
