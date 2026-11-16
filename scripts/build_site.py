#!/usr/bin/env python3
"""Build the 六叔 static site (landing + per-draw results pages + sitemap +
robots + PWA manifest/icons + OG image) from site/data/draws.json.
Run from repo root:  python3 scripts/build_site.py
Site URL override:   LIUSHU_SITE_URL=https://example.com python3 scripts/build_site.py
"""
import json, os, sys
from datetime import date
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
BASE = os.environ.get("LIUSHU_SITE_URL", "https://liushu.netlify.app").rstrip("/")
APPS_ENABLED = [a.strip() for a in os.environ.get("LIUSHU_APPS", "math,xuanxue,astro").split(",") if a.strip()]
APP_NAV = {"math": '<a href="/app/liu-shu/">數學模型版</a>', "xuanxue": '<a href="/app/xuanxue/">玄學版</a>', "astro": '<a href="/app/astro/">星相版</a>'}
APP_CARD = {
 "xuanxue": '<div class="app xuan"><h3>六叔（玄學版）</h3><p>數學模型之上加入玄學推算：干支排盤、財神方位、生肖五行號碼、八字、梅花易數、奇門遁甲。</p><a href="/app/xuanxue/">開啟</a></div>\n',
 "astro": '<div class="app astro"><h3>六叔（星相版）</h3><p>再加星相層：西洋占星星盤與印度吠陀星盤、星宿、大運時間軸與星相推介池。</p><a href="/app/astro/">開啟</a></div>\n',
}
WEEKDAY = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

RED = {1,2,7,8,12,13,18,19,23,24,29,30,34,35,40,45,46}
BLUE = {3,4,9,10,14,15,20,25,26,31,36,37,41,42,47,48}
def ball_color(n): return "red" if n in RED else ("blue" if n in BLUE else "green")

def ball(n, special=False):
    cls = "ball " + ball_color(n) + (" special" if special else "")
    return f'<span class="{cls}">{n}</span>'

def balls_html(d):
    return "".join(ball(n) for n in d["numbers"]) + '<span class="plus">+</span>' + ball(d["special"], True)

def money(v):
    return f"${v:,}" if v else "—"

def dstr(ds):
    y, m, dd = (int(x) for x in ds.split("-"))
    return f"{y}年{m}月{dd}日（{WEEKDAY[date(y, m, dd).weekday()]}）"

CSS = """
:root{--felt:#0b3d2e;--felt-deep:#06231a;--gold:#c9a227;--gold-soft:#e8cf7a;--paper:#f7f3e8;--ink:#1d2420;--mut:#5c665f}
*{box-sizing:border-box}body{margin:0;font-family:"Noto Sans TC","PingFang HK","Microsoft JhengHei",sans-serif;background:var(--paper);color:var(--ink);line-height:1.65}
a{color:#0b5cad}header{background:linear-gradient(160deg,var(--felt) 0%,var(--felt-deep) 100%);color:#fff;padding:28px 18px 22px;text-align:center}
header .brand{font-size:40px;font-weight:800;letter-spacing:.14em;color:var(--gold-soft)}
header .tag{opacity:.92;margin-top:4px}
nav.top{background:var(--felt-deep);text-align:center;padding:9px 6px}
nav.top a{color:var(--gold-soft);text-decoration:none;margin:0 10px;font-size:15px}
main{max-width:880px;margin:0 auto;padding:20px 16px 40px}
.card{background:#fff;border:1px solid #e3dcc4;border-radius:14px;padding:18px;margin:16px 0;box-shadow:0 1px 4px rgba(6,35,26,.06)}
.card h2{margin:0 0 8px;font-size:21px;color:var(--felt)}
.balls{display:flex;align-items:center;gap:7px;flex-wrap:wrap;margin:10px 0}
.ball{display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;color:#fff;font-weight:700;font-size:17px}
.ball.red{background:#c62f3b}.ball.blue{background:#2057a8}.ball.green{background:#1e9e5a}
.ball.special{box-shadow:0 0 0 3px var(--gold)}
.plus{font-weight:700;color:var(--mut)}
.apps{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.app{border-radius:14px;padding:18px;color:#fff}
.app h3{margin:0 0 6px;font-size:19px}.app p{margin:0 0 12px;opacity:.94;font-size:14.5px}
.app a{display:inline-block;background:rgba(255,255,255,.14);border:1px solid var(--gold);color:var(--gold-soft);padding:7px 16px;border-radius:999px;text-decoration:none;font-weight:600}
.app.math{background:linear-gradient(160deg,#0b3d2e,#06231a)}.app.xuan{background:linear-gradient(160deg,#0d2c52,#040d1d)}.app.astro{background:linear-gradient(160deg,#2b1650,#150830)}
table{border-collapse:collapse;width:100%;font-size:15px}th,td{padding:7px 8px;border-bottom:1px solid #eee5cb;text-align:left}
footer{background:var(--felt-deep);color:#cfd8d2;padding:22px 18px;font-size:13.5px}
footer .wrap{max-width:880px;margin:0 auto}footer b{color:var(--gold-soft)}
.meta{color:var(--mut);font-size:14px}.pager{display:flex;justify-content:space-between;margin-top:14px}
.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:8px 18px}
"""

