#!/usr/bin/env python3
# 生成各平台图标：一张 1024×1024 源图 → Android mipmap + 网页图标
#
#   python3 tools/make-icons.py assets/icon-1024.png
#
# 产物：
#   android/res/mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png   传统方图标
#   android/res/mipmap-{...}/ic_fg.png                                     自适应图标前景
#   icon-512.png / icon-180.png                                            网页 / PWA 用
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    src = Image.open(sys.argv[1]).convert("RGBA")
    if src.size != (1024, 1024):
        src = src.resize((1024, 1024), Image.LANCZOS)

    # 传统图标：整张 square 直接用
    for d, s in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]:
        out = os.path.join(ROOT, "android", "res", f"mipmap-{d}")
        os.makedirs(out, exist_ok=True)
        src.resize((s, s), Image.LANCZOS).save(os.path.join(out, "ic_launcher.png"))

    # 自适应图标前景：取内心圆形徽记，缩到画布 66%（留出系统遮罩的安全区）
    box = 1024 - 68                 # 与圆角底板的 34px 内缩对应
    d0 = int(box * 0.86)            # 徽记直径
    c = (1024 - d0) // 2
    emblem = src.crop((c, c, c + d0, c + d0))
    for d, s in [("mdpi", 108), ("hdpi", 162), ("xhdpi", 216), ("xxhdpi", 324), ("xxxhdpi", 432)]:
        canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        f = int(s * 0.66)
        e = emblem.resize((f, f), Image.LANCZOS)
        canvas.paste(e, ((s - f) // 2, (s - f) // 2), e)
        canvas.save(os.path.join(ROOT, "android", "res", f"mipmap-{d}", "ic_fg.png"))

    src.resize((512, 512), Image.LANCZOS).save(os.path.join(ROOT, "icon-512.png"))
    src.resize((180, 180), Image.LANCZOS).save(os.path.join(ROOT, "icon-180.png"))
    print("icons generated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
