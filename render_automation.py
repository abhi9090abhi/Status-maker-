import asyncio, os, glob, sys, random
from playwright.async_api import async_playwright

HTML = os.path.abspath("Reel_Status-Maker.html")
IMG_DIR = "temp_images"
OUT_DIR = "output_videos"

# 🔒 LOCKED TEMPLATE — baad mein yahi edit karna
TEMPLATE = {
    "preset": "random_spin",   # "spin_mirror" | "spin_rev" | "random_spin"
    "tone": "random_tone",     # "golden" | "vivid" | "moody" | "random_tone"
    "fps": "30",
    "res": "1080",
    "dur": 20,
    "ending": "dim",
    "vintage": "50",
    "vignette": "50",
    "vigBlink": "6",
    "glitter": "200",
    "flares": "110",
    "flower": True,
    "wm": "Radhe Radhe 🙏",
}

PRESETS = ["spin_mirror", "spin_rev"]
TONES = ["golden", "vivid", "moody"]

def pick(val, pool):
    if val == "random_spin":
        return random.choice(PRESETS)
    if val == "random_tone":
        return random.choice(TONES)
    return val

async def apply_template(page):
    await page.evaluate(f"""() => {{
        const set = (id, v) => {{
            const el = document.getElementById(id);
            el.value = v;
            el.dispatchEvent(new Event('input', {{bubbles:true}}));
        }};
        set('durR', '{TEMPLATE["dur"]}');
        set('vinR', '{TEMPLATE["vintage"]}');
        set('vigR', '{TEMPLATE["vignette"]}');
        set('vigBR', '{TEMPLATE["vigBlink"]}');
        set('glR', '{TEMPLATE["glitter"]}');
        set('flR', '{TEMPLATE["flares"]}');
        document.getElementById('flowerChk').checked = {str(TEMPLATE["flower"]).lower()};
    }}""")

async def render_one(page, photo, preset, tone, idx, total):
    await page.click("#clearBtn")
    await page.wait_for_timeout(300)

    await page.select_option("#presetSel", preset)
    await page.select_option("#toneSel", tone)
    await page.select_option("#fpsSel", TEMPLATE["fps"])
    await page.select_option("#resSel", TEMPLATE["res"])
    await page.select_option("#endSel", TEMPLATE["ending"])
    await page.fill("#wmIn", TEMPLATE["wm"])
    await apply_template(page)

    await page.evaluate(
        """async (path) => {
            const input = document.getElementById('imgInput');
            const dt = new DataTransfer();
            const r = await fetch(path);
            const b = await r.blob();
            dt.items.add(new File([b], path.split('/').pop(), {type: b.type || 'image/jpeg'}));
            input.files = dt.files;
            input.dispatchEvent(new Event('change', {bubbles:true}));
        }""",
        f"file://{os.path.abspath(photo)}",
    )
    await page.wait_for_function(
        "() => document.getElementById('count').textContent.includes('loaded')",
        timeout=60000,
    )
    await page.wait_for_timeout(1200)

    await page.evaluate(f"() => {{ window.__vr.S.dur = {TEMPLATE['dur']}; }}")
    await page.wait_for_timeout(300)

    print(f"🎬 [{idx}/{total}] Exporting {os.path.basename(photo)} (preset={preset}, tone={tone})...")
    async with page.expect_download(timeout=900000) as dl:
        await page.click("#exportBtn")

    d = await dl.value
    out = os.path.join(OUT_DIR, f"reel_{idx:02d}_{preset}_{tone}.mp4")
    await d.save_as(out)
    print(f"✅ [{idx}/{total}] Saved: {out}")

async def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    images = sorted(glob.glob(f"{IMG_DIR}/*"))
    if not images:
        sys.exit("❌ temp_images empty")

    images = images[:10]
    total = len(images)
    print(f"📸 {total} photos → {total} videos")

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu",
                "--use-gl=swiftshader", "--allow-file-access-from-files",
                "--autoplay-policy=no-user-gesture-required",
            ],
        )
        ctx = await browser.new_context(accept_downloads=True)
        page = await ctx.new_page()
        page.on("pageerror", lambda e: print(f"[err] {e}"))

        await page.goto(f"file://{HTML}")
        await page.wait_for_timeout(1200)

        for idx, photo in enumerate(images, 1):
            preset = pick(TEMPLATE["preset"], PRESETS)
            tone = pick(TEMPLATE["tone"], TONES)
            try:
                await render_one(page, photo, preset, tone, idx, total)
            except Exception as e:
                print(f"❌ [{idx}] Failed: {e}")
                continue

        await browser.close()
    print(f"🏁 Done — {len(os.listdir(OUT_DIR))} videos in {OUT_DIR}")

if __name__ == "__main__":
    asyncio.run(main())
