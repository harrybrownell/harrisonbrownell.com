#!/usr/bin/env python3
"""Generates the static portfolio site into ./site (GitHub Pages ready)."""
import os, html, json, re

CDN = "https://cdn.prod.website-files.com/6554e68b87d9f03d58021991/"
import sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__))
# Usage: python3 build.py            -> GitHub version, written next to this script
#        python3 build.py --preview  -> Claude preview version, written to ./preview
PREVIEW = "--preview" in sys.argv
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

TEAM_ADAM_CD = T("Team:<br>Copy Writer: Adam Dellavecchia<br>Creative Directors: Curtis Preteglia, Chris Jones<br>ECD: Ryan Lehr")

PROJECTS = [
  dict(slug="dr-pepper-jingle", title='@Romeosshow + Dr Pepper "Dr Pepper Jingle"',
       tile='Dr Pepper<br>"Jingle"', tile_logo="dp",
       tile_img="69824b76def2c6bfb2fe0d87_Romeo_JingleKV.png", hero="dp", blocks=[
    T('On December 22nd 2025 <a href="https://www.tiktok.com/@romeosshow/video/7586923248651095310" target="_blank" rel="noopener">@Romeosshow dropped their "Dr Pepper Jingle"</a>.<br>The rest is history...'),
    vimeo("1161552036"),
    T("STATS:<br>Over 4.1 Billion Impressions<br>18.1+ Million Views Across All Owned Social Content<br>270+ Placements Among Outlets<br>+1,176 Increase in Organic Search for Dr Pepper"),
    T("AWARDS:<br>Cannes – Social &amp; Creator – <strong>Silver Lion</strong><br>Cannes – Innoviation Use of Creators – <strong>Shortlisted</strong><br>Cannes – Influencer &amp; Co-Creation – <strong>Shortlisted</strong><br>Cannes – Real Time Response – <strong>Shortlisted</strong><br>Cannes – Innovation &amp; Engagement of Community – <strong>Shortlisted</strong><br>Cannes – Multiplatform Social Campaign – <strong>Shortlisted</strong><br>CLIOS – Use of Influencer / Creator – <strong>Silver Winner</strong><br>CLIOS CREATOR – Viral Breakthrough – <strong>Grand Clio</strong><br>CLIOS CREATOR – Creator-Led Storytelling – <strong>Gold Clio</strong><br>CLIOS CREATOR – Cultural Relevance – <strong>Gold Clio</strong><br>CLIOS CREATOR – Community Engagement – <strong>Gold Clio</strong><br>CLIOS CREATOR – Real Time Response – <strong>Gold Clio</strong><br>Webby's – Best Viral PR Campaign – <strong>Jury Winner</strong><br>Webby's – Best Viral PR Campaign – <strong>People's Choice Winner</strong><br>Webby's – Real Time Response – <strong>Jury Winner</strong><br>Webby's – Real Time Response – <strong>People's Choice Winner</strong><br>Webby's – Best Creator or Influencer Endorsements – <strong>Jury Winner</strong><br>Webby's – Best Creator or Influencer Endorsements – <strong>People's Choice Winner</strong><br>Shorty’s – Real Time Response – <strong>Winner</strong><br>Shorty’s – Use of Viral Content – <strong>Silver</strong><br>Andy's – Idea – <strong>Shortlisted</strong><br>Andy's – Bravery – <strong>Shortlisted</strong>"),
    T("Here's the spot in all it's glory:"),
    vimeo("1158593694"),
    T("Team:<br>Co-CCO: Ryan Lehr<br>Senior Art Director: Harrison Brownell<br>Junior Art Director: Henry Fye<br>Editor: Tony Bernard<br>Mograph: Tian Hughes"),
  ]),
  dict(slug="fansville-season-9", title="Fansville Season 9", tile="Fansville<br>Season 9", tile_logo="dp",
       tile_img="6a9209d900d4957450b4c112_LaneKiffin_2.gif", hero="fansville", blocks=[
    T("<strong>FANSVILLE SEASON 9</strong><br>This time with Lane Kiffin... and more Dr Pepper."),
    *[vimeo(v) for v in ["1233080379","1233080844","1233080375","1251392751","1251392752","1251392753"]],
  ]),
  dict(slug="canada-dry-dry-time-is-my-time", title="Canada Dry | Dry Time is My Time", tile="Dry Time is my time", tile_logo="cd",
       tile_img="69dee713875641ef63f378ce_Apr-14-2026%2018-15-28.gif", hero="canadadry", blocks=[
    T("<strong>Canada Dry time… that’s yours and yours alone.</strong><br><br>With one crisp crack, step out of the madness and into your comfort zone. What you couldn’t control all day suddenly becomes background noise, a thing of the past. In the film, we’ll capture the masterpiece of chaos in one person’s day, resolving in a moment that is finally all theirs. In other placements and actions, we’ll create ways to protect your Canada Dry time at all costs."),
    *[vimeo(v) for v in ["1181658373","1181667550","1180165536"]],
  ]),
  dict(slug="fansville8", title="Fansville Season 8", tile="Fansville<br>Season 8", tile_logo="dp",
       tile_img="6a920fbb6115044773fd69c0_JerryJones_1.gif", hero="fansville", blocks=[
    T("<strong>FANSVILLE SEASON 8</strong><br>Things are heating up in the town where college football (and Dr Pepper) mean everything.<br><strong><em>Are you fan enough?</em></strong>"),
    *[vimeo(v) for v in ["1132636979","1132637170","1132636697","1132637257","1132637344","1132636521","1132636804","1154100742"]],
  ]),
  dict(slug="dr-pepper-social", title="Dr Pepper Social", tile="Dr Pepper<br>Social", tile_logo="dp",
       tile_img="6839ee53c9c26638bfd40e0e_May-30-2025%2010-43-30.gif", hero="dp", blocks=[
    T("Dr Pepper Social was my baby when I first started in advertsiing.<br>I started on it as a Junior Art Director - now I'm mentoring other teams on how to have the correct tone of voice and all that jazz.<br><br>When I was first put in charge of Dr Pepper Instagram it has just over 500k followers - now it has over <strong>1 million</strong><br>We had 0 followers when I started on TikTok - now we have almost <strong>2 million<br>Dr Pepper has become the most engaged with Soft Drink on social media.</strong><br><br>Enjoy scrolling through some of my favorites. I'm featuring IG here because embedding TikToks is a pain in the butt."),
    ("igrid", ["C6HIswrSXfR","DE70PIiPZ68","DELVsAZz5P8","DBg5j9VPO0y","DBMUh2ssVbh","DAG1bkNsMxa","C-nkgflTo_3","C-A6ClLgdo8","C8mrdn1sRWd","C7MlOyuPLn_","DF-1Ypmz8PK","C5gaQUqOYMn"]),
    T("Team:<br>Copywriter: Adam Dellavecchia"),
  ]),
  dict(slug="fansville7", title="Fansville Season 7", tile="Fansville<br>Season 7", tile_logo="dp",
       tile_img="69708927ad5eb12d68a930e6_ezgif.com-video-to-webp-converter.webp", hero="fansville", blocks=[
    T("<strong>SEASON 7</strong><br><br>It's the dawn of a new era in College Football.<br>New conferences.<br>A new playoff format.<br>And a new College Football landscape.<br>But with new beginnings also comes uncertainty.<br>And the fans don't know what to expect, or how to react<br>Should they cling to traditions?<br>Or get on board the hype train?<br>So as we head into the great unknown,<br>grab an ice-cold Dr Pepper. Because it's the only College Football tradition…<br>that won't ever change. Right??"),
    *[vimeo(v) for v in ["1040472237","1040471964","1040471837","1040472531","1009231811","1009238272"]],
  ]),
  dict(slug="fansville", title="Fansville Season 6", tile="Fansville<br>Season 6", tile_logo="dp",
       tile_img="66df45bb54e3243986c1286d_FV_S6_1_Small.gif", hero="fansville", blocks=[
    T("<strong>SEASON 6</strong><br><br>The temperatures are rising<br>across the College Football landscape.<br>And the only way to cool off this season,<br>is with an ice-cold Dr Pepper."),
    *[vimeo(v) for v in ["882773406","882773774","860658295","882773979"]],
  ]),
  dict(slug="motiongraphics", title="Motion Graphics", tile="Motion<br>Graphics", tile_logo="c4d",
       tile_img="66df57f5c0ad0920f5ce1433_MG_1.gif", hero="mograph", blocks=[
    T("Motion design has always been a passion of mine. I often find myself watching hour long tutorials about how to do random things in Cinema 4D. I love doing daily renders but sadly, life has gotten a little busy to keep that up. All of that being said, check out this section to see some of my dabbling over the past couple of years."),
    T("Some 3D Mograph for Shop.Filayyyy - a popular basketball comentator on Instagram"),
    ("mixed", [vid("6596020241f6919205a430fb_Hoodie_1080_1920-1-transcode.mp4"),
               img("6596033e35301c9629fe851f_Purple_Hoodie_i1_0235.png"),
               img("6596036ab810b11ff888ec18_White_Hoodie_i1_i1_0198.png"),
               img("659c74a0550ecc4999d7d71e_Purple_Hoodie_i1_0214.jpeg")]),
    T("Explainer video for Candle, a coding startup."),
    yt("y8KQbYUFwkk"),
    T("A spec campaign I made a in school for a Coca-Cola streaming service."),
    vimeo("506204488"),
    T("Various Renderings"),
    ("mixed", [vid("6595f29e211871302d90f01e_BlueCube_2-transcode.mp4"),
               vid("6595f2e8ed8c454931f57920_June_21_4-transcode.mp4"),
               vid("6595f301461310a7c4971289_June_23_blue-transcode.mp4")] + [img(p) for p in [
      "6595fa0eecd164b70503e401_May_7_0050%20Large.jpeg","6595fa0fbf01415ff3d3ec94_DailyRender_15_Hippocampus_Close_1_0000%20Large.jpeg",
      "6595fa106c841c5d1a472fe5_DailyRender_March_05%20Large.jpeg","6595fa11b97a8293b28ea59d_DailyRender_13_3_0000%20Large.jpeg",
      "6595fa102ef37a588159077b_may_18_3_0038%20Large.jpeg","6595fa0ebf01415ff3d3eb61_May_6_1_0016%20Large.jpeg",
      "6595fa1045084a14ff1cb190_June_8_2_0038%20Large.jpeg","6595fa11f21f96309dceb5b0_DailyRender_23_2_0038%20Large.jpeg",
      "6595fa111a24e1c99d0cf0f5_May_10_0038%20Large.jpeg","6595fa12bfa9c26dacc2314a_May_27_1_1_0038%20Large.jpeg",
      "6595fa12600e4a642a548f7c_May_26_2_0038%20Large.jpeg","6595fa12705191286bc8cfc8_Orange_Bucky%20Large.jpeg",
      "6595fa0ee0015dd05ac36da1_May_12_2_0050%20Large.jpeg","6595fa0e2b5c3b8bbc45bfec_may_20_1_0038%20Large.jpeg",
      "6595fa0c47506f9952b90b20_April_29_0031%20Large.jpeg","6595fa0f529344105d4faa57_DailyRender_16_02%20Large.jpeg",
      "6595fa0d2b5c3b8bbc45bfa4_June_4_JIC_3_0038%20Large.jpeg","6595fa107a5c132fe0d943ca_DailyRender_March_05_2%20Large.jpeg",
      "6595fa0fe0015dd05ac36e44_May_2_1_0038%20Large.jpeg","6595fa10b4d9324fee2d6a7c_DailyRender_12_far0022%20Large.jpeg",
      "6595fa1045084a14ff1cb18c_DailyRender_06-1%20Large.jpeg","6595fa10c2efada2a34c0ddf_May_13-2_0038%20Large.jpeg",
      "6595fa120e17fa503974abf6_may_28_1_0010%20Large.jpeg","6595fa10c2efada2a34c0de2_June_19_1_0129%20Large.jpeg",
      "6595fa11b97a8293b28ea56c_DailyRender_March_27_0000%20Large.jpeg","6595fa1182dbc06ddb139e88_DailyRender_13_1_Close0000%20Large.jpeg",
      "6595fa1247506f9952b9113d_may_23_2_0038%20Large.jpeg","6595fa0e6c841c5d1a472eb8_May_15_1_0038%20Large.jpeg",
      "6595fa0e0374c74111ff00eb_June_21_3_0129%20Large.jpeg","6595fa0ee1741ae3dfb58bf7_June_6_1_0011%20Large.jpeg",
      "6595fa0c5f0a439690193b83_DailyRender_08_far%20Large.jpeg","6595fa0fbd36f9e6d4befcfb_DailyRender_11_Far%20Large.jpeg",
      "6595fa0f1a24e1c99d0cee6c_June_9_1_0038%20Large.jpeg","6595fa1226c19f4167be5dd0_May_29_1_0008%20Large.jpeg",
      "6595fa0fc2efada2a34c0ca1_DailyRender_March_26_0000%20Large.jpeg","6595fa1041f69192059f3172_June_24_3_0022%20Large.jpeg",
      "6595fa1290cf72849d42dd12_may_19_1_0053%20Large.jpeg","6595fa117a5c132fe0d94428_may_21_3_0038%20Large.jpeg",
      "6595fa0f3854810b90d0c9dc_DailyRender_13_1_0000%20Large.jpeg","6595f424bf01415ff3cfad9e_Orange_CubeExtrude_Final.webp",
      "6595fa12211871302d95ff86_May_25_1_0029%20Large.jpeg"]]),
    T('Want to see more? Check out my instagram:<br><a href="https://www.instagram.com/hjb3d/" target="_blank" rel="noopener">hjb3D</a>'),
  ]),
  dict(slug="soundsofsucculence", title="Sounds of Succulence", tile="Sounds of Succulence", tile_logo="dp",
       tile_img="68437b20e63637629c019ee0_Pic_3%20Large.jpeg", hero="dp", blocks=[
    T("Wine &amp; cheese. Coffee &amp; donuts. Milk &amp; cookies<br><br>Every beverage has a perfect pairing that it's meant to be enjoyed with it.<br>Yet with a flavor as bold as Dr Pepper Blackberry, what could possibly be its pair?<br><br>Introducing: <em>Sounds of Succulence</em><br><br>Sounds of Succulence is an ambient album will be filled with sounds that augment every sip of Dr Pepper Blackberry—bold percussion, sweet string harmonies, fizz, can cracks, pour sounds, and ice-cube clinks. Take a listen below and be transported to a one-of-a-kind listening experience."),
    imgs("68437b2063763054fbbc5765_Pic_1%20Large.jpeg","68437b20e63637629c019ef2_Hero_2%20Large.jpeg",
         "68437b20e63637629c019ee0_Pic_3%20Large.jpeg","68437b1f506bda99679ed477_Pic_4%20Large.jpeg"),
    T("Available on Streaming:"),
    iframe("https://w.soundcloud.com/player/?url=https%3A//api.soundcloud.com/playlists/1993123948&color=%23772978&auto_play=false&hide_related=false&show_comments=true&show_user=true&show_reposts=false&show_teaser=true", "auto"),
    ("ttgrid", ["7485535180917345582", "7496554874872548638"]),
    T("Team:<br>Copywriter: Adam Dellavecchia"),
  ]),
  dict(slug="creamycoconut", title="Dr Pepper Creamy Coconut", tile="Creamy Coconut head takeover", tile_logo="dp",
       tile_img="66df57588cdc7dd3b9317bb0_CC_1.gif", hero="ccoconut", blocks=[
    T("Coconut used to be a niche flavor reserved for the rarest of rare occasions. But in 2024, It’s taking over. It’s the Jeremy Allen White of flavors. It’s taking over our self-care products. It’s taking over our food. It’s even taking over our Dr Pepper. And now it’s gonna take over our TikTok feed...<br><br><strong><em>Dr Pepper Creamy Coconut Head Takeover.</em></strong>"),
    T("In-Feed TikTok Videos:"),
    ("vgrid", ["sqnxHrhgAjY","fEtO3rlihAc","bn_GFGoGL6M","v_7Tawc6_5c","X8cKnSy_Klc"]),
    img("66391f734378308aa75d9992_BASE_ZS_ICE_BOTTLE_9X16.jpeg"),
    T("Instagram Posts:"),
    ("mixed", [img("66391faf97a2385dc1cd7cbc_GROUP_HAND_4x5.jpeg"), ig("C53Q0EbM-eX"),
               img("66391fafade5ab44f2b58f91_BASE_ZS_ICE_4X5.jpeg")]),
    TEAM_ADAM_CD,
  ]),
  dict(slug="fanicures", title="Fanicures", tile="Fanicures", tile_logo="dp",
       tile_img="66df53772ea1c3a241f49907_Fanicures_1.gif", hero="fanicures", blocks=[
    T("Heisman winning QB, Caleb Williams, has infamously painted his nails for every game of his college career. So when Dr Pepper signed him to an NIL deal, we just couldn't resist making a nail polish... for fans. Dare to slay game day with Fanicures -- by Dr Pepper &amp; Caleb Williams."),
    yt("_i-5ff8w_Lw"),
    T("Fanicures Kit:"),
    imgs("6595c0e9086124504a7cfc5c_Maroon_1%20Medium.jpeg","6595c0e9e0a1673c6a52896a_Kit_Open%20Medium.jpeg",
         "6595c0e9f461e16b88df4341_Kit_Top%20Medium.jpeg","6595c0e949ba2c14d272102d_Koozie%20Medium.jpeg",
         "6595c0e95ff43019af2d4dcd_White_1%20Medium.jpeg"),
    T("Caleb Slaying the Photoshoot:"),
    imgs("6595bc0e98d45a822c4986a6_DP_23_Fanicures_00125%20Large.jpeg","6595bc0e908e7fa5ccc1f6b5_DP_23_Fanicures_01332%20Large.jpeg",
         "6595bc0db3f37e98045d3003_DP_23_Fanicures_01042%20Large.jpeg","6595bc0e90625dfff5dfa734_DP_23_Fanicures_00714%20Large.jpeg",
         "6595bc0e093ed94e7f843784_DP_23_Fanicures_00698%20Large.jpeg","6595bc0d2a6cdb3a580c4b44_DP_23_Fanicures_00521%20Large.jpeg",
         "6595bc0e54eadbdccda2b0ac_DP_23_Fanicures_00589%20Large.jpeg","6595bc0e00bdce3cbdb2a2eb_DP_23_Fanicures_01540%20Large.jpeg",
         "6595bc0e3d9833116660ffad_DP_23_Fanicures_01628%20Large.jpeg"),
    TEAM_ADAM_CD,
  ]),
  dict(slug="worldsfastestcan", title="World's Fastest Can", tile="The World's Fastest Can", tile_logo="dp",
       tile_img="66e34423159215f0398cdf55_WFC_1.gif", hero="fastestcan", blocks=[
    T("We teamed up with Bubba Wallace and 23XI Racing to create The World's Fastest Can. We allowed fans to get the World's Fastest Can by scanning the World's Fastest QR code, a QR code we placed on a Bubba Wallace's NASCAR."),
    T("<strong>Step 1: Scan 'The World's Fastest QR Code'</strong><br>We fitted up Bubba Wallace's car for the Goodyear 400 with The World's Fastest QR Code. From the track to TV, over 700 fans scanned successfully."),
    imgs("655d122eb1136cbdd1848d56_Nascar_2.jpg","659637ea45084a14ff433802_Nascar_1.jpeg"),
    T("<strong>Step 2: Get 'The World's Fastest Can'</strong><br>From there, fans were taken to a link where they could sign up to win The World's Fastest Can -- a limited-edition, blurry Dr Pepper can signed by Bubba Wallace himself. We sold out within 24 hours."),
    imgs("655be25a7651075f0ee6f30c_LTO_Smoke%204X5.png","65963af22d32d0e5e8e114e2_Artboard2%20Large.jpeg",
         "65963d34feaade98d81f27a0_Artboard1%20Large.jpeg"),
    TEAM_ADAM_CD,
  ]),
]

