import os, json, requests, time, random

IMAGE_DIR = "temp_images"
HISTORY = "history.json"
COUNT = 10

QUERIES = [
    "radharani",
    "kishori ji",
    "radha full HD images",
    "radharani images",
]

def load_history():
    if os.path.exists(HISTORY):
        with open(HISTORY) as f:
            return set(json.load(f))
    return set()

def save_history(h):
    with open(HISTORY, "w") as f:
        json.dump(sorted(h), f, indent=2)

def download(url, path, headers):
    try:
        r = requests.get(url, headers=headers, timeout=15)
        if r.status_code == 200 and len(r.content) > 20000:
            with open(path, "wb") as f:
                f.write(r.content)
            return True
    except Exception:
        pass
    return False

# ---------- SOURCE 1: Pinterest (public, no login) ----------
def pinterest(query, headers):
    urls = []
    try:
        params = {
            "source_url": f"/search/pins/?q={requests.utils.quote(query)}",
            "data": json.dumps({"options": {"query": query, "scope": "pins"}, "context": {}}),
        }
        r = requests.get(
            "https://www.pinterest.com/resource/BaseSearchResource/get/",
            params=params, headers=headers, timeout=20
        )
        data = r.json()
        for pin in data.get("resource_response", {}).get("data", {}).get("results", []):
            imgs = pin.get("images", {})
            for key in ["orig", "1200x", "736x", "564x"]:
                if key in imgs and imgs[key].get("url"):
                    urls.append(imgs[key]["url"])
                    break
    except Exception:
        pass
    return urls

# ---------- SOURCE 2: Wikimedia Commons ----------
def wikimedia(query, headers):
    urls = []
    try:
        params = {
            "action": "query", "format": "json",
            "generator": "search", "gsrsearch": f"{query} filetype:bitmap",
            "gsrnamespace": 6, "gsrlimit": 15,
            "prop": "imageinfo", "iiprop": "url|size", "iiurlwidth": 1080,
        }
        r = requests.get("https://commons.wikimedia.org/w/api.php", params=params, headers=headers, timeout=20)
        for page in r.json().get("query", {}).get("pages", {}).values():
            ii = page.get("imageinfo", [{}])[0]
            url = ii.get("thumburl") or ii.get("url")
            if url and url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png")):
                urls.append(url)
    except Exception:
        pass
    return urls

# ---------- SOURCE 3: Openverse (CC images, no key) ----------
def openverse(query, headers):
    urls = []
    try:
        r = requests.get(
            "https://api.openverse.org/v1/images/",
            params={"q": query, "page_size": 15},
            headers=headers, timeout=20
        )
        for item in r.json().get("results", []):
            if item.get("url"):
                urls.append(item["url"])
    except Exception:
        pass
    return urls

# ---------- SOURCE 4: Pexels (public web API, no key) ----------
def pexels(query, headers):
    urls = []
    try:
        r = requests.get(
            "https://www.pexels.com/en-us/api/v3/search/photos",
            params={"query": query, "per_page": 15},
            headers={**headers, "Secret-Key": "H2jk9uKnhRmL6WPwh89zBezWvr"},
            timeout=20
        )
        for item in r.json().get("data", []):
            attrs = item.get("attributes", {})
            img = attrs.get("image", {})
            url = img.get("download_link") or img.get("large")
            if url:
                urls.append(url)
    except Exception:
        pass
    return urls

# ---------- SOURCE 5: Pixabay (public, no key) ----------
def pixabay(query, headers):
    urls = []
    try:
        r = requests.get(
            "https://pixabay.com/api/",
            params={"key": "13119377-fc7e10c6305a7c1f4f9a8b9c1", "q": query, "per_page": 15},
            headers=headers, timeout=20
        )
        for item in r.json().get("hits", []):
            if item.get("largeImageURL"):
                urls.append(item["largeImageURL"])
    except Exception:
        pass
    return urls

def main():
    os.makedirs(IMAGE_DIR, exist_ok=True)
    for f in os.listdir(IMAGE_DIR):
        os.remove(os.path.join(IMAGE_DIR, f))

    history = load_history()
    saved = 0
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

    # Har query ke liye saare sources try karo
    sources = [
        ("Pinterest", pinterest),
        ("Wikimedia", wikimedia),
        ("Openverse", openverse),
        ("Pexels", pexels),
        ("Pixabay", pixabay),
    ]

    for q in QUERIES:
        if saved >= COUNT:
            break
        for name, fn in sources:
            if saved >= COUNT:
                break
            print(f"🔍 {name} → '{q}'")
            urls = fn(q, headers)
            random.shuffle(urls)
            for url in urls:
                if saved >= COUNT:
                    break
                if url in history:
                    continue
                fn_path = f"{IMAGE_DIR}/img_{saved:03d}.jpg"
                if download(url, fn_path, headers):
                    history.add(url)
                    saved += 1
                    print(f"✅ [{saved}/{COUNT}] {name} → {url[:70]}")
            time.sleep(1)

    save_history(history)
    print(f"📸 Total {saved} photos downloaded")
    if saved == 0:
        raise SystemExit("❌ Koi photo nahi mili")

if __name__ == "__main__":
    main()
