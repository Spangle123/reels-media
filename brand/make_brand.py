#!/usr/bin/env python3
"""Renders every brand asset from HTML/SVG with headless Chrome (Playwright). Re-run after any brand change.
Usage: python3 make_brand.py [outdir]   -> logo, profile picture, wordmark, reel covers, highlight covers, previews.
Brand: ink #0B0B0D, gold #FFC83D, loss red #FF3B3B, paper #F4F1EA. Type: Anton (display), Poppins 800 (text).
"""
import json, os, sys
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)
INK, GOLD, RED, PAPER = "#0B0B0D", "#FFC83D", "#FF3B3B", "#F4F1EA"

# The mark: a gold coin, cut by a red falling arrow. "A fortune, falling."
COIN = f"""<svg viewBox="0 0 200 200" xmlns="http://www.w3.org/2000/svg">
<circle cx="100" cy="100" r="86" fill="{GOLD}"/>
<circle cx="100" cy="100" r="70" fill="none" stroke="{INK}" stroke-opacity=".18" stroke-width="5"/>
<text x="100" y="128" text-anchor="middle" font-family="Anton" font-size="92" fill="{INK}">$</text>
<path d="M18 52 L78 96 L104 76 L170 140" fill="none" stroke="{INK}" stroke-width="26" stroke-linejoin="miter" stroke-linecap="butt"/>
<path d="M18 52 L78 96 L104 76 L170 140" fill="none" stroke="{RED}" stroke-width="15" stroke-linejoin="miter" stroke-linecap="butt"/>
<path d="M150 150 L184 154 L178 120 Z" fill="{RED}" stroke="{INK}" stroke-width="5" stroke-linejoin="miter"/>
</svg>"""

BASE = f"""<style>*{{margin:0;padding:0;box-sizing:border-box}}body{{background:{INK};font-family:Poppins,sans-serif;color:{PAPER}}}
.anton{{font-family:Anton,sans-serif;letter-spacing:.01em}}</style>"""


def shot(page, html, w, h, name):
    page.set_viewport_size({"width": w, "height": h})
    page.set_content(f"<!doctype html><html><head><meta charset=utf-8>{BASE}</head><body style='width:{w}px;height:{h}px;overflow:hidden'>{html}</body></html>")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(150)
    p = os.path.join(OUT, name); page.screenshot(path=p, type="png" if name.endswith("png") else "jpeg", **({} if name.endswith("png") else {"quality": 92}))
    print(p)


