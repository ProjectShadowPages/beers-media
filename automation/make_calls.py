"""Build Metricool scheduling payloads from a texts-weekN.md file.
Usage: python3 make_calls.py texts.md START text_order_slugs out.json schedule_order_slugs"""
import json, re, sys, datetime

BASE = "https://projectshadowpages.github.io/beers-media/media"
CHANNEL = "https://www.youtube.com/channel/UCdzC9Uhq__97oLikm-qY1dw"
BOARD = "276690039546113410"
TIMES = {"yt": (17, 30), "bi": (18, 30), "pi": (19, 30), "bv": (20, 30), "pv": (21, 30)}
OFFS = [4, -6, 9, -3, 11, -7, 2]

md_file, start, slugs, out = sys.argv[1], sys.argv[2], sys.argv[3].split(","), sys.argv[4]
order = sys.argv[5].split(",") if len(sys.argv) > 5 else slugs
text = open(md_file, encoding="utf-8").read()
sections = re.split(r"\n## \d+\. ", text)[1:]
assert len(sections) == len(slugs), (len(sections), len(slugs))

def block(sec, head):
    m = re.search(r"\*\*" + re.escape(head) + r"[^\n]*\*\*\n(.*?)(?=\n\*\*|\Z)", sec, re.S)
    return m.group(1).strip()

def field(b, name):
    m = re.search(r"^- " + name + r": (.*)$", b, re.M)
    return m.group(1).strip()

def common(txt, media, dt):
    return {"autoPublish": True, "draft": False, "descendants": [], "firstCommentText": "", "hasNotReadNotes": False,
            "mediaAltText": [], "shortener": False, "smartLinkData": {"ids": []}, "text": txt, "media": media,
            "publicationDate": {"dateTime": dt, "timezone": "Europe/Berlin"}}

calls = []
d0 = datetime.date.fromisoformat(start)
bysl = dict(zip(slugs, sections))
for i, slug in enumerate(order):
    sec = bysl[slug]
    day = d0 + datetime.timedelta(days=i)
    def when(kind):
        h, m = TIMES[kind]
        t = datetime.datetime(day.year, day.month, day.day, h, m) + datetime.timedelta(minutes=OFFS[i])
        return t.strftime("%Y-%m-%dT%H:%M:%S")
    short = f"{BASE}/{slug}/{slug}-short.mp4"
    posts = [f"{BASE}/{slug}/{slug}-post-{k}.jpg" for k in range(1, 5)]
    yt = block(sec, "YouTube Short")
    desc = re.search(r"- Description:\n(.*?)\n- Tags:", yt, re.S).group(1)
    desc = "\n".join(l.strip() for l in desc.splitlines())
    tags = [t.strip() for t in field(yt, "Tags").split(",")]
    c = common(desc, [short], when("yt")); c["providers"] = [{"network": "youtube"}]
    c["youtubeData"] = {"title": field(yt, "Title"), "type": "short", "privacy": "public", "tags": tags,
                        "category": "ENTERTAINMENT", "madeForKids": False, "isAiGeneratedContent": False}
    calls.append({"slug": slug, "kind": "yt", "date": when("yt"), "info": c})
    for kind, head, media in (("bi", "Bluesky – image post", posts), ("bv", "Bluesky – video post", [short])):
        c = common(block(sec, head), media, when(kind)); c["providers"] = [{"network": "bluesky"}]
        c["blueskyData"] = {"postLanguages": ["en"]}
        calls.append({"slug": slug, "kind": kind, "date": when(kind), "info": c})
    for kind, head, media in (("pi", "Pinterest – image pin", posts[:1]), ("pv", "Pinterest – video pin", [short])):
        b = block(sec, head)
        c = common(field(b, "Description"), media, when(kind)); c["providers"] = [{"network": "pinterest"}]
        c["pinterestData"] = {"boardId": BOARD, "pinTitle": field(b, "Title"), "pinLink": CHANNEL,
                              "pinNewFormat": False, "isAiGenerated": False}
        calls.append({"slug": slug, "kind": kind, "date": when(kind), "info": c})
