"""Build the About the Catch static site: content/*.md -> site/ (plain HTML, ready for Cloudflare Pages).
Run: python3 build.py   (optionally SITE_URL=https://aboutthecatch.com NEWSLETTER_URL=... python3 build.py)"""
import html, math, os, re, shutil, datetime
from pathlib import Path
import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "site"
SITE_URL = os.environ.get("SITE_URL", "https://aboutthecatch.com").rstrip("/")
NEWSLETTER_URL = os.environ.get("NEWSLETTER_URL", "")  # form action of the newsletter service, once chosen
NAME, TAGLINE = "About the Catch", "ทุกเรื่องมีจุดที่ต้องดู"
PROMISE = "เราช่วยให้คุณแยกแยะได้มากขึ้น ก่อนเชื่อข้อมูลที่ได้รับมา"
TH_M = "ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.".split()

SECTIONS = {
    "data": dict(name="Read Between the Data", short="RBTD", path="data",
                 blurb="อ่านตัวเลขให้ถึงสิ่งที่ซ่อนอยู่ ข่าว งานวิจัย และ Data Science เล่าให้คนไม่มีพื้นฐานเข้าใจ พร้อมแหล่งอ้างอิงทุกชิ้น",
                 social=[("Facebook", "https://www.facebook.com/profile.php?id=61596638470276"),
                         ("Blockdit", "https://www.blockdit.com/pages/67226b45bdaf37cfe9273091"),
                         ("TikTok", "https://www.tiktok.com/@read.between.the2"),
                         ("YouTube", "https://www.youtube.com/channel/UC5ex-0KWudmqTUgrE3_HL8g"),
                         ("Instagram", "https://www.instagram.com/rbtd.239")]),
    "nvn": dict(name="วิบัติในใจฉัน", short="NVN", path="nvn",
                blurb="ตรรกะวิบัติไม่ใช่เรื่องของคน แต่เป็นเรื่องของกระบวนการคิด และหวังว่าอย่างน้อยเราจะรู้ทันความคิดของตัวเอง",
                social=[("Facebook", "https://www.facebook.com/profile.php?id=61578704638361"),
                        ("Blockdit", "https://www.blockdit.com/pages/60092d9d05d0eb0ceedf6889"),
                        ("TikTok", "https://www.tiktok.com/@nvn2.39"),
                        ("YouTube", "https://www.youtube.com/@ตรรกะวิบัติ"),
                        ("Instagram", "https://www.instagram.com/nvn2.39")]),
}
MEDIUM = "https://medium.com/@tec.239team"
AUTHOR_ML = ("สวัสดีครับ ผมเป็นนักศึกษาปริญญาโทสาขา Data Science ที่กำลังพาตัวเองทำความเข้าใจโลกของ Machine Learning และ AI ทีละขั้น "
             "ซีรีส์นี้คือสิ่งที่ผมเรียนในห้องและอ่านจากงานวิจัย แล้วย่อยใหม่ให้คนไม่มีพื้นฐานอ่านเข้าใจ "
             "ถ้าเจอจุดที่คลาดเคลื่อน หรืออยากให้อธิบายเรื่องไหน บอกกันได้เลยครับ เรามาเรียนไปด้วยกัน")
E = html.escape


def thdate(d):
    return f"{d.day} {TH_M[d.month - 1]} {d.year}"


def load(path):
    raw = path.read_text(encoding="utf-8")
    _, fm, body = raw.split("---", 2)
    meta = {}
    for line in fm.strip().splitlines():
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    meta["date"] = datetime.date.fromisoformat(meta["date"])
    meta["refs"] = [r.split("|", 1) for r in meta.get("refs", "").split(";;") if r.strip()]
    meta["md"] = body
    meta["mins"] = max(1, math.ceil(len(re.sub(r"<[^>]+>|[#*>\[\]()]", "", body)) / 900))
    return meta


def mdhtml(text):
    h = markdown.markdown(text, extensions=["extra", "sane_lists"])
    return re.sub(r"<h2>", "<h2 data-stop>", h)


LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="none" stroke="#2F5A47"/>'
        '<circle cx="16" cy="16" r="9" fill="#5FD3A6" opacity=".18"/><circle cx="16" cy="16" r="4.2" fill="#FFF4D6"/></svg>')


def page(rel, title, desc, body, current="", mind="", path=""):
    R = "../" * rel
    nav = [("", "หน้าแรก"), ("data/", "Data"), ("nvn/", "วิบัติในใจฉัน"), ("nvn/fallacies.html", "คลังวิบัติ"), ("about.html", "เกี่ยวกับเรา")]
    navh = "".join(f'<a href="{R}{h or "index.html"}{"index.html" if h.endswith("/") else ""}"{" aria-current=page" if current == h else ""}>{t}</a>' for h, t in nav)
    full_title = f"{title} · {NAME}" if title != NAME else f"{NAME} — {TAGLINE}"
    socials = lambda s: "".join(f'<li><a href="{u}" rel="noopener">{n}</a></li>' for n, u in SECTIONS[s]["social"])
    return f"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(full_title)}</title>
<meta name="claude:search" content="เว็บไซต์ About the Catch สื่อความรู้ภาษาไทยที่ช่วยคนแยกแยะข้อมูลก่อนเชื่อ มีสองส่วนคือ Read Between the Data และวิบัติในใจฉัน พื้นหลังเขียวเข้มกับจุดแสงที่วิ่งตามการเลื่อนหน้าจอและเชื่อมเนื้อหาเข้าด้วยกัน คล้ายบล็อกข่าวเชิงวิเคราะห์หรือเว็บ fact-check">
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE_URL}/{path}">
<meta property="og:title" content="{E(full_title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="{'article' if mind == 'rail' else 'website'}"><meta property="og:url" content="{SITE_URL}/{path}"><meta property="og:site_name" content="{NAME}">
<meta name="theme-color" content="#0B1B14">
<link rel="icon" href="{R}assets/favicon.svg" type="image/svg+xml">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{R}feed.xml">
<link rel="preload" href="{R}assets/fonts/ibm-plex-sans-thai-thai-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{R}assets/site.css">
</head>
<body{f' data-mind="{mind}"' if mind else ''}>
<a class="skip" href="#main">ข้ามไปเนื้อหา</a>
<div class="mind" aria-hidden="true"></div>
<header class="top"><div class="wrap"><a class="logo" href="{R}index.html">{LOGO}{NAME}</a><nav class="nav" aria-label="เมนูหลัก">{navh}</nav></div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<div class="cols">
<div><a class="logo" href="{R}index.html" style="color:inherit">{LOGO}{NAME}</a><p style="margin:10px 0 0">{TAGLINE}<br>{PROMISE}</p></div>
<div><h4>Read Between the Data</h4><ul>{socials("data")}</ul></div>
<div><h4>วิบัติในใจฉัน</h4><ul>{socials("nvn")}</ul></div>
<div><h4>เว็บนี้</h4><ul><li><a href="{R}about.html">เกี่ยวกับเราและวิธีการทำงาน</a></li><li><a href="{R}corrections.html">บันทึกการแก้ไข</a></li><li><a href="{R}privacy.html">นโยบายความเป็นส่วนตัว</a></li><li><a href="{MEDIUM}" rel="noopener">Medium (English)</a></li><li><a href="{R}feed.xml">RSS</a></li></ul></div>
</div>
<p class="fine">© {datetime.date.today().year} {NAME} · เนื้อหาทุกชิ้นมีแหล่งอ้างอิง ถ้าเจอจุดผิด <a href="{R}corrections.html">แจ้งเราได้</a></p>
</div></footer>
<script src="{R}assets/thought.js" defer></script>
</body>
</html>
"""


def card(a, R, show_sec=True):
    s = SECTIONS[a["section"]]
    tag = f'{s["name"]} · {a["ep"]}' if show_sec else a["ep"]
    return (f'<a class="card s-{a["section"]}" href="{R}{s["path"]}/{a["slug"]}.html"><span class="tag">{E(tag)}</span>'
            f'<h3>{E(a["title"])}</h3><p>{E(a["dek"])}</p><span class="meta"><time datetime="{a["date"]}">{thdate(a["date"])}</time> · อ่าน {a["mins"]} นาที</span></a>')


def newsletter(R):
    if NEWSLETTER_URL:
        form = (f'<form class="sub" action="{E(NEWSLETTER_URL)}" method="post" target="_blank">'
                '<label for="em">อีเมลของคุณ</label><div class="row"><input id="em" name="email" type="email" required autocomplete="email" placeholder="you@example.com">'
                f'<button class="btn" type="submit">สมัครรับ</button></div><p class="meta">ยกเลิกได้ทุกเมื่อ อ่าน<a href="{R}privacy.html">นโยบายความเป็นส่วนตัว</a></p></form>')
    else:
        form = ('<p class="meta" style="margin:0">ระบบสมัครรับอีเมลกำลังจะเปิดเร็ว ๆ นี้ ระหว่างนี้ติดตามเราได้ที่ '
                f'<a href="{SECTIONS["data"]["social"][0][1]}" rel="noopener">Facebook ของ RBTD</a> และ '
                f'<a href="{SECTIONS["nvn"]["social"][0][1]}" rel="noopener">Facebook ของวิบัติในใจฉัน</a></p>')
    return f'<section class="news" data-node><h2>จดหมายข่าว</h2><p>สรุปสั้น ๆ ว่าเรื่องไหนมีจุดที่ต้องดู ส่งตรงถึงอีเมล ไม่ต้องรออัลกอริทึม</p>{form}</section>'


FALLACIES = [
    dict(id="ad-hominem", th="โจมตีตัวคน", en="Ad Hominem", kind="ผิดทางจิตวิทยา / ไม่ตรงประเด็น",
         what="ปัดตกข้อเสนอด้วยการโจมตีตัวคนพูด แทนที่จะตอบสิ่งที่เขาพูด มี 3 หน้าตาที่เจอบ่อย คือ ด่าตรง ๆ ชี้ผลประโยชน์ และ \"แกก็เหมือนกัน\"",
         ex="\"เพิ่งเข้ามาสามเดือน จะมารู้อะไรเรื่องระบบของที่นี่\"", ask="ถ้าเปลี่ยนคนพูด คำตอบนี้ยังใช้ได้ไหม?", link="ep1-ad-hominem.html"),
    dict(id="hasty-generalization", th="เหมารวมจากตัวอย่างน้อยเกินไป", en="Hasty Generalization", kind="ผิดทางเนื้อหา (Material)",
         what="สรุปเรื่องใหญ่จากหลักฐานชิ้นเดียวหรือไม่กี่ชิ้น", ex="\"ให้นายบีชงอเมริกาโน่แก้วเดียว รสเปรี้ยวไป สรุปได้เลยว่าทำทุกเมนูห่วยหมด\"",
         ask="หลักฐานที่มีพอจะสรุปเรื่องขนาดนี้ไหม?", link="ep0-logic.html"),
    dict(id="affirming-the-consequent", th="ย้อนผลไปหาเหตุ", en="Affirming the Consequent", kind="ผิดทางแบบแผน (Formal)",
         what="รู้ว่า \"ถ้า A แล้ว B\" พอเห็น B ก็สรุปว่าต้องมี A ทั้งที่ B อาจเกิดจากเหตุอื่น", ex="\"คนเคยบริหารร้านกาแฟจะชงเก่ง นายเอกชงเก่ง ดังนั้นต้องเคยบริหารร้านกาแฟ\"",
         ask="ผลนี้เกิดจากเหตุอื่นได้ไหม?", link="ep0-logic.html"),
    dict(id="appeal-to-pity", th="อ้างความน่าสงสาร", en="Appeal to Pity", kind="ผิดทางจิตวิทยา (Psychological)",
         what="ใช้ความสงสารหรือความรู้สึกผิดบีบให้ตัดสินใจ แทนเหตุผลที่เกี่ยวกับเรื่องนั้นจริง ๆ", ex="\"ต้องรับนายซีนะ บ้านเขาจน แม่ป่วย ถ้าไม่รับคุณใจดำมาก\"",
         ask="ถ้าตัดเรื่องที่ทำให้สงสารออก ยังมีเหตุผลเหลืออยู่ไหม?", link="ep0-logic.html"),
    dict(id="fallacy-fallacy", th="เจอวิบัติแล้วสรุปว่าข้อสรุปผิด", en="Fallacy Fallacy", kind="กับดักของคนที่จับวิบัติเป็น",
         what="คิดว่าถ้าอีกฝ่ายใช้เหตุผลวิบัติ ข้อสรุปของเขาต้องผิดแน่ ๆ ความจริงคือแค่เหตุผลชุดนั้นยังรองรับข้อสรุปไม่ได้",
         ex="\"เขาใช้ ad hominem งั้นที่เขาพูดเรื่องระบบเอกสารก็ผิดหมด\"", ask="ข้อสรุปนี้มีเหตุผลอื่นที่ดีกว่ามารองรับได้ไหม?", link="ep1-ad-hominem.html"),
    dict(id="straw-man", th="เถียงกับหุ่นฟาง", en="Straw Man", kind="ผิดทางจิตวิทยา / ไม่ตรงประเด็น",
         what="บิด ย่อ หรือขยายคำพูดของอีกฝ่ายให้เป็นเวอร์ชันที่ล้มง่ายกว่า แล้วโจมตีเวอร์ชันนั้นเหมือนชนะข้อโต้แย้งตัวจริงแล้ว รวมถึงเลือกตีข้อที่อ่อนที่สุด (weak man) และสร้างคู่กรณีขึ้นมาเอง (hollow man)",
         ex="\"แม่ ลดน้ำตาลในกาแฟหน่อยไหม\" — \"จะให้แม่ห้ามกินของอร่อยไปทั้งชีวิตเลยใช่ไหม\"", ask="ถ้าเจ้าของคำพูดได้ยินประโยคสรุปนี้ เขาจะพยักหน้าไหม?", link="ep2-straw-man.html"),
]


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "src/fonts", OUT / "assets/fonts")
    shutil.copy(ROOT / "src/site.css", OUT / "assets/site.css")
    shutil.copy(ROOT / "src/thought.js", OUT / "assets/thought.js")
    if (ROOT / "content/img").exists():
        shutil.copytree(ROOT / "content/img", OUT / "img")  # article images: content/img/<section>/*.webp -> /img/...
    (OUT / "assets/favicon.svg").write_text(LOGO.replace('aria-hidden="true"', 'xmlns="http://www.w3.org/2000/svg"').replace("<svg ", '<svg style="background:#0B1B14" ', 1))

    arts = [load(p) for p in sorted((ROOT / "content").glob("*/*.md"))]
    arts.sort(key=lambda a: a["date"], reverse=True)
    urls = [""]

    def write(rel_path, text):
        f = OUT / rel_path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    # articles
    for a in arts:
        s = SECTIONS[a["section"]]
        refs = "".join(f'<li>{E(t.strip())}{f" <a href={chr(34)}{u.strip()}{chr(34)} rel=noopener>{E(u.strip())}</a>" if u.strip() else ""}</li>' for t, u in [(r + [""])[:2] for r in a["refs"]])
        author = f'<aside class="author">{LOGO}<p style="margin:0"><b>เกี่ยวกับผู้เขียน</b><br>{AUTHOR_ML}</p></aside>' if a.get("author") == "ml" else ""
        sibs = [x for x in arts if x["section"] == a["section"] and x is not a]
        body = f"""<article class="art s-{a['section']}">