EPISODES = [
    {"n": 1, "slug": "01_blockbuster_netflix", "accent": "#E50914", "icon": "📼", "kicker": "THEY SAID NO TO", "title": "NETFLIX", "sub": "for $50 million"},
    {"n": 2, "slug": "02_kodak_digital_camera", "accent": "#FFB800", "icon": "📸", "kicker": "KODAK INVENTED THE DIGITAL CAMERA", "title": "THEN WENT\nBANKRUPT", "sub": "1975 → 2012"},
    {"n": 3, "slug": "03_microsoft_dos_deal", "accent": "#2BA8FF", "icon": "💾", "kicker": "THE $75,000 DEAL", "title": "THAT BUILT\nMICROSOFT", "sub": "Gates sold what he didn't own yet"},
    {"n": 4, "slug": "04_excite_google", "accent": "#34A853", "icon": "🔍", "kicker": "THEY SAID NO TO", "title": "GOOGLE\nFOR $750K", "sub": "Excite, 1999"},
    {"n": 5, "slug": "05_ron_wayne_apple", "accent": "#FFC83D", "icon": "🍎", "kicker": "HE SOLD 10% OF APPLE", "title": "FOR $800", "sub": "Ron Wayne, 1976"},
    {"n": 6, "slug": "06_yahoo_microsoft", "accent": "#7B2FFF", "icon": "💰", "kicker": "WOULD YOU SAY NO TO", "title": "$44.6\nBILLION?", "sub": "Yahoo did. 2008"},
    {"n": 7, "slug": "08_whatif_dollar_per_second", "accent": "#2EBD59", "icon": "⏱️", "kicker": "WHAT IF YOU EARNED", "title": "$1 EVERY\nSECOND?", "sub": "the billion-dollar math"},
    {"n": 8, "slug": "09_whatif_print_money", "accent": "#7E57C2", "icon": "🖨️", "kicker": "WHAT IF A COUNTRY", "title": "PRINTED\nMONEY?", "sub": "Zimbabwe tried it. 2008"},
    {"n": 9, "slug": "10_whatif_million_a_day", "accent": "#FFC83D", "icon": "💸", "kicker": "WHAT IF YOU SPENT $1M/DAY", "title": "SINCE\nYEAR 1?", "sub": "still not a trillion"},
    {"n": 10, "slug": "11_whatif_skip_coffee", "accent": "#2EBD59", "icon": "☕", "kicker": "WHAT IF YOU SKIPPED", "title": "YOUR $5\nCOFFEE?", "sub": "for 40 years"},
    {"n": 11, "slug": "12_whatif_penny_doubled", "accent": "#FF9F1C", "icon": "🪙", "kicker": "$1 MILLION TODAY OR", "title": "A PENNY\nDOUBLED?", "sub": "every day for 30 days"},
    {"n": 12, "slug": "13_whatif_trillion_stack", "accent": "#00BFA5", "icon": "🚀", "kicker": "WHAT IF YOU STACKED", "title": "$1 TRILLION\nIN CASH?", "sub": "in $100 bills"},
    {"n": 13, "slug": "14_whatif_100k_bill", "accent": "#FF7043", "icon": "💵", "kicker": "AMERICA PRINTED A", "title": "$100,000\nBILL", "sub": "and you can't own it"},
    {"n": 14, "slug": "15_whatif_debt_chain", "accent": "#42A5F5", "icon": "☀️", "kicker": "WHAT IF THE U.S. DEBT", "title": "WAS ONE\nLONG CHAIN?", "sub": "in $1 bills, end to end"},
    {"n": 15, "slug": "16_kinetic_last_penny", "accent": "#EF6C00", "icon": "🪙", "kicker": "AMERICA LOST MONEY ON", "title": "EVERY\nPENNY", "sub": "so it made the last one"},
    {"n": 16, "slug": "17_kinetic_bill_cost", "accent": "#00897B", "icon": "💵", "kicker": "A $100 BILL COSTS", "title": "11 CENTS", "sub": "to print"},
    {"n": 17, "slug": "18_deal_car_year", "accent": "#FFC83D", "icon": "🚗", "kicker": "WOULD YOU TAKE $1,000,000", "title": "TO LIVE IN\nYOUR CAR?", "sub": "for a whole year"},
    {"n": 18, "slug": "19_deal_50k_or_weekly", "accent": "#2EBD59", "icon": "💰", "kicker": "WHICH WOULD YOU PICK?", "title": "$50K NOW\nOR $1K/WEEK", "sub": "for a year"},
    {"n": 19, "slug": "20_deal3_friend_2m", "accent": "#FF7043", "icon": "🤝", "kicker": "DEAL #3", "title": "YOU GET $500K\nTHEY GET $2M", "sub": "or nobody gets anything"},
    {"n": 20, "slug": "21_deal4_10k_month_or_2m", "accent": "#2EBD59", "icon": "💰", "kicker": "DEAL #4", "title": "$10K/MONTH\nOR $2M NOW?", "sub": "for life"},
    {"n": 21, "slug": "22_deal5_friend_never_talk", "accent": "#AB47BC", "icon": "📵", "kicker": "DEAL #5", "title": "YOUR BEST FRIEND\nGETS $1M", "sub": "but you never talk again"},
    {"n": 22, "slug": "23_deal6_search_history", "accent": "#FFC83D", "icon": "📱", "kicker": "DEAL #6", "title": "$250K FOR YOUR\nSEARCH HISTORY", "sub": "your friends see all of it"},
    {"n": 23, "slug": "24_deal7_mansion_night", "accent": "#E53935", "icon": "🏚️", "kicker": "DEAL #7", "title": "$2 BILLION\nFOR ONE NIGHT", "sub": "alone in his mansion"},
    {"n": 24, "slug": "25_deal8_button_stranger", "accent": "#FFC83D", "icon": "🔴", "kicker": "DEAL #8", "title": "PRESS FOR\n$1 MILLION?", "sub": "a stranger loses $1M"},
    {"n": 25, "slug": "26_deal9_island_bring_friend", "accent": "#00BFA5", "icon": "🏝️", "kicker": "DEAL #9", "title": "$10M FOR 30\nDAYS ON AN ISLAND", "sub": "bring one friend"},
    {"n": 26, "slug": "27_deal10_switch_lives", "accent": "#7E57C2", "icon": "🔁", "kicker": "DEAL #10", "title": "$100M TO SWITCH\nLIVES FOREVER", "sub": "with your best friend"},
    {"n": 27, "slug": "28_deal11_both_say_yes", "accent": "#FF7043", "icon": "🤝", "kicker": "DEAL #11", "title": "$1M EACH\nIF YOU BOTH SAY YES", "sub": "you and your best friend"},
    {"n": 28, "slug": "29_deal12_1m_or_1k_day", "accent": "#2EBD59", "icon": "💰", "kicker": "DEAL #12", "title": "$1M NOW OR\n$1K A DAY?", "sub": "for 3 years"},
    {"n": 29, "slug": "30_deal13_christmas_10k_or_1k_life", "accent": "#E53935", "icon": "🎁", "kicker": "DEAL #13", "title": "$10K NOW OR\n$1K EVERY XMAS?", "sub": "for the rest of your life"},
    {"n": 30, "slug": "31_deal14_santa_5k_or_20_day", "accent": "#2E7D32", "icon": "🎅", "kicker": "DEAL #14", "title": "$5K TODAY OR\n$20 A DAY?", "sub": "all next year"},
    {"n": 31, "slug": "32_deal15_30k_or_100_day", "accent": "#C2185B", "icon": "📅", "kicker": "DEAL #15", "title": "$30K TODAY OR\n$100 A DAY?", "sub": "for 1 year"},
    {"n": 32, "slug": "33_deal16_50k_or_100_week", "accent": "#EF6C00", "icon": "💰", "kicker": "DEAL #16", "title": "$50K NOW OR\n$100 A WEEK?", "sub": "for 5 years"},
]


