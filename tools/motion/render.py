# usage: python3 render.py page.html dur out.mp4 [fps] [stills t1,t2,...]
import sys, subprocess, pathlib
from playwright.sync_api import sync_playwright
html, dur, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
fps = int(sys.argv[4]) if len(sys.argv) > 4 else 30
stills = sys.argv[5] if len(sys.argv) > 5 else None
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    f, _, q = html.partition("?"); pg.goto("file://" + str(pathlib.Path(f).resolve()) + ("?" + q if q else ""))
    pg.evaluate("document.fonts.ready"); pg.wait_for_function("window.READY === true")
    if stills:
        for s in stills.split(","):
            pg.evaluate(f"window.seek({s})"); pg.screenshot(path=f"{out}_{s}.jpg", type="jpeg", quality=85)
    else:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for i in range(round(dur * fps)):
            pg.evaluate(f"window.seek({i / fps})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
        ff.stdin.close(); ff.wait()
    b.close()