<header><a class="tag" href="index.html">{E(s['name'])} · {a['ep']}</a><h1>{E(a['title'])}</h1><p class="dek">{E(a['dek'])}</p>
<p class="meta"><time datetime="{a['date']}">{thdate(a['date'])}</time> · อ่าน {a['mins']} นาที</p></header>
<div class="body">{mdhtml(a['md'])}</div>
{author}
<section class="refs"><h2>แหล่งอ้างอิง</h2><ol>{refs}</ol></section>
<p class="fix">เจอจุดที่ผิดหรือคลาดเคลื่อน? บอกเราได้ทางกล่องข้อความเพจ เราจะแก้และบันทึกไว้ใน<a href="../corrections.html">หน้าบันทึกการแก้ไข</a></p>
<div class="next"><a class="btn ghost" href="index.html">บทความทั้งหมดของ {E(s['short'])}</a>{''.join(f'<a class="btn ghost" href="{x["slug"]}.html">{E(x["ep"])}: {E(x["title"][:28])}{"…" if len(x["title"]) > 28 else ""}</a>' for x in sibs[:2])}</div>
</article>"""
        p = f"{s['path']}/{a['slug']}.html"
        write(p, page(1, a["title"], a["dek"], body, current=f"{s['path']}/", mind="rail", path=p))
        urls.append(p)

    # section indexes
    for key, s in SECTIONS.items():
        mine = [a for a in arts if a["section"] == key]
        extra = '<p style="margin-top:14px"><a href="fallacies.html">เปิดคลังวิบัติ →</a></p>' if key == "nvn" else ""
        body = f"""<div class="wrap s-{key}"><section class="intro" data-node><span class="tag">{E(s['short'])}</span><h1>{E(s['name'])}</h1><p>{E(s['blurb'])}</p>{extra}</section>
