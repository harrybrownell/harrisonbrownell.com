#!/usr/bin/env python3
"""Generates the static portfolio site into ./site (GitHub Pages ready)."""
import os, html, json, re

CDN = "https://cdn.prod.website-files.com/6554e68b87d9f03d58021991/"
import sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
# Usage: python3 build.py            -> GitHub version, written next to this script
#        python3 build.py --preview  -> Claude preview version, written to ./preview
PREVIEW = "--preview" in sys.argv
SRC_DIR = HERE
OUT = os.path.join(HERE, "preview") if PREVIEW else HERE
if os.path.basename(HERE) != "harrisonbrownell-site" and not PREVIEW and os.path.isdir(os.path.join(HERE, "site")):
    OUT = os.path.join(HERE, "site")

DP_WHITE = CDN + "655cf8ac4c3f1bc6ed99eb2a_DrPepperLogo-White-RGB.png"
LOGOS = {
    "dp": DP_WHITE,
    "fansville": CDN + "655d21a06355c9a038bceed6_Fansville_logo_Maroon%403x-8.png",
    "canadadry": CDN + "655cfa0994a04330fe4d4d57_CanadaDryLogo.svg",
    "mograph": CDN + "6595f76d41f69192059d5fb8_3D_MoGraph%20copy.png",
    "ccoconut": CDN + "6639131d5808e1ffc17b5f0a_Asset%202%403x-8.png",
    "fanicures": CDN + "6595bb9717157960f0337233_Fanicures_Metal_Maroon.png",
    "fastestcan": CDN + "65960f2235301c962905a1c4_FastestCan_transparent.png",
}
TILE_LOGO = {
    "dp": DP_WHITE,
    "cd": CDN + "69dedf60720b018e05471a9b_CD_Logo_New%403x-8.png",
    "c4d": CDN + "655cfb7dc2a3e9aa48a9e3c2_Cinema4dlogo.png",
}

def vimeo(i): return ("vimeo", i)
def yt(i): return ("youtube", i)
def T(h): return ("text", h)
def img(p): return ("img", CDN + p)
def imgs(*ps): return ("gallery", [CDN + p for p in ps])
def vid(p): return ("video", CDN + p)
def ig(code): return ("ig", code)
def tt(user, vid_id): return ("tiktok", user, vid_id)
def iframe(src, ratio="16/9"): return ("iframe", src, ratio)

TEAM_ADAM_CD = T("Team:<br>Copywriter: Adam Dellavecchia<br>Creative Directors: Curtis Preteglia, Chris Jones<br>ECD: Ryan Lehr")
def H(title, sub="", anchor=""): return ("h2", title, sub, anchor)