# Titles as they appear in the list on the Work page (title case)
LIST_NAMES = {
    "dr-pepper-jingle": 'Dr Pepper "Jingle"',
    "fansville-season-9": "Fansville Season 9",
    "canada-dry-dry-time-is-my-time": "Dry Time Is My Time",
    "fansville8": "Fansville Season 8",
    "dr-pepper-social": "Dr Pepper Social",
    "fansville7": "Fansville Season 7",
    "fansville": "Fansville Season 6",
    "motiongraphics": "Motion Graphics",
    "soundsofsucculence": "Sounds of Succulence",
    "creamycoconut": "Creamy Coconut",
    "fanicures": "Fanicures",
    "worldsfastestcan": "World's Fastest Can",
}

# Shown in the List view on the Work page: (client, discipline[, clip])
# The optional third item is a wide clip that plays behind the title on hover,
# e.g. "assets/list/jingle-can.mp4". Without it, the project's grid GIF is used.
META = {
    "dr-pepper-jingle": ("Dr Pepper", "Social / Broadcast", "assets/list/jingle-can.mp4"),
    "fansville-season-9": ("Dr Pepper", "Broadcast", "assets/list/fansville9.mp4"),
    "canada-dry-dry-time-is-my-time": ("Canada Dry", "Broadcast", "assets/list/drytime.mp4"),
    "fansville8": ("Dr Pepper", "Broadcast", "assets/list/fansville8.mp4"),
    "dr-pepper-social": ("Dr Pepper", "Social"),
    "fansville7": ("Dr Pepper", "Broadcast", "assets/list/fansville7.mp4"),
    "fansville": ("Dr Pepper", "Broadcast", "assets/list/fansville6.mp4"),
    "motiongraphics": ("Personal", "3D / Motion", "assets/list/mograph.mp4"),
    "soundsofsucculence": ("Dr Pepper", "Product / Music"),
    "creamycoconut": ("Dr Pepper", "Social"),
    "fanicures": ("Dr Pepper", "Product / Experiential", "assets/list/fanicures.mp4"),
    "worldsfastestcan": ("Dr Pepper", "Experiential / NASCAR"),
}