<section data-node><div class="sechead"><h2>บทความ</h2><span class="meta">{len(mine)} ชิ้น</span></div><div class="cards">{''.join(card(a, '../', False) for a in mine) or '<p class="empty">กำลังเตรียมบทความแรก</p>'}</div></section></div>"""
        write(f"{s['path']}/index.html", page(1, s["name"], s["blurb"], body, current=f"{s['path']}/", mind="zigzag", path=f"{s['path']}/"))
        urls.append(f"{s['path']}/")

    # fallacy library
    items = "".join(f"""<article class="fal" id="{f['id']}"><div class="falhead"><h2>{E(f['th'])}</h2><span class="en">{E(f['en'])}</span></div>
<p class="meta">{E(f['kind'])}</p><p>{E(f['what'])}</p><blockquote>{E(f['ex'])}</blockquote><p class="ask">จับได้ด้วยคำถาม: <b>{E(f['ask'])}</b></p><a href="{f['link']}">อ่านตอนที่อธิบายเรื่องนี้ →</a></article>""" for f in FALLACIES)
    body = f"""<div class="wrap s-nvn"><section class="intro" data-node><span class="tag">วิบัติในใจฉัน</span><h1>คลังวิบัติ</h1><p>รวมตรรกะวิบัติที่เราเล่าไปแล้ว แต่ละแบบมีตัวอย่างและคำถามเดียวที่ใช้จับได้ เราเพิ่มทุกครั้งที่มีตอนใหม่</p></section>