# Each project: slug (URL), title (browser tab), name (big title on the page and
# in the list), client / agency / role / year (shown under the title and in the
# list), optional stats (big number callouts), and the page content in blocks.
PROJECTS = [
  dict(slug="fansville", title="Fansville | Harrison Brownell", name="Fansville",
       client="Dr Pepper", agency="Deutsch", role="Art Director → Senior Art Director", year="2023–2026",
       disc="Broadcast · Seasons 6–9", list_year="2023–26",
       tile="Fansville", tile_logo="dp",
       tile_img="6a9209d900d4957450b4c112_LaneKiffin_2.gif", hero="fansville",
       blocks=[
    T("Fansville is Dr Pepper's long-running college football comedy series, set in the town where college football (and Dr Pepper) mean everything. I worked on four seasons of it."),
    H("Season 9", "2026 · Senior Art Director", "season-9"),
    T("This time with Lane Kiffin... and more Dr Pepper."),
    *[vimeo(v) for v in ["1233080379","1233080844","1233080375","1251392751","1251392752","1251392753"]],
    H("Season 8", "2025 · Senior Art Director", "season-8"),
    T("Things are heating up in the town where college football (and Dr Pepper) mean everything.<br><strong><em>Are you fan enough?</em></strong>"),
    *[vimeo(v) for v in ["1132636979","1132637170","1132636697","1132637257","1132637344","1132636521","1132636804","1154100742"]],
    H("Season 7", "2024 · Art Director", "season-7"),
    T("It's the dawn of a new era in college football.<br>New conferences.<br>A new playoff format.<br>And a new college football landscape.<br>But with new beginnings also comes uncertainty.<br>And the fans don't know what to expect, or how to react.<br>Should they cling to traditions?<br>Or get on board the hype train?<br>So as we head into the great unknown,<br>grab an ice-cold Dr Pepper.<br>Because it's the only college football tradition…<br>that won't ever change. Right??"),
    *[vimeo(v) for v in ["1040472237","1040471964","1040471837","1040472531","1009231811","1009238272"]],
    H("Season 6", "2023 · Art Director", "season-6"),
    T("The temperatures are rising<br>across the college football landscape.<br>And the only way to cool off this season<br>is with an ice-cold Dr Pepper."),
    *[vimeo(v) for v in ["882773406","882773774","860658295","882773979"]],
  ]),
  dict(slug="dr-pepper-jingle", title='Dr Pepper "Jingle" | Harrison Brownell', name='Dr Pepper "Jingle"',
       client="Dr Pepper", agency="Deutsch", role="Senior Art Director", year="2026", disc="Social / Broadcast",
       tile='Dr Pepper<br>"Jingle"', tile_logo="dp",
       tile_img="69824b76def2c6bfb2fe0d87_Romeo_JingleKV.png", hero="dp",
       stats=[("4.1B+", "impressions"), ("18.1M+", "views across owned social"),
              ("270+", "media placements"), ("+1,176", "increase in organic search")],
       blocks=[
    T('On December 22, 2025, <a href="https://www.tiktok.com/@romeosshow/video/7586923248651095310" target="_blank" rel="noopener">@Romeosshow dropped their "Dr Pepper Jingle"</a>.<br>The rest is history...'),
    vimeo("1161552036"),
    T("Here's the spot in all its glory:"),
    vimeo("1158593694"),
    T("AWARDS:<br>Cannes – Social &amp; Creator – <strong>Silver Lion</strong><br>The One Show – Creator-Led Content / Single – <strong>Silver Pencil</strong><br>Cannes – Innovative Use of Creators – <strong>Shortlisted</strong><br>Cannes – Influencer &amp; Co-Creation – <strong>Shortlisted</strong><br>Cannes – Real-Time Response – <strong>Shortlisted</strong><br>Cannes – Innovation &amp; Engagement of Community – <strong>Shortlisted</strong><br>Cannes – Multiplatform Social Campaign – <strong>Shortlisted</strong><br>Clios – Use of Influencer / Creator – <strong>Silver</strong><br>Clio Creator – Viral Breakthrough – <strong>Grand Clio</strong><br>Clio Creator – Creator-Led Storytelling – <strong>Gold</strong><br>Clio Creator – Cultural Relevance – <strong>Gold</strong><br>Clio Creator – Community Engagement – <strong>Gold</strong><br>Clio Creator – Real-Time Response – <strong>Gold</strong><br>Webbys – Best Viral PR Campaign – <strong>Jury &amp; People's Choice Winner</strong><br>Webbys – Real-Time Response – <strong>Jury &amp; People's Choice Winner</strong><br>Webbys – Best Creator or Influencer Endorsements – <strong>Jury &amp; People's Choice Winner</strong><br>Shorty Awards – Real-Time Response – <strong>Winner</strong><br>Shorty Awards – Use of Viral Content – <strong>Silver</strong><br>Andys – Idea – <strong>Shortlisted</strong><br>Andys – Bravery – <strong>Shortlisted</strong>"),
    T("Team:<br>Co-CCO: Ryan Lehr<br>Senior Art Director: Harrison Brownell<br>Junior Art Director: Henry Fye<br>Editor: Tony Bernard<br>Mograph: Tian Hughes"),
  ]),
  dict(slug="canada-dry-dry-time-is-my-time", title="Canada Dry | Dry Time Is My Time | Harrison Brownell", name="Dry Time Is My Time",
       client="Canada Dry", agency="Deutsch", role="Senior Art Director", year="2026", disc="Broadcast",
       tile="Dry Time is my time", tile_logo="cd",
       tile_img="69dee713875641ef63f378ce_Apr-14-2026%2018-15-28.gif", hero="canadadry", blocks=[
    T("<strong>Canada Dry time… that’s yours and yours alone.</strong><br><br>With one crisp crack, step out of the madness and into your comfort zone. What you couldn’t control all day suddenly becomes background noise, a thing of the past. In the film, we capture the masterpiece of chaos in one person’s day, resolving in a moment that is finally all theirs. In other placements and actions, we create ways to protect your Canada Dry time at all costs."),
    *[vimeo(v) for v in ["1181658373","1181667550","1180165536"]],
  ]),
  dict(slug="dr-pepper-social", title="Dr Pepper Social | Harrison Brownell", name="Dr Pepper Social",
       client="Dr Pepper", agency="Deutsch", role="Art Director", year="2024", disc="Social",
       tile="Dr Pepper<br>Social", tile_logo="dp",
       tile_img="6839ee53c9c26638bfd40e0e_May-30-2025%2010-43-30.gif", hero="dp",
       stats=[("500K → 1M+", "Instagram followers"), ("0 → ~2M", "TikTok followers"),
              ("#1", "most engaged-with soft drink on social")],
       blocks=[
    T("Dr Pepper Social was my baby when I first started in advertising. I started on it as a Junior Art Director — now I mentor other teams on how to nail the brand's tone of voice and all that jazz.<br><br>When I was first put in charge of Dr Pepper's Instagram, it had just over 500K followers — now it has over <strong>1 million</strong>. We had 0 followers when I started on TikTok — now we have almost <strong>2 million</strong>. Dr Pepper has become <strong>the most engaged-with soft drink on social media</strong>.<br><br>Enjoy scrolling through some of my favorites. I'm featuring IG here because embedding TikToks is a pain in the butt."),
    ("igrid", ["C6HIswrSXfR","DE70PIiPZ68","DELVsAZz5P8","DBg5j9VPO0y","DBMUh2ssVbh","DAG1bkNsMxa","C-nkgflTo_3","C-A6ClLgdo8","C8mrdn1sRWd","C7MlOyuPLn_","DF-1Ypmz8PK","C5gaQUqOYMn"]),
    T("Team:<br>Copywriter: Adam Dellavecchia"),
  ]),
  dict(slug="soundsofsucculence", title="Sounds of Succulence | Harrison Brownell", name="Sounds of Succulence",
       client="Dr Pepper", agency="Deutsch", role="Art Director", year="2023", disc="Product / Music",
       tile="Sounds of Succulence", tile_logo="dp",
       tile_img="68437b20e63637629c019ee0_Pic_3%20Large.jpeg", hero="dp", blocks=[
    T("Wine &amp; cheese. Coffee &amp; donuts. Milk &amp; cookies.<br><br>Every beverage has a perfect pairing it's meant to be enjoyed with.<br>Yet with a flavor as bold as Dr Pepper Blackberry, what could possibly be its pair?<br><br>Introducing: <em>Sounds of Succulence</em><br><br>Sounds of Succulence is an ambient album filled with sounds that augment every sip of Dr Pepper Blackberry — bold percussion, sweet string harmonies, fizz, can cracks, pour sounds and ice-cube clinks. Take a listen below and be transported to a one-of-a-kind listening experience."),
    imgs("68437b2063763054fbbc5765_Pic_1%20Large.jpeg","68437b20e63637629c019ef2_Hero_2%20Large.jpeg",
         "68437b20e63637629c019ee0_Pic_3%20Large.jpeg","68437b1f506bda99679ed477_Pic_4%20Large.jpeg"),
    T("Available on streaming:"),
    iframe("https://w.soundcloud.com/player/?url=https%3A//api.soundcloud.com/playlists/1993123948&color=%23772978&auto_play=false&hide_related=false&show_comments=true&show_user=true&show_reposts=false&show_teaser=true", "auto"),
    ("ttgrid", ["7485535180917345582", "7496554874872548638"]),
    T("Team:<br>Copywriter: Adam Dellavecchia"),
  ]),
  dict(slug="creamycoconut", title="Dr Pepper Creamy Coconut | Harrison Brownell", name="Creamy Coconut",
       client="Dr Pepper", agency="Deutsch", role="Art Director", year="2022", disc="Social",
       tile="Creamy Coconut head takeover", tile_logo="dp",
       tile_img="66df57588cdc7dd3b9317bb0_CC_1.gif", hero="ccoconut", blocks=[
    T("Coconut used to be a niche flavor reserved for the rarest of rare occasions. But in 2024, it’s taking over. It’s the Jeremy Allen White of flavors. It’s taking over our self-care products. It’s taking over our food. It’s even taking over our Dr Pepper. And now it’s gonna take over our TikTok feed...<br><br><strong><em>Dr Pepper Creamy Coconut Head Takeover.</em></strong>"),
    T("In-feed TikTok videos:"),
    ("vgrid", ["sqnxHrhgAjY","fEtO3rlihAc","bn_GFGoGL6M","v_7Tawc6_5c","X8cKnSy_Klc"]),
    img("66391f734378308aa75d9992_BASE_ZS_ICE_BOTTLE_9X16.jpeg"),
    T("Instagram posts:"),
    ("mixed", [img("66391faf97a2385dc1cd7cbc_GROUP_HAND_4x5.jpeg"), ig("C53Q0EbM-eX"),
               img("66391fafade5ab44f2b58f91_BASE_ZS_ICE_4X5.jpeg")]),
    TEAM_ADAM_CD,
  ]),
  dict(slug="fanicures", title="Fanicures | Harrison Brownell", name="Fanicures",
       client="Dr Pepper", agency="Deutsch", role="Senior Art Director", year="2024", disc="Product / Experiential",
       tile="Fanicures", tile_logo="dp",
       tile_img="66df53772ea1c3a241f49907_Fanicures_1.gif", hero="fanicures", blocks=[
    T("Heisman-winning QB Caleb Williams has famously painted his nails for every game of his college career. So when Dr Pepper signed him to an NIL deal, we just couldn't resist making a nail polish... for fans. Dare to slay game day with Fanicures — by Dr Pepper &amp; Caleb Williams."),
    yt("_i-5ff8w_Lw"),
    T("The Fanicures kit:"),
    imgs("6595c0e9086124504a7cfc5c_Maroon_1%20Medium.jpeg","6595c0e9e0a1673c6a52896a_Kit_Open%20Medium.jpeg",
         "6595c0e9f461e16b88df4341_Kit_Top%20Medium.jpeg","6595c0e949ba2c14d272102d_Koozie%20Medium.jpeg",
         "6595c0e95ff43019af2d4dcd_White_1%20Medium.jpeg"),
    T("Caleb slaying the photoshoot:"),
    imgs("6595bc0e98d45a822c4986a6_DP_23_Fanicures_00125%20Large.jpeg","6595bc0e908e7fa5ccc1f6b5_DP_23_Fanicures_01332%20Large.jpeg",
         "6595bc0db3f37e98045d3003_DP_23_Fanicures_01042%20Large.jpeg","6595bc0e90625dfff5dfa734_DP_23_Fanicures_00714%20Large.jpeg",
         "6595bc0e093ed94e7f843784_DP_23_Fanicures_00698%20Large.jpeg","6595bc0d2a6cdb3a580c4b44_DP_23_Fanicures_00521%20Large.jpeg",
         "6595bc0e54eadbdccda2b0ac_DP_23_Fanicures_00589%20Large.jpeg","6595bc0e00bdce3cbdb2a2eb_DP_23_Fanicures_01540%20Large.jpeg",
         "6595bc0e3d9833116660ffad_DP_23_Fanicures_01628%20Large.jpeg"),
    TEAM_ADAM_CD,
  ]),
  dict(slug="worldsfastestcan", title="The World's Fastest Can | Harrison Brownell", name="World's Fastest Can",
       client="Dr Pepper", agency="Deutsch", role="Junior Art Director", year="2022", disc="Experiential / NASCAR",
       tile="The World's Fastest Can", tile_logo="dp",
       tile_img="66e34423159215f0398cdf55_WFC_1.gif", hero="fastestcan",
       stats=[("700+", "fans scanned the car's QR code"), ("24 hrs", "to sell out")],
       blocks=[
    T("We teamed up with Bubba Wallace and 23XI Racing to create The World's Fastest Can. Fans could get it by scanning The World's Fastest QR Code, which we put on Bubba Wallace's NASCAR car."),
    T("<strong>Step 1: Scan The World's Fastest QR Code</strong><br>We fitted Bubba Wallace's car for the Goodyear 400 with The World's Fastest QR Code. From the track to TV, over 700 fans scanned it successfully."),
    imgs("655d122eb1136cbdd1848d56_Nascar_2.jpg","659637ea45084a14ff433802_Nascar_1.jpeg"),
    T("<strong>Step 2: Get The World's Fastest Can</strong><br>From there, fans were taken to a page where they could sign up to win The World's Fastest Can — a limited-edition, blurry Dr Pepper can signed by Bubba Wallace himself. We sold out within 24 hours."),
    imgs("655be25a7651075f0ee6f30c_LTO_Smoke%204X5.png","65963af22d32d0e5e8e114e2_Artboard2%20Large.jpeg",
         "65963d34feaade98d81f27a0_Artboard1%20Large.jpeg"),
    TEAM_ADAM_CD,
  ]),
]