calls.sort(key=lambda x: x["date"])
json.dump(calls, open(out, "w"), ensure_ascii=False, indent=1)
for c in calls:
    t = c["info"]["text"]
    print(c["date"], c["kind"], c["slug"], len(t), (c["info"].get("youtubeData") or c["info"].get("pinterestData") or {}).get("title") or (c["info"].get("pinterestData") or {}).get("pinTitle", ""))

# photo descriptions for items written before cover.alt existed
FALLBACK = {"pilsner-urquell": "the main gate of the Pilsner Urquell brewery in Plzeň",
        "westvleteren-12": "a bottle of Westvleteren 12",
        "tusker": "a bottle of Tusker beer next to a glass",
        "bavaria-00": "a can and a glass of Bavaria 0.0% alcohol-free beer",
        "schlenkerla": "the half-timbered Schlenkerla tavern in Bamberg",
        "tsingtao": "an illuminated display inside the Tsingtao Brewery Museum in Qingdao",
        "guinness": "the St James's Gate Brewery buildings in Dublin",
        "sierra-nevada-pale-ale": "the Sierra Nevada brewery in Chico at dusk, with copper kettles behind tall windows",
        "sapporo": "the red-brick Sapporo Beer Museum with a stack of old wooden barrels",
        "quilmes": "a light blue and white can of Quilmes Clásica",
        "clausthaler": "a bottle of Clausthaler alcohol-free beer",
        "castle-lager": "an illuminated round Castle Lager sign",
        "coopers-sparkling-ale": "kegs lined up in the Coopers brewhouse in Adelaide"}
PREFIX = "beer-"; EXTRA = " Enjoy responsibly · Legal drinking age only."
# --- Alt texts (Lars 17.12.2026): Bluesky image post (4 slides), Pinterest image pin (slide 1),
# Bluesky video and Pinterest video (1 text each). Source: "cover"."alt" in the item JSON
# (one plain sentence describing what the photo shows, no credit). YouTube has no alt text.
def _item(slug): return json.load(open(f"{PREFIX}{slug}.json", encoding="utf-8"))
def _country(d):
    c = d["country"]; return c.title() if c.isupper() and len(c) > 3 else c
# headlines: "cover"."headline" if set, else the Pinterest titles (correct capitalisation of names), never the upper-case hook
PIN = {(c["slug"], c["kind"]): c["info"]["pinterestData"]["pinTitle"] for c in calls if c["kind"] in ("pi", "pv")}
def _head(d, kind): return (d.get("cover") or {}).get("headline") or PIN[(d["slug"], kind)]
def _photo(d):
    a = (d.get("cover") or {}).get("alt") or FALLBACK.get(d["slug"])
    if not a: raise SystemExit(f'cover.alt missing in {PREFIX}{d["slug"]}.json: add one sentence describing the photo')
    return a.rstrip(".")
def alts(slug):
    d = _item(slug)
    return [f"Cover slide: {_head(d, 'pi')}. Photo of {_photo(d)}.{EXTRA}",
            f"Story slide: {d['story']['head']}. {d['story']['body']}",
            f"Profile of {d['name']}: " + "; ".join(f"{k.capitalize()}: {v}" for k, v in d["profile"]) + ".",
            f"End slide: {d['question']}{EXTRA}"]
def video_alt(slug):
    d = _item(slug)
    return [f"Short video about {d['name']}, {_country(d)}: {_head(d, 'pv')}. It opens on a photo of {_photo(d)}, followed by text slides with the story and facts.{EXTRA}"]
for c in calls:
    k = c["kind"]
    if k == "bi": c["info"]["mediaAltText"] = alts(c["slug"])
    elif k == "pi": c["info"]["mediaAltText"] = alts(c["slug"])[:1]
    elif k in ("bv", "pv"): c["info"]["mediaAltText"] = video_alt(c["slug"])
json.dump(calls, open(out, "w"), ensure_ascii=False, indent=1)
print("alt texts:", sum(1 for c in calls if c["info"]["mediaAltText"]), "of", len(calls), "posts (YouTube has none)")