<section data-node><label class="search" for="q"><span>ค้นหาในคลัง</span><input id="q" type="search" placeholder="เช่น โจมตีตัวคน, ad hominem" autocomplete="off"></label>
<div class="fals">{items}</div><p id="none" class="empty" hidden>ยังไม่มีวิบัตินี้ในคลัง ลองคำอื่น หรือบอกเราว่าอยากให้เล่าเรื่องไหน</p>
<p class="meta" style="margin-top:22px">ตอนถัดไปที่จะเพิ่ม: Slippery Slope — "ถ้ายอมเรื่องนี้ เดี๋ยวก็พังทั้งหมด"</p></section></div>"""
    write("nvn/fallacies.html", page(1, "คลังวิบัติ", "รวมตรรกะวิบัติพร้อมตัวอย่างภาษาไทยและคำถามที่ใช้จับได้ จากเพจวิบัติในใจฉัน", body, current="nvn/fallacies.html", mind="zigzag", path="nvn/fallacies.html"))
    urls.append("nvn/fallacies.html")

    # home
    latest = "".join(card(a, "") for a in arts[:6])
    lenses = "".join(f'<a class="card lens s-{k}" href="{s["path"]}/index.html"><span class="tag">{E(s["short"])}</span><h3>{E(s["name"])}</h3><p>{E(s["blurb"])}</p><span class="go">เข้าไปอ่าน →</span></a>' for k, s in SECTIONS.items())
    body = f"""<div class="wrap">