# Hero logos that already spell out the project name, so the text title is hidden
LOGO_HAS_NAME = {"fansville", "fanicures", "fastestcan", "ccoconut", "mograph"}

# Old URLs from the separate Fansville season pages, now sections of /work/fansville/
REDIRECTS = {"fansville-season-9": "fansville/#season-9", "fansville8": "fansville/#season-8",
             "fansville7": "fansville/#season-7", "motiongraphics": "../playground/"}

# Wide clips that play behind each title in the list. Without one, the project's GIF is used.
LIST_CLIPS = {
    "dr-pepper-jingle": "assets/list/jingle-romeo.mp4",
    # a list rotates: each time the row opens it plays the next clip
    "fansville": ["assets/list/fansville10.mp4", "assets/list/fansville9.mp4", "assets/list/fansville8.mp4",
                  "assets/list/fansville7.mp4", "assets/list/fansville6.mp4"],
    "canada-dry-dry-time-is-my-time": "assets/list/drytime.mp4",
    "fanicures": "assets/list/fanicures.mp4",
}

def page(title, body, root, active, desc="Advertising Art Director based in Los Angeles, California. Comedy, Broadcast, Social.", extra_js="", body_class=""):
    nav = lambda key, label, href: f'<a href="{href}" class="nav-link{" is-active" if active == key else ""}">{label}</a>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:image" content="{CDN}67ae58df7c6cb8b3ebc972f4_OPEN%20GRAPH%20iamge.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:slnt,wdth,wght@-10..0,25..151,1..1000&family=Montserrat:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}style.css">