def cover(e):
    # 1080x1920; everything that matters sits in the central 3:4 grid crop (y 240..1680)
    lines = e["title"].split("\n"); big = 230 if max(len(l) for l in lines) <= 8 else 170
    title = "<br>".join(lines)
    return f"""<div style="position:relative;width:1080px;height:1920px;background:radial-gradient(120% 70% at 50% 45%, {e['accent']}55, {INK} 70%)">
<div style="position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(255,255,255,.025) 0 2px,transparent 2px 4px)"></div>
<div style="position:absolute;top:300px;left:0;right:0;text-align:center">
  <div style="display:inline-flex;align-items:center;gap:18px;background:{GOLD};color:{INK};padding:12px 28px 12px 16px;border-radius:999px;font-weight:800;font-size:40px">
    <span style="width:56px;height:56px;display:inline-block">{COIN}</span>BILLION-DOLLAR MISTAKES · #{e['n']:03d}</div>
</div>
<div style="position:absolute;top:520px;left:0;right:0;text-align:center;font-family:'Noto Color Emoji';font-size:210px;filter:drop-shadow(0 20px 40px rgba(0,0,0,.6))">{e['icon']}</div>
<div style="position:absolute;top:820px;left:80px;right:80px;text-align:center">
  <div style="font-weight:800;font-size:58px;color:{PAPER};letter-spacing:.02em">{e['kicker']}</div>
  <div class="anton" style="font-size:{big}px;line-height:.98;color:{PAPER};text-shadow:0 8px 0 {INK}, 0 0 60px rgba(0,0,0,.6)">{title}</div>
  <div style="font-weight:700;font-size:50px;color:#cfcfd4;margin-top:22px">{e['sub']}</div>
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:16px;background:{e['accent']}"></div>
</div>"""


HIGHLIGHTS = [("START HERE", "▶"), ("BLUNDERS", "📉"), ("GENIUS MOVES", "🧠"), ("FREE PLAYBOOK", "📘")]


def highlight(label, icon):
    em = "Noto Color Emoji" if icon != "▶" else "Anton"
    col = GOLD if icon == "▶" else PAPER
    return f"""<div style="width:1080px;height:1920px;background:{INK};display:flex;align-items:center;justify-content:center">
<div style="width:760px;height:760px;border-radius:50%;background:{INK};border:22px solid {GOLD};display:flex;flex-direction:column;align-items:center;justify-content:center">
<div style="font-family:'{em}';font-size:300px;line-height:1;color:{col}">{icon}</div></div></div>"""


with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    pg = b.new_page(device_scale_factor=1)
    # logo mark (transparent)
    pg.set_viewport_size({"width": 1024, "height": 1024})
    pg.set_content(f"<!doctype html><html><head>{BASE}</head><body style='background:transparent;width:1024px;height:1024px'>{COIN.replace('<svg ', '<svg width=1024 height=1024 ')}</body></html>")
    pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
    pg.screenshot(path=os.path.join(OUT, "logo_mark.png"), omit_background=True); print(os.path.join(OUT, "logo_mark.png"))
    # profile picture: mark on ink, sized for the circle crop
    shot(pg, f"<div style='width:1080px;height:1080px;display:flex;align-items:center;justify-content:center'><div style='width:960px;height:960px'>{COIN}</div></div>", 1080, 1080, "profile_picture.png")
    # wordmark
    shot(pg, f"""<div style="width:2000px;height:600px;display:flex;align-items:center;gap:56px;padding:0 100px">
<div style="width:420px;height:420px;flex:none">{COIN}</div>
<div><div style="font-weight:800;font-size:72px;color:{GOLD};letter-spacing:.14em">BILLION-DOLLAR</div>
<div class="anton" style="font-size:250px;line-height:.9;color:{PAPER}">MISTAKES</div></div></div>""", 2000, 600, "wordmark.png")
    for e in EPISODES:
        shot(pg, cover(e), 1080, 1920, f"cover_{e['slug']}.jpg")
    for label, icon in HIGHLIGHTS:
        shot(pg, highlight(label, icon), 1080, 1920, f"highlight_{label.lower().replace(' ', '_')}.jpg")
    b.close()
json.dump({"ink": INK, "gold": GOLD, "red": RED, "paper": PAPER, "display": "Anton", "text": "Poppins 800"},
          open(os.path.join(OUT, "tokens.json"), "w"), indent=1)