FOOTER_LINKS = [("Fansville", "fansville"), ("Fanicures", "fanicures"), ("Dr Pepper Social", "dr-pepper-social"),
                ("Fastest Can", "worldsfastestcan"), ("Mograph", "motiongraphics"), ("Canada Dry", "canada-dry-dry-time-is-my-time")]

def page(title, body, root, active, desc="Advertising Art Director based in Los Angeles, California. Comedy, Broadcast, Social."):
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
<body>
<header class="nav">
  <a href="{root}" class="brand">HARRISON BROWNELL</a>
  <nav class="nav-links">{nav("work", "Work", root)}{nav("about", "About", root + "about/")}</nav>
</header>
<main>
{body}
</main>
<footer class="footer">
  <a href="{root}" class="footer-home">Harrisonbrownell.com</a>
</footer>
<script src="{root}site.js" defer></script>
</body>
</html>
"""

def render_block(b):
    k = b[0]
    if k == "text": return f'<div class="copy">{b[1]}</div>'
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
    tiles = []
    for p in PROJECTS:
        tiles.append(f'''  <a class="tile" href="work/{p["slug"]}/">
    <img class="tile-img" src="{CDN}{p["tile_img"]}" alt="{html.escape(p["title"])}" loading="lazy">
    <div class="tile-overlay"><div class="tile-title">{p["tile"]}</div><img class="tile-logo" src="{TILE_LOGO[p["tile_logo"]]}" alt=""></div>
  </a>''')
    rows = []
    for p in PROJECTS:
        client, disc = META.get(p["slug"], ("", ""))[:2]
        name = html.escape(LIST_NAMES.get(p["slug"]) or re.sub(r"<br\s*/?>", " ", p["tile"]).replace("&quot;", '"'), quote=False)
        media = META.get(p["slug"], ("", "", None))[2] if len(META.get(p["slug"], ())) > 2 else None
        src = media or (CDN + p["tile_img"])
        if src.endswith((".mp4", ".webm")):
            layer = f'<video src="{src}" muted loop playsinline preload="auto"></video>'
        else:
            layer = f'<img src="{src}" alt="" loading="lazy">'
        rows.append(f'''  <a class="row" href="work/{p["slug"]}/">
    <span class="row-media">{layer}</span>
    <span class="row-title">{name}</span>
    <span class="row-meta"><span>{client}</span><span>{disc}</span></span>
  </a>''')
    home = '<section class="list">\n' + "\n".join(rows) + "\n</section>"
    write("index.html", page("Harrison Brownell | Art Director", home, "", "work"))

    for p in PROJECTS:
        ko = " knockout" if p["hero"] in ("fansville", "ccoconut", "fastestcan") else ""
        body = f'<article class="project">\n<div class="hero-logo{ko}"><img src="{LOGOS[p["hero"]]}" alt="{html.escape(p["title"])}"></div>\n'
        body += "\n".join(render_block(b) for b in p["blocks"]) + "\n</article>"
        write(f"work/{p['slug']}/index.html", page(p["title"], body, "../../", "work"))

    about = """<section class="about">
  <div class="about-hero">
    <h1>I'm Harrison</h1>
    <p class="copy">- I love raw fish<br>- I can drive stick shift</p>
  </div>
  <div class="about-block">
    <h2>Contact</h2>
    <p class="copy">Email:<br><a href="mailto:harrybrownell@gmail.com?subject=Hey%20Harrison!">Harrybrownell@gmail.com</a></p>
  </div>
  <div class="about-block">
    <h2>Experience</h2>
    <p class="copy">72andSunny - Senior Art Director // 2026-Present<br>Deutsch LA - Senior Art Director // 2025-2026<br>Deutsch LA - Art Director // 2023-2025<br>Deutsch LA - Junior Art Director // 2021-2023<br>BYU Adlab - Student Art Director // 2018-2021</p>
  </div>
  <div class="about-block">
    <h2>Awards &amp; Recognition</h2>
    <p class="copy">Cannes – Social &amp; Creator – <strong>Silver Lion</strong><br>Cannes – Innoviation Use of Creators – Shortlisted<br>Cannes – Influencer &amp; Co-Creation – Shortlisted<br>Cannes – Real Time Response – Shortlisted<br>Cannes – Innovation &amp; Engagement of Community – Shortlisted<br>Cannes – Multiplatform Social Campaign – Shortlisted<br>CLIOS – Use of Influencer / Creator – <strong>Silver Winner</strong><br>Webby's – PR Campaigns / Best Viral PR Campaign – <strong>Jury Winner</strong><br>Webby's – PR Campaigns / Best Viral PR Campaign – <strong>People's Choice Winner</strong><br>Webby's – PR Campaigns / Real Time Response – <strong>Jury Winner</strong><br>Webby's – PR Campaigns / Real Time Response – <strong>People's Choice Winner</strong><br>Webby's – PR Campaigns / Best Creator or Influencer Endorsements – <strong>Jury Winner</strong><br>Webby's – PR Campaigns / Best Creator or Influencer Endorsements – <strong>People's Choice Winner</strong><br>Shorty’s – Real Time Response – <strong>Winner</strong><br>Shorty’s – Use of Viral Content – Silver<br>Andy's – Idea – Shortlisted<br>Andy's – Bravery – Shortlisted<br><br>Featured on AdAge 2024: Pizza Hut: Sorry, Chicago.<br>Featured on Marketing Dive 2024: Dr Pepper Social &amp; Fanicures<br>Featured on Wall Street Journal 2024: Dr Pepper: Fansville &amp; Social<br>Featured on Forbes 2023: Dr Pepper: Fansville<br>Featured in People Magazine 2023: Dr Pepper: Fansville<br>Featured on AdAge 2023: Dr Pepper: Fansville<br>Featured in Sports Illustrated 2023: Dr Pepper: Fansville<br>Featured on EssentiallySports.com 2023: Dr Pepper: World's Fastest Can<br>Featured on Outsider.com 2023: Dr Pepper: The World's Fastest Can<br>Featured on Fansided.com 2023: Dr Pepper: The World's Fastest Can<br><br>2021 One Club for Creativity - Young Ones Portfolio Award<br>2021 One Club ADC Merit - Coca-Cola<br>2021 International Andy's Gold - Coca-Cola<br>2021 CLIO Shortlist - Medela<br>2021 TELLY's Gold - Medela<br>2021 TELLY's Silver - Sound Cloud<br>2021 TELLY’s Bronze - Coca-Cola<br>2021 District ADDYS Silver - Sound Cloud<br>2021 Utah ADDY's Gold - Hidden Valley Ranch<br>2021 Utah ADDY's Silver - Sound Cloud<br>2021 Utah ADDY's Silver - Medela<br>2021 Utah ADDY's Silver - Happy Socks</p>
  </div>
</section>"""
    write("about/index.html", page("Harrison Brownell | About", about, "../", "about"))
    if not PREVIEW:
        # GitHub manages the CNAME file once a custom domain is set in Settings > Pages.
        write(".nojekyll", "")
    else:
        import shutil
        for f in ("style.css", "site.js"):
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
        s = re.sub(r'href="((?:\.\./)*(?:work/[^"/]+/|about/)?)"', lambda m: f'href="{m.group(1)}index.html"', s)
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