<section class="hero" data-node>
<p class="kicker">จุดที่คุณมองเห็น อาจไม่ใช่จุดที่คุณมองหา</p>
<h1>{NAME}</h1>
<p class="tagline">{TAGLINE}</p>
<p class="lead">ข้อมูลในปัจจุบันที่เรามองเห็นผ่านตาทุกวัน มักมีบางจุดที่ถ้าเราไม่หยุดดู หรือตั้งคำถามกับมัน ก็จะหลงเชื่อตามไปง่าย ๆ และกระโจนลงไปในสนามอารมณ์ หวังว่าเนื้อหาทั้งหมดนี้จะช่วยให้ครั้งต่อไปที่คุณเห็นเรื่องราวอะไรสักอย่าง คุณจะหยุดคิด เข้าใจ และปล่อยผ่านไปได้</p>
<div class="ctas"><a class="btn" href="#latest">อ่านบทความล่าสุด</a><a class="btn ghost" href="about.html">เราทำงานยังไง</a></div>
<p class="hint" aria-hidden="true">เลื่อนลง แล้วดูความคิดค่อย ๆ สว่างขึ้น ↓</p>
</section>
<section data-node><div class="sechead"><h2>สองมุมสำหรับมองหาจุดที่ซ่อนอยู่</h2></div><div class="cards two">{lenses}</div></section>
<section id="latest" data-node><div class="sechead"><h2>ล่าสุด</h2><a href="nvn/fallacies.html">คลังวิบัติ →</a></div><div class="cards">{latest}</div></section>
<section data-node><div class="sechead"><h2>เราทำงานยังไง</h2><a href="about.html">อ่านทั้งหมด →</a></div>
<ol class="steps"><li><b>เริ่มจากแหล่งต้นทาง</b><span>งานวิจัย ตำรา และเว็บไซต์ทางการ ไม่ใช่โพสต์ที่ส่งต่อกันมา</span></li>
<li><b>ตรวจก่อนเผยแพร่</b><span>ทุกชิ้นผ่านการตรวจข้อเท็จจริงและการตรวจของคน แหล่งอ้างอิงอยู่ท้ายบทความเสมอ</span></li>
<li><b>ผิดแล้วแก้อย่างเปิดเผย</b><span>ถ้าเราพลาด เราแก้ในบทความและจดไว้ใน<a href="corrections.html">บันทึกการแก้ไข</a></span></li></ol></section>
{newsletter('')}
</div>"""
    write("index.html", page(0, NAME, f"{TAGLINE} — {PROMISE} บทความ Data และตรรกะวิบัติภาษาไทย พร้อมแหล่งอ้างอิงทุกชิ้น", body, current="", mind="zigzag", path=""))

    # about, corrections, privacy (drafts for the owner to review)
    simple = {
        "about.html": ("เกี่ยวกับเราและวิธีการทำงาน", "About the Catch ทำงานยังไง เลือกแหล่งข้อมูลแบบไหน ตรวจก่อนเผยแพร่อย่างไร และใช้ AI ตรงไหน", f"""
