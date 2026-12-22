"""Per-item visual and editing variety, so no two Shorts look the same.

Every item gets a style that is derived from its slug (stable between re-renders) and can be
overridden with a "style" object in the item JSON. Used by build.py (football, beers, winners).

Varied: background treatment of story/fact/profile slides, text alignment, header side,
slide order, number of facts, slide durations, transitions, camera motion, section labels,
end-slide tagline and the music track.
"""
import hashlib, os, random, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

BG = ["blur", "split", "panel"]
ALIGN = ["center", "left"]
TRANS = ["fade", "dissolve", "slideleft", "slideup", "smoothleft", "smoothup", "wipeleft", "circleopen", "fadeblack"]
MOTION = ["in", "out", "panl", "panr"]
STORY_LABEL = ["THE STORY", "HOW IT STARTED", "THE BACKSTORY", "WHY IT MATTERS"]


def style_for(c, taglines):
    rnd = random.Random(int(hashlib.md5(c["slug"].encode()).hexdigest(), 16))
    nf = len(c["facts"])
    s = {
        "bg": rnd.choice(BG),
        "align": rnd.choice(ALIGN),
        "header": rnd.choice(["logo-left", "logo-right"]),
        "order": rnd.choice(["profile-first", "facts-first"]),
        "nfacts": nf,
        "fact_order": rnd.choice(["as-is", "reverse", "middle-first"]),
        "pace": round(rnd.uniform(0.88, 1.12), 2),
        "trans": rnd.sample(TRANS, 3),
        "motion": rnd.choice(MOTION),
        "story_label": rnd.choice(STORY_LABEL),
        "tagline": rnd.choice(taglines),
        "big_first": rnd.choice([True, False]),
        "hook_y": rnd.choice([0.40, 0.46, 0.50]),
        "seed": rnd.randrange(10 ** 6),
    }
    s.update(c.get("style", {}))
    return s


# ---------- drawing helpers ----------
def crop_at(im, w, h, fy=0.3, zoom=1.0):
    """Cover-crop, vertical position fy (0 = top, 1 = bottom). Strips cut from the upper part
    avoid foreground spectators, who are usually at the bottom of stadium photos."""
    sc = max(w / im.width, h / im.height) * zoom
    im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    x, y = (im.width - w) // 2, int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def fit_lines(d, text, font_fn, weight, size, maxw, maxh, lh, min_size=30):
    """Shrink font until the wrapped text fits maxh. Returns (font, lines)."""
    from build import wrap
    while True:
        f = font_fn(weight, size)
        lines = wrap(d, text, f, maxw)
        if len(lines) * int(size * lh) <= maxh or size <= min_size:
            return f, lines
        size -= 3


def draw_lines(d, lines, f, x, y, W, fill, align, lh):
    for l in lines:
        xx = x if align == "left" else (W - d.textlength(l, font=f)) / 2
        d.text((xx, y), l, font=f, fill=fill)
        y += int(f.size * lh)
    return y