def head(title, desc, path, extra=""):
    url = BASE + path
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-HK">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="六叔">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/icon-192.png">
<link rel="apple-touch-icon" href="/icon-192.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#0b3d2e">
<style>{CSS}</style>
{extra}</head>"""

HEADER = """<header><div class="brand">六叔</div><div class="tag">六合彩統計分析工具 — 歷史攪珠結果、冷熱號碼、走勢與預算規劃</div></header>
<nav class="top"><a href="/">首頁</a><a href="/results/">攪珠結果</a><a href="/app/liu-shu/">數學模型版</a><a href="/app/xuanxue/">玄學版</a><a href="/app/astro/">星相版</a></nav>"""

for _k, _frag in APP_NAV.items():
    if _k not in APPS_ENABLED:
        HEADER = HEADER.replace(_frag, "")

FOOTER = """<footer><div class="wrap">
<p><b>免責聲明：</b>六叔為獨立第三方統計分析工具，與香港賽馬會（HKJC）絕無任何官方合作、附屬、授權或業務關聯。本站所有統計、分析及推算僅供資訊及娛樂參考，不構成投注建議、號碼預測或任何中獎保證；所有開獎號碼及派彩一律以香港賽馬會官方公佈為準。本站不提供投注服務：不售賣彩票、不接受投注、不代客投注。僅供年滿 18 歲人士使用。賭博切忌沉迷，請量力而為；平和基金戒賭熱線：1834 633。</p>
<p>數據來源：東網查績王公開資料及馬會官方公佈，經逐期交叉核對。</p>
</div></footer>"""

def page(title, desc, path, body, extra=""):
    return head(title, desc, path, extra) + "<body>" + HEADER + "<main>" + body + "</main>" + FOOTER + "</body></html>"

def main():
    data = json.load(open(os.path.join(SITE, "data", "draws.json"), encoding="utf-8"))
    draws = data["draws"]; meta = data["meta"]
    nxt = json.load(open(os.path.join(SITE, "data", "next_draw.json"), encoding="utf-8"))
    latest = draws[-1]
    freq = Counter()
    for d in draws: freq.update(d["numbers"])
    hot = [n for n, _ in freq.most_common(5)]
    cold = [n for n, _ in sorted(freq.items(), key=lambda kv: kv[1])[:5]]

    os.makedirs(os.path.join(SITE, "results"), exist_ok=True)
    urls = ["/", "/results/"]

    # ---- per-draw pages ----
    for i, d in enumerate(draws):
        slug = d["id"].replace("/", "-")
        path = f"/results/{slug}.html"; urls.append(path)
        nums_txt = "、".join(str(n) for n in d["numbers"])
        title = f"第{d['id']}期六合彩攪珠結果 — 六叔"
        desc = f"第{d['id']}期六合彩攪珠結果：{nums_txt}，特別號碼{d['special']}。攪珠日期：{dstr(d['date'])}。六叔提供全期歷史結果與統計分析。"
        prize = ""
        if d["firstPrize"]:
            prize = f"<tr><th>頭獎每注派彩</th><td>{money(d['firstPrize'])}（中獎注數 {d['winUnit']} 注）</td></tr>"
        elif d["winUnit"] in ("0", ""):
            prize = "<tr><th>頭獎</th><td>無人中獎</td></tr>"
        sb = f"<tr><th>金多寶</th><td>{d['snowball']}</td></tr>" if d["snowball"] else ""
        prev_link = f'<a href="/results/{draws[i-1]["id"].replace("/","-")}.html">← 上一期 {draws[i-1]["id"]}</a>' if i > 0 else "<span></span>"
        next_link = f'<a href="/results/{draws[i+1]["id"].replace("/","-")}.html">下一期 {draws[i+1]["id"]} →</a>' if i < len(draws) - 1 else "<span></span>"
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": title, "datePublished": d["date"], "description": desc}
        body = f"""<div class="card"><h2>第 {d['id']} 期攪珠結果</h2>