</head>
<body{f' class="{body_class}"' if body_class else ""}>
<header class="nav">
  <a href="{root}" class="brand"><span class="brand-name" aria-label="Harrison Brownell"><span class="ch" aria-hidden="true">H</span><span class="ch" aria-hidden="true">A</span><span class="ch" aria-hidden="true">R</span><span class="ch" aria-hidden="true">R</span><span class="ch" aria-hidden="true">I</span><span class="ch" aria-hidden="true">S</span><span class="ch" aria-hidden="true">O</span><span class="ch" aria-hidden="true">N</span><span class="ch sp" aria-hidden="true"> </span><span class="ch" aria-hidden="true">B</span><span class="ch" aria-hidden="true">R</span><span class="ch" aria-hidden="true">O</span><span class="ch" aria-hidden="true">W</span><span class="ch" aria-hidden="true">N</span><span class="ch" aria-hidden="true">E</span><span class="ch" aria-hidden="true">L</span><span class="ch" aria-hidden="true">L</span></span><span class="brand-sub">Senior Art Director @ 72andSunny</span></a>
  <nav class="nav-links">{nav("work", "Work", root)}{nav("playground", "Rip a Pack", root + "playground/")}{nav("about", "About", root + "about/")}</nav>
</header>
<main>
{body}
</main>
<footer class="footer">
  <a href="{root}" class="footer-home">Harrisonbrownell.com</a>
