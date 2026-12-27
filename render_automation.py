import asyncio, os, glob, sys
from playwright.async_api import async_playwright

HTML = os.path.abspath("Viral_Reel_Studio_v5.html")
IMG_DIR = "temp_images"
OUT_DIR = "output_videos"

TEMPLATE = {
    "preset": "spin_rev",      # Reverse Spin + Mirror (fixed)
    "tone": "golden",          # Golden Divine (fixed)
    "fps": "30",
    "res": "720",              # 720p (1080 crash karta hai)
    "dur": 20,
    "ending": "dim",
    "vintage": "50",
    "vignette": "50",
    "vigBlink": "6",
    "glitter": "200",
    "flares": "115",
    "flower": True,
    "wm": "Radhe Radhe 🙏",
    "speed": "0.7",
}

async def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    images = sorted(glob.glob(f"{IMG_DIR}/*"))
    if not images:
        sys.exit("❌ temp_images empty")

    images = images[:10]
    total = len(images)
    print(f"📸 {total} photos | 720p | 30fps | 20s | spin_rev | golden")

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

        # Settings ek baar apply (fixed template)
        await page.select_option("#presetSel", TEMPLATE["preset"])
        await page.select_option("#toneSel", TEMPLATE["tone"])
        await page.select_option("#fpsSel", TEMPLATE["fps"])
        await page.select_option("#resSel", TEMPLATE["res"])
        await page.select_option("#endSel", TEMPLATE["ending"])
        await page.fill("#wmIn", TEMPLATE["wm"])

        await page.evaluate(f"""() => {{
            const set = (id, v) => {{
                const el = document.getElementById(id);
                el.value = v;
                el.dispatchEvent(new Event('input', {{bubbles:true}}));
            }};
            set('durR', '{TEMPLATE["dur"]}');
            set('spdR', '{TEMPLATE["speed"]}');
            set('vinR', '{TEMPLATE["vintage"]}');
            set('vigR', '{TEMPLATE["vignette"]}');
            set('vigBR', '{TEMPLATE["vigBlink"]}');
            set('glR', '{TEMPLATE["glitter"]}');
            set('flR', '{TEMPLATE["flares"]}');
            document.getElementById('flowerChk').checked = {str(TEMPLATE["flower"]).lower()};
        }}""")

        # Har photo ka alag video
        for idx, photo in enumerate(images, 1):
            await page.click("#clearBtn")
            await page.wait_for_timeout(300)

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

            # 20 sec force
            await page.evaluate(f"() => {{ window.__vr.S.dur = {TEMPLATE['dur']}; }}")
            await page.wait_for_timeout(300)

            print(f"🎬 [{idx}/{total}] Exporting {os.path.basename(photo)}...")
            async with page.expect_download(timeout=900000) as dl:
                await page.click("#exportBtn")

            d = await dl.value
            out = os.path.join(OUT_DIR, f"reel_{idx:02d}.mp4")
            await d.save_as(out)

            if os.path.getsize(out) < 500_000:
                print(f"⚠️ Corrupt, skipping: {out}")
                os.remove(out)
            else:
                print(f"✅ [{idx}/{total}] Saved: {out}")

        await browser.close()
    print(f"🏁 Done — {len(os.listdir(OUT_DIR))} videos")

if __name__ == "__main__":
    asyncio.run(main())