def background(club, W, H, photo, kind, short, fy=0.3):
    """Returns (image, text_top_y). photo: PIL image or None (falls back to cover)."""
    src = photo if photo is not None else club.cover
    from build import cover_crop, BLACK
    if kind == "split":
        ph = int(H * (0.40 if short else 0.42))
        im = Image.new("RGB", (W, H), mix(BLACK, club.acc, 0.10))
        top = ImageEnhance.Brightness(crop_at(src, W, ph, fy, 1.35 if photo is not None else 1.0)).enhance(0.8 if photo is not None else 0.55)
        if photo is None:
            top = top.filter(ImageFilter.GaussianBlur(6))
        im.paste(top, (0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([0, ph, W, ph + 12], fill=club.acc)
        return im, ph + 70
    if kind == "panel":
        im = Image.new("RGB", (W, H), mix(BLACK, club.acc, 0.16))
        d = ImageDraw.Draw(im)
        rnd = random.Random(club.c["slug"])
        for k in range(7):  # soft diagonal stripes
            x0 = rnd.randint(-W, W)
            d.polygon([(x0, H), (x0 + 120, H), (x0 + 120 + H // 2, 0), (x0 + H // 2, 0)], fill=mix(BLACK, club.acc, 0.22))
        if photo is not None:
            pw, ph = W - 160, int((W - 160) * 0.56)
            card = ImageEnhance.Brightness(crop_at(photo, pw, ph, fy, 1.35)).enhance(0.9)
            m = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(m).rounded_rectangle([0, 0, pw - 1, ph - 1], 36, fill=255)
            y0 = 300 if short else 220
            im.paste(card, (80, y0), m)
            return im, y0 + ph + 60
        return im, int(H * (0.26 if short else 0.24))
    # blur (original look)
    im = cover_crop(src, W, H)
    if photo is None:
        im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(16))).enhance(0.23)
    else:
        im = ImageEnhance.Brightness(im).enhance(0.38)
    return im, int(H * (0.27 if short else 0.28))


def header(club, im, W, short, side):
    from build import ImageDraw as _D
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=club.acc)
    m = 90 if short else 40
    fl = club.flag_img(60) if club.flag is not None else None
    if side == "logo-left":
        club.paste_logo(im, m, m + 10, 110)
        if fl: im.paste(fl, (W - m - fl.width, m + 35))
    else:
        club.paste_logo(im, W - m - 110, m + 10, 110)
        if fl: im.paste(fl, (m, m + 35))


# ---------- slides ----------
def slide_fact(club, W, H, i, short=False):
    from build import commons, font, WHITE
    s = club.style
    fct = club.c["facts"][i]
    photo = Image.open(commons(fct["photo"]["file"])).convert("RGB") if fct.get("photo") else None
    im, y = background(club, W, H, photo, s["bg"], short, (fct.get("photo") or {}).get("focus_y", 0.2))
    header(club, im, W, short, s["header"])
    d = ImageDraw.Draw(im)
    bottom = (1560 if short else H - 110)
    x, al, mw = (70, "left", W - 140) if s["align"] == "left" else (0, "center", W - 140)
    fb = font("ExtraBold", 200 if short else 180)
    while d.textlength(fct["big"], font=fb) > W - 120: fb = font("ExtraBold", fb.size - 8)
    if s["bg"] != "blur": fb = font("ExtraBold", min(fb.size, 150 if short else 130))
    room = bottom - y
    def big(y):
        xx = x if al == "left" else (W - d.textlength(fct["big"], font=fb)) / 2
        d.text((xx, y), fct["big"], font=fb, fill=club.acc)
        return y + int(fb.size * 1.12)
    hsize, bsize = (80, 58) if short else (62, 44)
    if s["bg"] != "blur": hsize, bsize = (70, 50) if short else (56, 40)
    fh, lh_ = fit_lines(d, fct["head"], font, "ExtraBold", hsize, mw, room * 0.32, 1.1)
    fbody, lb = fit_lines(d, fct["body"], font, "Medium", bsize, mw, room * 0.38, 1.3)
    if s["big_first"]:
        y = big(y)
        if al == "left": d.rectangle([x, y, x + 200, y + 10], fill=club.acc); y += 36
        y = draw_lines(d, lh_, fh, x, y, W, WHITE, al, 1.1) + 30
    else:
        y = draw_lines(d, lh_, fh, x, y, W, WHITE, al, 1.1) + 20
        y = big(y)
    draw_lines(d, lb, fbody, x, y, W, WHITE, al, 1.3)
    if photo is not None:
        fc = font("Medium", 24); t = fct["photo"]["credit"]
        cy = (H - 420) if short else (H - 60)
        if s["bg"] == "split": cy = int(H * (0.40 if short else 0.42)) - 40
        if s["bg"] == "panel": cy = y if False else (300 if short else 220) + int((W - 160) * 0.56) + 10
        d.text(((W - d.textlength(t, font=fc)) / 2, cy), t, font=fc, fill=WHITE)
    return im


def slide_story(club, W, H, short=False):
    from build import font, WHITE
    s = club.style
    st = club.c["story"]
    kind = s["bg"] if s["bg"] != "panel" else "panel"
    im, y = background(club, W, H, None, kind, short)
    header(club, im, W, short, s["header"])
    d = ImageDraw.Draw(im)
    al = s["align"]; x = 70 if al == "left" else 0
    fl_ = font("Bold", 48 if short else 40); t = s["story_label"]
    xx = x if al == "left" else (W - d.textlength(t, font=fl_)) / 2
    d.text((xx, y), t, font=fl_, fill=club.acc); y += fl_.size + 20
    bx = x if al == "left" else (W - 160) // 2
    d.rectangle([bx, y, bx + 160, y + 8], fill=club.acc); y += 50
    bottom = 1560 if short else H - 110
    room = bottom - y
    fh, lh_ = fit_lines(d, st["head"], font, "ExtraBold", 86 if short else 70, W - 140, room * 0.3, 1.1)
    fb, lb = fit_lines(d, st["body"], font, "Medium", 58 if short else 46, W - 140, room * 0.62, 1.35)
    y = draw_lines(d, lh_, fh, x, y, W, WHITE, al, 1.1) + 40
    draw_lines(d, lb, fb, x, y, W, WHITE, al, 1.35)
    return im


def clip_filter(motion, fr, W, H):
    if motion == "out":
        z = f"zoompan=z='max(1.05-0.0004*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    elif motion == "panl":
        z = f"zoompan=z='1.05':x='(iw-iw/zoom)*(1-on/{fr})':y='ih/2-(ih/zoom/2)'"
    elif motion == "panr":
        z = f"zoompan=z='1.05':x='(iw-iw/zoom)*on/{fr}':y='ih/2-(ih/zoom/2)'"
    else:
        z = f"zoompan=z='min(zoom+0.0004,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    return f"scale=2160:3840,{z}:d={fr}:s={W}x{H}:fps=30,format=yuv420p"


def short(club, music_dir):
    """Render the Short with varied order, timing, motion and transitions."""
    s = club.style
    W, H = 1080, 1920
    p = s["pace"]
    facts = list(range(len(club.c["facts"])))[: s["nfacts"]]
    fo = s.get("fact_order", "as-is")
    if fo == "reverse": facts = facts[::-1]
    elif fo == "middle-first" and len(facts) > 2: facts = [facts[1], facts[0]] + facts[2:]
    is_list = club.c.get("format") == "list"  # comparison/ranking Short (test from Jan 2027)
    if is_list: facts = list(range(len(club.c["facts"])))  # all entries, in the written order
    fact_frames = []
    for i in facts:
        ff = club.c["facts"][i].get("flag_file")  # own flag per entry
        if ff:
            from build import commons
            keep, club.flag = club.flag, Image.open(commons(ff, 330)).convert("RGBA")
        fact_frames.append((club.slide_fact(W, H, i, True), 4.6 if is_list else 6.2 * p))
        if ff: club.flag = keep
    prof = [(club.slide_profile(W, H, True), 6.8 * p)]
    body = prof + fact_frames if s["order"] == "profile-first" else fact_frames + prof
    frames = [(club.slide_cover(W, H, True), 3.6 * p), (club.slide_story(W, H, True), 7.6 * p)] + body + [(club.slide_end(W, H, True), 3.2)]
    if is_list:  # cover -> entries -> overview list -> end; no story slide
        frames = [(club.slide_cover(W, H, True), 2.6)] + fact_frames + [(prof[0][0], 5.0), (club.slide_end(W, H, True), 3.0)]
    out_dir = club.out
    for f in os.listdir(out_dir):
        if f.startswith(club.c["slug"] + "-short-") and f.endswith(".jpg"): os.remove(os.path.join(out_dir, f))
    tmp = os.path.join(out_dir, "tmp"); os.makedirs(tmp, exist_ok=True)
    clips = []
    for n, (im, dur) in enumerate(frames):
        pth = os.path.join(tmp, f"f{n:02d}.png"); im.save(pth)
        c = os.path.join(tmp, f"c{n:02d}.mp4"); fr = int(dur * 30)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", pth, "-vf", clip_filter(s["motion"], fr, W, H),
                        "-frames:v", str(fr), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", c], check=True)
        clips.append((c, fr / 30))
    inputs, filt, last, off = [], [], "[0:v]", 0.0
    for c, _ in clips: inputs += ["-i", c]
    td = 0.45
    for k in range(1, len(clips)):
        off += clips[k - 1][1] - td
        lab = f"[v{k}]"; tr = s["trans"][k % len(s["trans"])]
        filt.append(f"{last}[{k}:v]xfade=transition={tr}:duration={td}:offset={off:.2f}{lab}"); last = lab
    total = sum(d for _, d in clips) - td * (len(clips) - 1)
    def mdur(f):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(music_dir, f)], capture_output=True, text=True)
        return float(r.stdout.strip() or 0)
    tracks = sorted(f for f in os.listdir(music_dir) if f.lower().endswith((".mp3", ".m4a", ".wav")) and mdur(f) >= total + 1)
    track = club.c.get("music") if club.c.get("music") in tracks else tracks[s["seed"] % len(tracks)]
    tl = mdur(track); start = random.Random(s["seed"]).uniform(0, max(0.0, min(20.0, tl - total - 1)))
    inputs += ["-i", os.path.join(music_dir, track)]
    filt.append(f"[{len(clips)}:a]atrim={start:.2f}:{start+total:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.6,afade=t=out:st={total-1.5:.2f}:d=1.5,volume=0.8[a]")
    out = os.path.join(out_dir, f"{club.c['slug']}-short.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(filt),
                    "-map", last, "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high", "-preset", "veryfast", "-crf", "21",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-t", f"{total:.2f}", out], check=True)
    for n, (im, _) in enumerate(frames): im.save(os.path.join(out_dir, f"{club.c['slug']}-short-{n+1:02d}.jpg"), quality=85)
    subprocess.run(["rm", "-rf", tmp])
    return out, track, total
