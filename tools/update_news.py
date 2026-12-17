"""Pobiera aktualności (RSS) i ostatnie ogłoszenia z swietybartlomiej.pl do statycznego prototypu.
Użycie: python3 -I update_news.py /ścieżka/do/site
Wynik: site/news.json, site/img/news/<id>.jpg, site/img/ogloszenia/<plik>, site/ogloszenia.json (pole needs_transcription)."""
import sys, os, re, json, io, html, time, zlib, urllib.request, urllib.error, urllib.parse
from email.utils import parsedate_to_datetime
from PIL import Image, ImageOps
SITE = sys.argv[1]
BASE = "https://swietybartlomiej.pl"
UA = {"User-Agent": "Mozilla/5.0 (parafia-prototyp)"}
def get(url, tries=4):
    # swietybartlomiej.pl czasem zrywa połączenie: ponów z rosnącą przerwą
    for n in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            if n == tries - 1 or (isinstance(e, urllib.error.HTTPError) and e.code < 500): raise
            print(f"retry {n + 1}/{tries - 1} {url}: {e}"); time.sleep(10 * 2 ** n)
def save_img(url, path, maxw):
    if os.path.exists(path): return True
    try:
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(get(url)))).convert("RGB")
        im.thumbnail((maxw, maxw * 2)); im.save(path, quality=78, optimize=True, progressive=True); return True
    except Exception as e:
        print("img fail", url, e); return False
def main():
    os.makedirs(f"{SITE}/img/news", exist_ok=True); os.makedirs(f"{SITE}/img/ogloszenia", exist_ok=True)
    items, seen = [], set()
    for start in range(0, 600, 9):
        xml = get(f"{BASE}/index.php?format=feed&type=rss&start={start}").decode("utf-8", "replace")
        found = re.findall(r"<item>(.*?)</item>", xml, re.S)
        if not found: break
        new = 0
        for it in found:
            link = re.search(r"<link>(.*?)</link>", it).group(1).strip()
            if link in seen: continue
            seen.add(link); new += 1
            title = html.unescape(re.search(r"<title>(.*?)</title>", it, re.S).group(1)).strip()
            date = parsedate_to_datetime(re.search(r"<pubDate>(.*?)</pubDate>", it).group(1)).date().isoformat()
            cats = [html.unescape(c) for c in re.findall(r"<category>(.*?)</category>", it) if c not in ("Wyróżnione",)]
            m = re.search(r'<img[^>]+src="([^"]+)"', it)
            m2 = re.search(r"/(\d+)-[^/]*$", link) or re.search(r"id=(\d+)", link)
            aid = m2.group(1) if m2 else str(zlib.crc32(link.encode()) % 10**6 + 10**6)
            img = None
            if m:
                src = html.unescape(m.group(1)); src = src if src.startswith("http") else BASE + "/" + src.lstrip("/")
                if save_img(urllib.parse.quote(src, safe=":/?&=%"), f"{SITE}/img/news/{aid}.jpg", 800): img = f"img/news/{aid}.jpg"
            items.append({"id": int(aid), "title": title, "date": date, "cat": cats[0] if cats else "", "img": img, "url": link})
        if new == 0: break
    items.sort(key=lambda x: (x["date"], x["id"]), reverse=True)
    json.dump(items, open(f"{SITE}/news.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("news:", len(items), "latest:", items[0]["date"], items[0]["title"])
    # ogłoszenia
    page = get(f"{BASE}/index.php/ogloszenia").decode("utf-8", "replace")
    m = re.search(r'<div class="item-page">.*?<img[^>]+src="([^"]+)"', page, re.S)
    op = f"{SITE}/ogloszenia.json"
    cur = json.load(open(op, encoding="utf-8")) if os.path.exists(op) else {}
    if m:
        src = m.group(1); src = src if src.startswith("http") else BASE + "/" + src.lstrip("/")
        name = os.path.basename(src).split("?")[0]
        if cur.get("source") != src:
            im = Image.open(io.BytesIO(get(src))).convert("RGB"); im.save(f"{SITE}/img/ogloszenia/{name}", quality=85)
            cur = {"source": src, "image": f"img/ogloszenia/{name}", "title": "", "date": "", "items": [], "needs_transcription": True}
            json.dump(cur, open(op, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("NEW ogłoszenia image:", name, "-> transcribe it into ogloszenia.json")
        else:
            print("ogłoszenia unchanged:", name)

try:
    main()
except Exception as e:
    # strona parafii niedostępna: zostaw dotychczasowe dane i opublikuj stronę bez zmian
    print(f"::warning::Nie udało się pobrać danych z {BASE}: {e!r}. Zostawiam dotychczasowe news.json i ogloszenia.json.")
