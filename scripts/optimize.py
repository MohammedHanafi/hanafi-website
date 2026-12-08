#!/usr/bin/env python3
"""Build-time helpers for the Netlify build. It NEVER fails the build:
every problem is printed as a warning and the site is built without that step.

  python3 scripts/optimize.py images   (before the site is built)
      Shrinks uploaded pictures in src/img/uploads: nothing wider than 1600px, JPEG/PNG
      recompressed, plus an 800px copy (name-800.jpg) so phones download less. Writes the
      real widths to src/_data/imageWidths.json, which the templates read for srcset.

  python3 scripts/optimize.py share    (before the site is built)
      Draws a 1200x630 picture (title, category, logo) for every article without a cover picture,
      into src/img/share/, so links shared on WhatsApp, Facebook and X show a proper preview.

  python3 scripts/optimize.py minify   (after the site is built)
      Minifies the CSS files in _site/css.
"""
import json
import os
import re
import sys

UPLOADS = os.path.join("src", "img", "uploads")
MANIFEST = os.path.join("src", "_data", "imageWidths.json")
MAX_WIDTH = 1600
SMALL_WIDTH = 800
SKIP_BELOW_BYTES = 120 * 1024  # small pictures that are not too wide are left alone


def warn(message):
    print("[optimize] " + message)


def ensure_pillow():
    try:
        import PIL  # noqa: F401
        return True
    except Exception:
        pass
    try:
        import importlib
        import site
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "--quiet", "pillow"])
        importlib.invalidate_caches()
        site.addsitedir(site.getusersitepackages())
        import PIL  # noqa: F401
        return True
    except Exception as err:
        warn("Pillow is not available (%s); skipping picture optimization." % err)
        return False


def save_image(image, path, is_png):
    if is_png:
        image.save(path, format="PNG", optimize=True)
    else:
        image.convert("RGB").save(path, format="JPEG", quality=80, optimize=True, progressive=True)