<div class="meta">攪珠日期：{dstr(d['date'])}</div>
<div class="balls">{balls_html(d)}</div>
<table><tr><th>正碼</th><td>{nums_txt}</td></tr><tr><th>特別號碼</th><td>{d['special']}</td></tr>{prize}{sb}</table>
<div class="pager">{prev_link}{next_link}</div></div>
<div class="card"><h2>六合彩統計分析</h2><p>想睇冷熱號碼、走勢圖、ACSM 評分同預算規劃？開啟<a href="/app/liu-shu/">六叔（數學模型版）</a>，{meta['count']} 期歷史數據即時分析。</p></div>"""
        html = page(title, desc, path, body, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
        open(os.path.join(SITE, "results", f"{slug}.html"), "w", encoding="utf-8").write(html)

    # ---- results archive ----
    by_year = {}
    for d in reversed(draws): by_year.setdefault(d["date"][:4], []).append(d)
    arch = '<div class="card"><h2>攪珠結果存檔</h2><p class="meta">共 ' + str(meta["count"]) + f" 期：{meta['earliest']}（{meta['earliest_date']}）至 {meta['latest']}（{meta['latest_date']}），號碼以馬會官方公佈為準。</p>"
    for y in sorted(by_year, reverse=True):
        arch += f"<h3>{y} 年</h3><p>" + " ".join(f'<a href="/results/{d["id"].replace("/","-")}.html">{d["id"]}</a>' for d in by_year[y]) + "</p>"
    arch += "</div>"
    open(os.path.join(SITE, "results", "index.html"), "w", encoding="utf-8").write(
        page("六合彩攪珠結果存檔 — 六叔", f"六叔六合彩攪珠結果存檔：共{meta['count']}期歷史結果（{meta['earliest']}至{meta['latest']}），逐期號碼、特別號碼及頭獎派彩。", "/results/", arch))

    # ---- landing ----
    ld = {"@context": "https://schema.org", "@type": "WebApplication", "name": "六叔 — 六合彩統計分析",
          "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web, Android",
          "description": "六合彩歷史統計、冷熱號碼、走勢圖、ACSM 評分與預算規劃工具。", "inLanguage": "zh-Hant-HK"}
    body = f"""<div class="card"><h2>最新一期攪珠結果：第 {latest['id']} 期</h2>
