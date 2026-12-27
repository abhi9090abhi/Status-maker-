import os, subprocess, random

IMAGE_DIR = "temp_images"
DRIVE_PHOTOS = "gdrive:Radha_Photos"   # tera Drive folder
COUNT = 10

def main():
    os.makedirs(IMAGE_DIR, exist_ok=True)
    for f in os.listdir(IMAGE_DIR):
        os.remove(os.path.join(IMAGE_DIR, f))

    # Drive se list karo
    r = subprocess.run(
        ["rclone", "lsf", DRIVE_PHOTOS, "--files-only"],
        capture_output=True, text=True
    )
    files = [f for f in r.stdout.strip().split("\n") if f]
    if not files:
        raise SystemExit("❌ Radha_Photos folder khali hai — photos daal do")

    random.shuffle(files)
    selected = files[:COUNT]

    for f in selected:
        subprocess.run(["rclone", "copy", f"{DRIVE_PHOTOS}/{f}", IMAGE_DIR], check=True)

    print(f"📸 {len(selected)} photos Drive se uthayi")

    # Used photos ko Drive se delete karo (taaki repeat na ho)
    for f in selected:
        subprocess.run(["rclone", "deletefile", f"{DRIVE_PHOTOS}/{f}"])
    print(f"🗑️ {len(selected)} used photos delete kar di")

if __name__ == "__main__":
    main()