</footer>
<script src="{root}site.js" defer></script>{extra_js}
</body>
</html>
"""

def render_block(b):
    k = b[0]
    if k == "text": return f'<div class="copy">{b[1]}</div>'
    if k == "h2":
        sub = f'<span>{b[2]}</span>' if b[2] else ""
        return f'<h2 class="case-section" id="{b[3]}">{b[1]}{sub}</h2>'
    if k == "vimeo":
        return f'<div class="embed"><iframe src="https://player.vimeo.com/video/{b[1]}?badge=0&amp;autopause=0&amp;byline=0&amp;title=0&amp;portrait=0" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen loading="lazy" title="Video"></iframe></div>'
    if k == "youtube":
        return f'<div class="embed"><iframe src="https://www.youtube.com/embed/{b[1]}?rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen loading="lazy" title="Video"></iframe></div>'
    if k == "vgrid":
        return '<div class="vgrid">' + "".join(f'<div class="embed tall"><iframe src="https://www.youtube.com/embed/{v}?rel=0" allowfullscreen loading="lazy" title="Video"></iframe></div>' for v in b[1]) + "</div>"
    if k == "iframe":
        return f'<div class="embed-free"><iframe src="{b[1]}" height="450" loading="lazy" allow="autoplay" title="Player"></iframe></div>'
    if k == "img": return f'<figure class="single"><img src="{b[1]}" alt="" loading="lazy"></figure>'
    if k == "gallery":
        return '<div class="masonry">' + "".join(f'<img src="{s}" alt="" loading="lazy">' for s in b[1]) + "</div>"
    if k == "mixed":
        return '<div class="masonry">' + "".join(render_item(x) for x in b[1]) + "</div>"
    if k == "igrid":
        return '<div class="masonry social">' + "".join(render_item(ig(c)) for c in b[1]) + "</div>"
    if k == "ttgrid":
        return '<div class="masonry social">' + "".join(f'<div class="post"><iframe src="https://www.tiktok.com/embed/v2/{v}" loading="lazy" allowfullscreen title="TikTok"></iframe></div>' for v in b[1]) + "</div>"
    raise ValueError(k)

def render_item(x):
    if x[0] == "img": return f'<img src="{x[1]}" alt="" loading="lazy">'
    if x[0] == "video": return f'<video src="{x[1]}" autoplay muted loop playsinline></video>'
    if x[0] == "ig":
        return f'<div class="post ig"><iframe src="https://www.instagram.com/p/{x[1]}/embed/" loading="lazy" allowtransparency="true" title="Instagram post"></iframe></div>'
    raise ValueError(x[0])

def build():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for p in PROJECTS:
        name = html.escape(p["name"], quote=False)
        src = LIST_CLIPS.get(p["slug"]) or (CDN + p["tile_img"])
        if isinstance(src, list):
            layer = "".join(f'<video class="clip{" on" if k == 0 else ""}" src="{c}" muted loop playsinline preload="{"auto" if k == 0 else "none"}"></video>'
                            for k, c in enumerate(src))
        elif src.endswith((".mp4", ".webm")):
            layer = f'<video src="{src}" muted loop playsinline preload="auto"></video>'
        else:
            layer = f'<img src="{src}" alt="" loading="lazy">'
        year = p.get("list_year", p["year"])
        rows.append(f'''  <a class="row" href="work/{p["slug"]}/">
    <span class="row-media">{layer}</span>
    <span class="row-title">{name}</span>
    <span class="row-meta"><span>{p["client"]}</span><span>{p["disc"]} · {year}</span></span>
  </a>''')
    home = '<section class="list">\n' + "\n".join(rows) + "\n</section>"
    write("index.html", page("Harrison Brownell | Art Director", home, "", "work",
          desc="Harrison Brownell, Senior Art Director at 72andSunny in Los Angeles. Comedy, social, and big swings."))

    for i, p in enumerate(PROJECTS):
        ko = " knockout" if p["hero"] in ("fansville", "ccoconut", "fastestcan") else ""
        meta = "".join(f'<div><dt>{k}</dt><dd>{html.escape(v, quote=False)}</dd></div>'
                       for k, v in (("Client", p["client"]), ("Agency", p["agency"]), ("Role", p["role"]), ("Year", p["year"]))
                       if not (k == "Agency" and v == p["client"]))
        body = f'''<article class="project">
<div class="hero-logo{ko}"><img src="{LOGOS[p["hero"]]}" alt="{html.escape(p["name"])}"></div>
<header class="case-head">
  <h1 class="case-title{" sr-only" if p["hero"] in LOGO_HAS_NAME else ""}">{html.escape(p["name"], quote=False)}</h1>
  <dl class="case-meta">{meta}</dl>
</header>
'''
        if p.get("stats"):
            body += '<div class="stats">' + "".join(
                f'<div class="stat"><span class="stat-num">{html.escape(n, quote=False)}</span><span class="stat-label">{html.escape(l, quote=False)}</span></div>'
                for n, l in p["stats"]) + "</div>\n"
        body += "\n".join(render_block(b) for b in p["blocks"])
        prev_p = PROJECTS[i - 1]
        next_p = PROJECTS[(i + 1) % len(PROJECTS)]
        body += f'''
<nav class="case-nav" aria-label="More work">
  <a class="case-prev" href="../{prev_p["slug"]}/"><span>Previous</span>{html.escape(prev_p["name"], quote=False)}</a>
  <a class="case-next" href="../{next_p["slug"]}/"><span>Next project</span>{html.escape(next_p["name"], quote=False)}</a>
</nav>
</article>'''
        write(f"work/{p['slug']}/index.html", page(p["title"], body, "../../", "work"))

    # Old Fansville season URLs forward to their section of the combined page
    for old, target in REDIRECTS.items():
        write(f"work/{old}/index.html", f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Fansville | Harrison Brownell</title>
<meta http-equiv="refresh" content="0; url=../{target}">
<link rel="canonical" href="../{target}">
<style>body{{background:#000;color:#888;font:14px sans-serif;padding:40px}}a{{color:#fff}}</style></head>
<body>Moved to <a href="../{target}">Fansville</a>.</body></html>
''')

    trophy_defs = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
  <linearGradient id="tg-silver" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4f4f4"/><stop offset=".5" stop-color="#a9a9a9"/><stop offset="1" stop-color="#6d6d6d"/></linearGradient>
  <linearGradient id="tg-gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe7a3"/><stop offset=".5" stop-color="#d4a43a"/><stop offset="1" stop-color="#8a6416"/></linearGradient>
  <symbol id="trophy" viewBox="0 0 48 56">
    <path d="M12 4h24v10c0 9-5.4 15-12 15S12 23 12 14z"/>
    <path d="M12 8H5c0 8 3.5 12.5 8.5 13.5M36 8h7c0 8-3.5 12.5-8.5 13.5" fill="none" stroke-width="3" stroke-linecap="round"/>
    <path d="M21 29h6v9h-6z"/>
    <path d="M14 42h20l2 6H12z"/>
    <path d="M10 48h28v5H10z"/>
  </symbol></defs></svg>'''
    def award(tone, big, label):
        return (f'<li><svg class="trophy {tone}" viewBox="0 0 48 56" aria-hidden="true"><use href="#trophy"/></svg>'
                f'<strong>{big}</strong><span>{label}</span></li>')
    highlights = "".join([
        award("silver", "Silver Lion", "Cannes Lions · Social &amp; Creator"),
        award("gold", "Grand Clio", "Clio Creator · Viral Breakthrough"),
        award("gold", "4× Gold Clio", "Clio Creator"),
        award("gold", "6× Webby Winner", "Jury &amp; People's Choice"),
        award("silver", "Silver Pencil", "The One Show · Creator-Led Content"),
    ])
    about = trophy_defs + f"""<section class="about">
  <div class="about-hero">
    <h1>I'm Harrison</h1>
    <p class="about-lede">Senior Art Director at 72andSunny in Los Angeles. Comedy, social, and big swings.</p>
    <p class="copy">- I love raw fish<br>- I can drive stick shift</p>
  </div>
  <div class="about-block">
    <h2>Highlights</h2>
    <ul class="highlights">{highlights}</ul>
    <p class="copy small">All for Dr Pepper "Jingle" with @Romeosshow.</p>
  </div>
  <div class="about-block">
    <h2>Contact</h2>
    <p class="copy"><a href="mailto:harrybrownell@gmail.com?subject=Hey%20Harrison!">harrybrownell@gmail.com</a><br><a href="tel:+18017098639">801-709-8639</a></p>
  </div>
  <div class="about-block">
    <h2>Experience</h2>
    <p class="copy">72andSunny – Senior Art Director // 2026–Present<br>Deutsch LA – Senior Art Director // 2025–2026<br>Deutsch LA – Art Director // 2023–2025<br>Deutsch LA – Junior Art Director // 2021–2023<br>BYU AdLab – Student Art Director // 2018–2021</p>
  </div>
  <div class="about-block">
    <h2>Awards</h2>
    <p class="copy small">Cannes Lions – Social &amp; Creator – <strong>Silver Lion</strong><br>The One Show – Creator Content: Creator-Led Content / Single – <strong>Silver Pencil</strong><br>Cannes Lions – Innovative Use of Creators – Shortlisted<br>Cannes Lions – Influencer &amp; Co-Creation – Shortlisted<br>Cannes Lions – Real-Time Response – Shortlisted<br>Cannes Lions – Innovation &amp; Engagement of Community – Shortlisted<br>Cannes Lions – Multiplatform Social Campaign – Shortlisted<br>Clio Creator – Viral Breakthrough – <strong>Grand Clio</strong><br>Clio Creator – Creator-Led Storytelling – <strong>Gold</strong><br>Clio Creator – Cultural Relevance – <strong>Gold</strong><br>Clio Creator – Community Engagement – <strong>Gold</strong><br>Clio Creator – Real-Time Response – <strong>Gold</strong><br>Clios – Use of Influencer / Creator – <strong>Silver</strong><br>Webbys – PR Campaigns / Best Viral PR Campaign – <strong>Jury Winner</strong><br>Webbys – PR Campaigns / Best Viral PR Campaign – <strong>People's Choice Winner</strong><br>Webbys – PR Campaigns / Real-Time Response – <strong>Jury Winner</strong><br>Webbys – PR Campaigns / Real-Time Response – <strong>People's Choice Winner</strong><br>Webbys – PR Campaigns / Best Creator or Influencer Endorsements – <strong>Jury Winner</strong><br>Webbys – PR Campaigns / Best Creator or Influencer Endorsements – <strong>People's Choice Winner</strong><br>Shorty Awards – Real-Time Response – <strong>Winner</strong><br>Shorty Awards – Use of Viral Content – Silver<br>Andys – Idea – Shortlisted<br>Andys – Bravery – Shortlisted<br><br>2021 One Club for Creativity – Young Ones Portfolio Award<br>2021 One Club ADC Merit – Coca-Cola<br>2021 International Andys Gold – Coca-Cola<br>2021 Clio Shortlist – Medela<br>2021 Tellys Gold – Medela<br>2021 Tellys Silver – SoundCloud<br>2021 Tellys Bronze – Coca-Cola<br>2021 District ADDYs Silver – SoundCloud<br>2021 Utah ADDYs Gold – Hidden Valley Ranch<br>2021 Utah ADDYs Silver – SoundCloud<br>2021 Utah ADDYs Silver – Medela<br>2021 Utah ADDYs Silver – Happy Socks</p>
  </div>
  <div class="about-block">
    <h2>Press</h2>
    <p class="copy small">Ad Age 2024 – Pizza Hut: Sorry, Chicago<br>Marketing Dive 2024 – Dr Pepper Social &amp; Fanicures<br>The Wall Street Journal 2024 – Dr Pepper Fansville &amp; Social<br>Forbes 2023 – Dr Pepper Fansville<br>People 2023 – Dr Pepper Fansville<br>Ad Age 2023 – Dr Pepper Fansville<br>Sports Illustrated 2023 – Dr Pepper Fansville<br>EssentiallySports 2023 – Dr Pepper World's Fastest Can<br>Outsider 2023 – Dr Pepper World's Fastest Can<br>FanSided 2023 – Dr Pepper World's Fastest Can</p>
  </div>
