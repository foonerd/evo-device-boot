#!/usr/bin/env python3
"""
check-background.py - pin the theme's background.

The boot theme paints the window a solid colour so it fills the panel at any
size. This check fails if evo.script stops doing that, draws the background
as a sprite again, or paints a colour other than BG_RGB in
tools/render-frames.py (the brand colour, #0B0F12, the UI's --background).

Usage:
    python3 tools/check-background.py
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    script = open(os.path.join(ROOT, "plymouth", "evo.script")).read()
    render = open(os.path.join(ROOT, "tools", "render-frames.py")).read()
    problems = []

    m = re.search(r"BG_RGB\s*=\s*\(0x([0-9A-Fa-f]{2}),\s*0x([0-9A-Fa-f]{2}),\s*0x([0-9A-Fa-f]{2})\)", render)
    if not m:
        problems.append("BG_RGB not found in tools/render-frames.py")
        want = None
    else:
        want = tuple(int(g, 16) for g in m.groups())

    for call in ("Window.SetBackgroundTopColor", "Window.SetBackgroundBottomColor"):
        if call + "(" not in script:
            problems.append(call + " is not called: the background would not be a solid window colour")
    if re.search(r"Sprite\s*\(\s*bg", script):
        problems.append("the background is drawn as a sprite: it will not fill the panel")
    if re.search(r'Image\s*\(\s*"bg', script):
        problems.append("the script loads a background image")

    chans = {}
    for name in ("bg_r", "bg_g", "bg_b"):
        mm = re.search(name + r"\s*=\s*(\d+)\s*/\s*255\s*;", script)
        if not mm:
            problems.append(name + " is not set as N / 255")
        else:
            chans[name] = int(mm.group(1))
    if want and len(chans) == 3:
        got = (chans["bg_r"], chans["bg_g"], chans["bg_b"])
        if got != want:
            problems.append("evo.script paints %r, BG_RGB is %r" % (got, want))
    for call in ("SetBackgroundTopColor", "SetBackgroundBottomColor"):
        mm = re.search(call + r"\(\s*bg_r\s*,\s*bg_g\s*,\s*bg_b\s*\)", script)
        if not mm:
            problems.append(call + " does not use bg_r, bg_g, bg_b")

    if problems:
        for p in problems:
            print("FAIL " + p)
        return 1
    print("ok    the background is a solid window colour %r, matching BG_RGB" % (want,))
    return 0


if __name__ == "__main__":
    sys.exit(main())