<div class="meta">攪珠日期：{dstr(latest['date'])}</div>
<div class="balls">{balls_html(latest)}</div>
<p class="meta">頭獎：{'無人中獎' if not latest['firstPrize'] else money(latest['firstPrize']) + '（' + latest['winUnit'] + ' 注中）'}　·　<a href="/results/{latest['id'].replace('/','-')}.html">本期詳情</a>　·　<a href="/results/">全部 {meta['count']} 期結果存檔</a></p></div>
<div class="card"><h2>下期攪珠預告：第 {nxt['draw_no']} 期</h2>
<div class="kv"><div>攪珠日期：<b>{dstr(nxt['date'])}</b></div><div>截止投注：<b>晚上 9:15</b></div><div>估計頭獎基金：<b>{money(nxt['est_first_prize'])}</b></div><div>金多寶：<b>{nxt['snowball_name'] or '—'}</b></div></div></div>
<div class="card"><h2>開啟六叔 App</h2><div class="apps">
<div class="app math"><h3>六叔（數學模型版）</h3><p>歷史統計、冷熱號碼、走勢圖、ACSM 評分引擎、預算規劃、自選號碼對獎、幸運投注站。</p><p class="meta">目前版本：v1.3</p><a href="/app/liu-shu/">開啟</a></div>
<div class="app xuan"><h3>六叔（玄學版）</h3><p>數學模型之上加入玄學推算：干支排盤、財神方位、生肖五行號碼、八字、梅花易數、奇門遁甲。</p><a href="/app/xuanxue/">開啟</a></div>
<div class="app astro"><h3>六叔（星相版）</h3><p>再加星相層：西洋占星星盤與印度吠陀星盤、星宿、大運時間軸與星相推介池。</p><a href="/app/astro/">開啟</a></div>
</div><p class="meta">三個版本均可免費使用，支援繁體中文、簡體中文及 English；Android 用戶可於 GitHub Releases 下載安裝檔。</p></div>
<div class="card"><h2>全期冷熱號碼速覽</h2>
<p>最熱門五個號碼（{meta['count']} 期正碼攪出次數）：</p><div class="balls">{''.join(ball(n) for n in hot)}</div>
<p class="meta">{'、'.join(f'{n} 號（{freq[n]} 次）' for n in hot)}</p>
<p>最冷門五個號碼：</p><div class="balls">{''.join(ball(n) for n in cold)}</div>
<p class="meta">{'、'.join(f'{n} 號（{freq[n]} 次）' for n in cold)}。統計僅供參考，每期攪珠均為獨立隨機事件。</p></div>"""
    landing = page("六叔 — 六合彩統計分析｜攪珠結果、冷熱號碼、走勢", f"六叔六合彩統計分析工具：{meta['count']}期攪珠結果存檔、冷熱號碼、走勢圖、ACSM評分、預算規劃，另有玄學版與星相版。最新一期第{latest['id']}期結果即時睇。", "/", body,
             f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>')
    for _k, _frag in APP_CARD.items():
        if _k not in APPS_ENABLED:
            landing = landing.replace(_frag, "")
    if "xuanxue" not in APPS_ENABLED and "astro" not in APPS_ENABLED:
        landing = landing.replace("三個版本均可免費使用", "數學模型版可免費使用")
        landing = landing.replace("，另有玄學版與星相版", "")
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(landing)

    # ---- sitemap / robots / manifest ----
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"<url><loc>{BASE}{u}</loc></url>")
    sm.append("</urlset>")
    open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))
    open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    manifest = {"name": "六叔 — 六合彩統計分析", "short_name": "六叔", "start_url": "/", "display": "standalone",
                "background_color": "#06231a", "theme_color": "#0b3d2e", "lang": "zh-Hant-HK",
                "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                          {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]}
    json.dump(manifest, open(os.path.join(SITE, "manifest.webmanifest"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"built: {len(urls)} sitemap urls, latest {latest['id']}, hot {hot}, cold {cold}")

if __name__ == "__main__":
    main()