<h2>เราเป็นใคร</h2><p>{NAME} คือสื่อความรู้ภาษาไทยที่อยากให้คนอ่าน<b>แยกแยะได้มากขึ้นก่อนเชื่อข้อมูลที่ได้รับมา</b> เราทำงานแบบบริษัทวิจัยที่เล่าเรื่องแบบสำนักข่าวรุ่นใหม่ คุยกันแบบเพื่อน แต่ไม่มักง่าย ไม่ตื่นตูม และมีหลักการ</p>
<p class="pull">ขอให้ทุกคนคิดเป็น และไม่เชื่ออะไรเพียงเพราะได้ยินต่อกันมา เพราะเป็นตำรา เพราะคาดเดาด้วยเหตุผล หรือเพราะผู้พูดดูน่าเชื่อถือ แต่ให้พิจารณาจนรู้ได้ด้วยตัวเอง</p>
<p class="meta" style="margin-top:-14px">แนวคิดจากกาลามสูตร (Kālāma Sutta หรือ Kesaputtiya Sutta, อังคุตตรนิกาย 3.65)</p>
<p>ใต้ชื่อนี้มีสองเพจ <a href="data/index.html">Read Between the Data</a> อ่านสิ่งที่ซ่อนอยู่ในตัวเลขและงานวิจัย ส่วน <a href="nvn/index.html">วิบัติในใจฉัน</a> จับจุดผิดในข้อโต้แย้งที่เราเจอทุกวัน</p>
<h2>เราเลือกแหล่งข้อมูลยังไง</h2><ul><li>ใช้งานวิจัยที่ผ่านการตรวจทาน ตำรา และเว็บไซต์ทางการเป็นหลัก</li><li>อ้างจากต้นทาง ไม่อ้างจากโพสต์ที่ส่งต่อกันมา</li><li>ใส่แหล่งอ้างอิงไว้ท้ายบทความทุกชิ้น ให้คุณกดไปตรวจเองได้</li></ul>
<h2>ก่อนเผยแพร่ทุกชิ้นต้องผ่านอะไรบ้าง</h2><ul><li>ตรวจข้อเท็จจริงทุกตัวเลขและทุกคำอ้าง</li><li>ตรวจทานว่าคำอธิบายถูกต้อง และไม่ทำให้ง่ายเกินจนผิด</li><li>เจ้าของเพจอ่านและอนุมัติเองทุกชิ้น</li></ul>
<h2>เราใช้ AI ตรงไหน</h2><p>เราใช้ AI ช่วยค้นข้อมูล ตรวจทาน และผลิตภาพกับคลิป แต่ทุกชิ้นผ่านการอ่าน วิเคราะห์ และอนุมัติของคนก่อนเผยแพร่ และเราพยายามอย่างยิ่งที่จะทำให้ทุกคนคิด วิเคราะห์ แยกแยะ ก่อนที่จะเชื่อและตัดสินใจอะไรสักอย่าง หรืออย่างน้อยก็ช่วยให้ตัดสินใจบนหลักคิดสักหน่อย</p>
<h2>หลักที่เรายึด</h2><ul><li>หัวข้อจะแรงแค่ไหนก็ได้ แต่ต้องไม่เกินกว่าที่ข้อมูลรองรับ</li><li>ล้อที่ข้อโต้แย้ง ไม่ล้อตัวคน</li><li>ยกตัวอย่างโดยไม่พาดพิงบุคคลหรือพรรคการเมือง</li><li>มีมุมมองอีกฝั่งเสมอเมื่อเรื่องนั้นยังถกเถียงกันอยู่</li></ul>
<h2>ติดต่อเรา</h2><p>ส่งข้อความหาเราได้ทางกล่องข้อความเพจ <a href="{SECTIONS['data']['social'][0][1]}" rel="noopener">RBTD</a> หรือ <a href="{SECTIONS['nvn']['social'][0][1]}" rel="noopener">วิบัติในใจฉัน</a></p>"""),
        "corrections.html": ("บันทึกการแก้ไข", "รายการแก้ไขบทความของ About the Catch ทุกครั้งที่เราพลาด", """
