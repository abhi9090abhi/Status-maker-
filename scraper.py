import os, json, requests, time
from bs4 import BeautifulSoup

IMAGE_DIR = "temp_images"
HISTORY = "history.json"
COUNT = 10
QUERIES = ["radha rani hd wallpaper", "radha krishna love hd", "radha rani beautiful"]

def load_history():
    if os.path.exists(HISTORY):
        with open(HISTORY) as f:
            return set(json.load(f))
    return set()

def save_history(h):
    with open(HISTORY, "w") as f:
        json.dump(sorted(h), f, indent=2)

def main():
    os.makedirs(IMAGE_DIR, exist_ok=True)
    for f in os.listdir(IMAGE_DIR):
        os.remove(os.path.join(IMAGE_DIR, f))

    history = load_history()
    saved = 0
    headers = {"User-Agent": "Mozilla/5.0"}

    for q in QUERIES:
        if saved >= COUNT:
            break
        try:
            r = requests.get(
                f"https://www.bing.com/images/search?q={requests.utils.quote(q)}",
                headers=headers, timeout=20
            )
            soup = BeautifulSoup(r.text, "html.parser")
            for a in soup.select("a.iusc"):
                if saved >= COUNT:
                    break
                try:
                    meta = json.loads(a.get("m", "{}"))
                    url = meta.get("murl")
                    if not url or url in history:
                        continue
                    if not url.lower().split("?")[0].endswith((".jpg", ".jpeg", ".png", ".webp")):
                        continue
                    img = requests.get(url, headers=headers, timeout=15)
                    if img.status_code != 200 or len(img.content) < 30000:
                        continue
                    ext = url.split(".")[-1].split("?")[0].lower()
                    if ext not in ("jpg", "jpeg", "png", "webp"):
                        ext = "jpg"
                    fn = f"{IMAGE_DIR}/img_{saved:03d}.{ext}"
                    with open(fn, "wb") as f:
                        f.write(img.content)
                    history.add(url)
                    saved += 1
                    print(f"✅ [{saved}/{COUNT}] {url[:70]}")
                except Exception:
                    continue
        except Exception as e:
            print(f"⚠️ {q}: {e}")
        time.sleep(2)

    save_history(history)
    print(f"📸 {saved} photos downloaded")
    if saved == 0:
        raise SystemExit("❌ Koi photo nahi mili")

if __name__ == "__main__":
    main()