</section>"""
    write("about/index.html", page("Harrison Brownell | About", about, "../", "about"))

    # Playground: draggable wall of 3D / motion experiments (data in play_items.json,
    # thumbnails and loops in assets/play/, behaviour in playground.js)
    items = open(os.path.join(SRC_DIR, "play_items.json"), encoding="utf-8").read()
    play = f"""<section class="pg" tabindex="0" aria-label="Playground: drag to explore, click a piece to open it">
  <div class="pg-world"></div>
  <div class="pg-intro"><h1>Playground</h1><p>3D, motion and other experiments.<br>Drag around. Click anything to open it.</p></div>
</section>
<div class="lb" hidden role="dialog" aria-modal="true" aria-label="Viewer">
  <button class="lb-close" type="button" aria-label="Close">✕</button>
  <button class="lb-prev" type="button" aria-label="Previous">←</button>
  <div class="lb-stage"></div>
  <button class="lb-next" type="button" aria-label="Next">→</button>
  <div class="lb-foot"><span class="lb-cap"></span><span class="lb-count"></span></div>
</div>
<script type="application/json" id="pg-data">{items}</script>"""
    # Playground is now a pack of "Harrison's Art" cards (art in assets/cards/, list in
    # cards.json, behaviour in cards.js). The draggable wall above is kept in case it comes back.
    cards = json.load(open(os.path.join(SRC_DIR, "cards.json"), encoding="utf-8"))
    # Card text (name, HP, moves...) lives in cards_meta.json, keyed by image file
    meta_path = os.path.join(SRC_DIR, "cards_meta.json")
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
    pack = json.dumps({"back": "../assets/cards/_back.webp", "total": len(cards),
                       "cards": [dict(meta.get(c, {}), src="../assets/cards/" + c, no=i + 1) for i, c in enumerate(cards)]},
                      ensure_ascii=False).replace("</", "<\\/")
    play = f"""<section class="tcg" aria-label="Playground: a pack of 10 random cards from my 3D and motion work">
  <h1 class="sr-only">Playground</h1>
  <div class="tcg-stage"><div class="tcg-tilt"><div class="tcg-ring"></div></div></div>
  <p class="tcg-hint" aria-live="polite"></p>
  <p class="tcg-about">Check out some of my 3D art. I used to make something new every day but then I started working in advertising and don't have time.</p>
  <div class="tcg-grid" hidden></div>
  <button class="tcg-again" type="button" hidden>Rip Another <span aria-hidden="true">↻</span></button>