def optimize_images():
    os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
    widths = {}
    if os.path.isdir(UPLOADS) and ensure_pillow():
        from PIL import Image, ImageOps
        for folder, _dirs, files in os.walk(UPLOADS):
            for name in sorted(files):
                match = re.match(r"^(.*)\.(jpe?g|png)$", name, re.I)
                if not match or match.group(1).endswith("-800"):
                    continue
                path = os.path.join(folder, name)
                try:
                    is_png = match.group(2).lower() == "png"
                    original_bytes = os.path.getsize(path)
                    with Image.open(path) as opened:
                        image = ImageOps.exif_transpose(opened)
                        image.load()
                    width, height = image.size
                    final_width = width

                    if width > MAX_WIDTH or original_bytes > SKIP_BELOW_BYTES:
                        target = image
                        if width > MAX_WIDTH:
                            target = image.resize((MAX_WIDTH, round(height * MAX_WIDTH / width)), Image.LANCZOS)
                        temp = path + ".tmp"
                        save_image(target, temp, is_png)
                        if os.path.getsize(temp) < original_bytes or width > MAX_WIDTH:
                            os.replace(temp, path)
                            final_width = target.size[0]
                        else:
                            os.remove(temp)

                    if final_width > SMALL_WIDTH:
                        with Image.open(path) as current:
                            current.load()
                            small = current.resize((SMALL_WIDTH, round(current.size[1] * SMALL_WIDTH / current.size[0])), Image.LANCZOS)
                        small_path = os.path.join(folder, match.group(1) + "-800." + match.group(2))
                        save_image(small, small_path, is_png)

                    url = "/" + os.path.relpath(path, "src").replace(os.sep, "/")
                    widths[url] = final_width
                    warn("%s: %d KB -> %d KB" % (url, original_bytes // 1024, os.path.getsize(path) // 1024))
                except Exception as err:
                    warn("could not optimize %s (%s); leaving it as is." % (path, err))
    with open(MANIFEST, "w", encoding="utf-8") as handle:
        json.dump(widths, handle, indent=2)


def minify_css(css):
    """Strip comments and unneeded whitespace. Quoted strings, url(...) and licence comments are
    set aside first, so nothing inside them is ever changed."""
    saved = []

    def keep(piece):
        saved.append(piece)
        return "\x00%d\x00" % (len(saved) - 1)

    out = []
    i, n = 0, len(css)
    while i < n:
        ch = css[i]
        if css.startswith("/*", i):
            end = css.find("*/", i + 2)
            end = n if end == -1 else end + 2
            if css.startswith("/*!", i):
                out.append(keep(css[i:end]))
            i = end
        elif ch in "\"'":
            j = i + 1
            while j < n and css[j] != ch:
                j += 2 if css[j] == "\\" else 1
            out.append(keep(css[i:j + 1]))
            i = j + 1
        elif css.startswith("url(", i):
            j = css.find(")", i)
            j = n - 1 if j == -1 else j
            inner = css[i:j + 1]
            out.append(keep(inner if ('"' in inner or "'" in inner) else re.sub(r"\s+", "", inner)))
            i = j + 1
        elif ch.isspace():
            j = i
            while j < n and css[j].isspace():
                j += 1
            out.append(" ")
            i = j
        else:
            out.append(ch)
            i += 1
    text = "".join(out)
    # spaces that are always safe to drop; a space before ":" is kept because "a :hover" differs from "a:hover"
    text = re.sub(r" ?([{};,]) ?", r"\1", text)
    text = re.sub(r":\s+", ":", text)
    text = text.replace(";}", "}")
    text = re.sub(r"\x00(\d+)\x00", lambda m: saved[int(m.group(1))], text)
    return text.strip()


def minify_site_css():
    css_dir = os.path.join("_site", "css")
    if not os.path.isdir(css_dir):
        warn("_site/css not found; nothing to minify.")
        return
    for name in sorted(os.listdir(css_dir)):
        if not name.endswith(".css"):
            continue
        path = os.path.join(css_dir, name)
        try:
            with open(path, encoding="utf-8") as handle:
                before = handle.read()
            after = minify_css(before)
            if after and len(after) < len(before):
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(after)
                warn("%s: %d KB -> %d KB" % (name, len(before) // 1024, len(after) // 1024))
        except Exception as err:
            warn("could not minify %s (%s); leaving it as is." % (name, err))


def ensure_yaml():
    try:
        import yaml  # noqa: F401
        return True
    except Exception:
        pass
    try:
        import importlib
        import site
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--user", "--quiet", "pyyaml"])
        importlib.invalidate_caches()
        site.addsitedir(site.getusersitepackages())
        import yaml  # noqa: F401
        return True
    except Exception:
        return False


def read_front_matter(path):
    """Returns the front matter of a Markdown file as a dict ({} if it cannot be read)."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    if ensure_yaml():
        import yaml
        try:
            data = yaml.safe_load(block)
            return data if isinstance(data, dict) else {}
        except Exception:
            pass
    data = {}  # simple fallback: one "key: value" per line
    for line in block.splitlines():
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            data[match.group(1)] = match.group(2).strip().strip("\"'")
    return data


def load_bold_font(size):
    from PIL import ImageFont
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (os.path.join(here, "fonts", "OpenSans-Variable.ttf"),
                      "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            font = ImageFont.truetype(candidate, size)
            try:
                values = []
                for axis in font.get_variation_axes():
                    name = axis.get("name", b"")
                    name = name.decode() if isinstance(name, bytes) else str(name)
                    values.append(700 if name == "Weight" else (axis["maximum"] if name == "Width" else axis["default"]))
                font.set_variation_by_axes(values)
            except Exception:
                pass  # a font without variations is fine
            return font
        except Exception:
            continue
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def make_share_images():
    """For every article without a cover picture, draw a 1200x630 picture with its title (for WhatsApp,
    Facebook and X previews) into src/img/share/<article file name>.jpg."""
    posts_dir = os.path.join("src", "posts")
    out_dir = os.path.join("src", "img", "share")
    if not os.path.isdir(posts_dir) or not ensure_pillow():
        return
    from PIL import Image, ImageDraw
    os.makedirs(out_dir, exist_ok=True)
    try:
        with open(os.path.join("src", "_data", "site.json"), encoding="utf-8") as handle:
            site = json.load(handle)
        with open(os.path.join("src", "_data", "categories.json"), encoding="utf-8") as handle:
            known = json.load(handle)
    except Exception as err:
        warn("could not read the site settings (%s); skipping share pictures." % err)
        return
    brand = site.get("brand", "")
    host = re.sub(r"^https?://", "", site.get("siteUrl", "")).rstrip("/")
    logo = None
    try:
        logo = Image.open(os.path.join("src", "img", "alks-logo-header.png")).convert("RGBA")
    except Exception:
        pass

    made = 0
    for name in sorted(os.listdir(posts_dir)):
        if not name.endswith(".md"):
            continue
        slug = os.path.splitext(name)[0]
        try:
            data = read_front_matter(os.path.join(posts_dir, name))
            if data.get("image"):
                continue   # it already has its own picture
            title = str(data.get("title") or slug).strip()
            category = str(data.get("category") or "").strip()
            category = next((c for c in known if c.lower() == category.lower()), category.title())

            width, height = 1200, 630
            image = Image.new("RGB", (width, height))
            draw = ImageDraw.Draw(image)
            top, bottom = (42, 75, 124), (32, 44, 69)
            for y in range(height):
                t = y / (height - 1)
                draw.line([(0, y), (width, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))

            margin = 70
            label_font = load_bold_font(26)
            if category:
                label = category.upper()
                label_width = draw.textlength(label, font=label_font)
                draw.rounded_rectangle([margin, 60, margin + label_width + 40, 112], radius=26, fill=(255, 255, 255))
                draw.text((margin + 20, 86), label, font=label_font, fill=(42, 75, 124), anchor="lm")

            # the title: the biggest size that fits in at most five lines
            max_width, area_top, area_bottom = width - 2 * margin, 140, 480
            lines, font, size = [title], load_bold_font(40), 40
            for size in range(78, 39, -2):
                font = load_bold_font(size)
                lines = wrap_text(draw, title, font, max_width)
                if len(lines) <= 5 and len(lines) * size * 1.22 <= area_bottom - area_top:
                    break
            if len(lines) > 5:
                lines = lines[:5]
                lines[-1] = lines[-1].rstrip(" .,;:") + "\u2026"
            line_height = int(size * 1.22)
            y = area_top + max(0, (area_bottom - area_top - line_height * len(lines)) // 2)
            for line in lines:
                draw.text((margin, y), line, font=font, fill=(255, 255, 255))
                y += line_height

            # footer strip with the logo and the address
            draw.rectangle([0, height - 130, width, height], fill=(255, 255, 255))
            if logo:
                scaled = logo.resize((int(logo.width * 96 / logo.height), 96), Image.LANCZOS)
                image.paste(scaled, (margin, height - 130 + 17), scaled)
            small = load_bold_font(30)
            draw.text((width - margin, height - 65), host or brand, font=small, fill=(42, 75, 124), anchor="rm")

            image.save(os.path.join(out_dir, slug + ".jpg"), format="JPEG", quality=86, optimize=True)
            made += 1
        except Exception as err:
            warn("could not make a share picture for %s (%s)." % (name, err))
    warn("share pictures made: %d" % made)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if mode == "images":
            optimize_images()
        elif mode == "share":
            make_share_images()
        elif mode == "minify":
            minify_site_css()
        else:
            warn("usage: optimize.py images|share|minify")
    except Exception as err:  # never break the build
        warn("unexpected problem (%s); continuing without it." % err)
    sys.exit(0)