<p>เราพลาดได้ และเมื่อพลาด เราจะแก้ในบทความทันที พร้อมจดไว้ที่หน้านี้ว่าแก้อะไร เมื่อไหร่ และเพราะอะไร เราไม่ลบความผิดพลาดทิ้งเงียบ ๆ</p>
<h2>วิธีแจ้งจุดผิด</h2><p>ส่งข้อความหาเราทางกล่องข้อความเพจ บอกชื่อบทความ จุดที่คิดว่าผิด และแหล่งข้อมูลที่ใช้ยืนยันถ้ามี เราจะตอบกลับทุกข้อความ</p>
<h2>รายการแก้ไข</h2><p class="empty">ยังไม่มีรายการแก้ไข · เปิดหน้านี้เมื่อเว็บเปิดตัว</p>"""),
        "privacy.html": ("นโยบายความเป็นส่วนตัว", "About the Catch เก็บข้อมูลอะไรบ้าง และไม่เก็บอะไร", """
<p>เราตั้งใจเก็บข้อมูลของคุณให้น้อยที่สุด</p>
<h2>สิ่งที่เราไม่ทำ</h2><ul><li>ไม่ใช้คุกกี้ติดตาม ไม่มีโฆษณา และไม่ส่งข้อมูลให้แพลตฟอร์มโฆษณา</li><li>ฟอนต์และไฟล์ทั้งหมดโหลดจากเว็บนี้เอง ไม่เรียกจากบริการภายนอก</li></ul>
<h2>สถิติการเข้าชม</h2><p>เราดูยอดเข้าชมแบบรวมผ่าน Cloudflare Web Analytics ซึ่งไม่ใช้คุกกี้และไม่ระบุตัวบุคคล เราเห็นแค่ภาพรวม เช่น หน้าไหนมีคนอ่านเยอะ</p>
<h2>จดหมายข่าว</h2><p>ถ้าคุณสมัครรับจดหมายข่าว เราจะเก็บอีเมลของคุณไว้เพื่อส่งจดหมายข่าวเท่านั้น ยกเลิกได้ทุกเมื่อจากลิงก์ท้ายอีเมล และขอให้เราลบอีเมลออกได้ทุกเมื่อ</p>
<h2>ติดต่อเรื่องข้อมูลส่วนบุคคล</h2><p>ขอดู แก้ไข หรือลบข้อมูลของคุณได้ทางกล่องข้อความเพจของเรา</p>
<p class="meta">ปรับปรุงล่าสุด: 9 ธ.ค. 2026</p>"""),
    }
    for p, (t, d, inner) in simple.items():
        body = f'<div class="wrap"><section class="intro" data-node><h1>{t}</h1></section><section class="prose" data-node>{inner}</section></div>'
        write(p, page(0, t, d, body, current=p, mind="zigzag", path=p))
        urls.append(p)

    write("404.html", page(0, "ไม่พบหน้านี้", "ไม่พบหน้าที่คุณหา", '<div class="wrap"><section class="intro" data-node><h1>หน้านี้ยังมืดอยู่</h1><p>ไม่พบหน้าที่คุณหา ลองกลับไป<a href="/index.html">หน้าแรก</a></p></section></div>', mind="zigzag"))

    # sitemap, robots, rss, headers
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    items = "".join(f"<item><title>{E(a['title'])}</title><link>{SITE_URL}/{SECTIONS[a['section']]['path']}/{a['slug']}.html</link><guid>{SITE_URL}/{SECTIONS[a['section']]['path']}/{a['slug']}.html</guid><pubDate>{a['date'].strftime('%a, %d %b %Y')} 00:00:00 +0700</pubDate><description>{E(a['dek'])}</description></item>" for a in arts)
    write("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{NAME}</title><link>{SITE_URL}/</link><description>{E(TAGLINE)}</description><language>th</language>{items}</channel></rss>\n')
    write("_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n/assets/*\n  Cache-Control: public, max-age=604800\n")
    print("built", len(urls), "pages,", len(arts), "articles")


if __name__ == "__main__":
    build()