</section>
<script type="application/json" id="tcg-data">{pack}</script>"""
    write("playground/index.html", page("Playground | Harrison Brownell", play, "../", "playground",
          desc="3D, motion and other experiments by Harrison Brownell.",
          extra_js='\n<script src="../cards.js" defer></script>', body_class="is-playground"))
    if not PREVIEW:
        # GitHub manages the CNAME file once a custom domain is set in Settings > Pages.
        write(".nojekyll", "")
    else:
        import shutil
        for f in ("style.css", "site.js", "playground.js", "cards.js"):
            shutil.copy(os.path.join(HERE if os.path.exists(os.path.join(HERE, f)) else os.path.join(HERE, "site"), f), os.path.join(OUT, f))

def localize(s, rel):
    depth = rel.count("/")
    root = "../" * depth
    def asset(m):
        return root + "assets/" + urllib.parse.unquote(m.group(1)).replace(" ", "-").replace("@", "-")
    import re
    if PREVIEW or os.path.isdir(os.path.join(OUT, "assets")):
        s = re.sub(re.escape(CDN) + r'([^"\' )]+)', asset, s)
    if PREVIEW:
        def ext(url, thumb, site, tall):
            img = ""
            if os.path.exists(os.path.join(OUT, "assets", "thumbs", thumb)):
                img = f'<img src="{root}assets/thumbs/{thumb}" alt="" loading="lazy">'
            return f'<a class="embed ext{tall or ""}{" has-thumb" if img else ""}" href="{url}">{img}<span><b>▶</b> Watch on {site}</span></a>'
        s = re.sub(r'href="((?:\.\./)*(?:work/[^"/]+/|about/|playground/)?)"', lambda m: f'href="{m.group(1)}index.html"', s)
        # ../slug/ and ../slug/#anchor links between case studies (and redirect targets)
        s = re.sub(r'(href="|url=)((?:\.\./)+[^"/#]+/)(#[^"]*)?"', lambda m: f'{m.group(1)}{m.group(2)}index.html{m.group(3) or ""}"', s)
        s = re.sub(r'<div class="embed( tall)?"><iframe src="https://player\.vimeo\.com/video/(\d+)[^"]*"[^>]*></iframe></div>',
                   lambda m: ext(f"https://vimeo.com/{m.group(2)}", f"vimeo-{m.group(2)}.jpg", "Vimeo", m.group(1)), s)
        s = re.sub(r'<div class="embed( tall)?"><iframe src="https://www\.youtube\.com/embed/([^?"]+)[^"]*"[^>]*></iframe></div>',
                   lambda m: ext(f"https://www.youtube.com/watch?v={m.group(2)}", f"youtube-{m.group(2)}.jpg", "YouTube", m.group(1)), s)
        s = re.sub(r'<div class="post ig"><iframe src="https://www\.instagram\.com/p/([^/]+)/embed/"[^>]*></iframe></div>',
                   lambda m: f'<a class="post ext" href="https://www.instagram.com/p/{m.group(1)}/" target="_blank" rel="noopener"><span>View on Instagram</span></a>', s)
        s = re.sub(r'<div class="post"><iframe src="https://www\.tiktok\.com/embed/v2/(\d+)"[^>]*></iframe></div>',
                   lambda m: f'<a class="post ext" href="https://www.tiktok.com/@drpepper/video/{m.group(1)}" target="_blank" rel="noopener"><span>View on TikTok</span></a>', s)
        s = re.sub(r'<div class="embed-free"><iframe src="(https://w\.soundcloud[^"]*)"[^>]*></iframe></div>',
                   lambda m: '<a class="embed ext short" href="' + m.group(1) + '" target="_blank" rel="noopener"><span>▶ Listen on SoundCloud</span></a>', s)
        s = s.replace(' target="_blank" rel="noopener"', '')
    return s

def write(rel, s):
    if rel.endswith(".html"): s = localize(s, rel)
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(s)

if __name__ == "__main__":
    build()
    print("built", len(PROJECTS), "projects")
