# Weekly run – Beers of the World (beers_oftheworldX)

Unattended weekly run (scheduled task, Thursdays). Nobody is watching: do not ask questions, decide sensibly, log everything. Lars approved this automatic mode on 10.12.2026: the run schedules the posts itself and then sends Lars a preview; he can object until the day before.

## Fixed data
- Metricool brand (blogId): 8600577 · timezone Europe/Berlin
- Pinterest board: 276690039546113410 · YouTube channel: https://www.youtube.com/channel/UCdzC9Uhq__97oLikm-qY1dw
- Item files: automation/beer-<slug>.json · texts: automation/texts-beers-week<N>.md (same format as the newest existing one)
- Build: `cd automation && python3 build.py beer-<slug>.json` → media/<slug>/ (4 post images + <slug>-short.mp4)
- Scheduling payloads: `python3 make_calls.py <texts.md> <first-day YYYY-MM-DD> <slugs in text order> calls-<monday>.json` (times and offsets are in the script)
- Music: only the own generated tracks in own-music/ (no third-party music anywhere, also not on YouTube). Set "music" in each JSON to one own track; never the same track on two consecutive days.
- YouTube category ENTERTAINMENT (as in the existing payloads). Visual variety: automation/variety.py.

## Rules (never break)
- Only YouTube, Pinterest and Bluesky. NEVER Instagram, Facebook, Threads, TikTok, X. No likes, comments, follows.
- Exactly 5 posts per day: YouTube Short, Bluesky image post (post-1..4), Pinterest image pin (post-1), Bluesky video, Pinterest video (all with the same <slug>-short.mp4).
- British English. Bluesky texts incl. credit line under 300 characters.
- Facts only from reliable sources (official sites, major media, museums, encyclopaedias); at least two sources per item, listed in the JSON "sources". Disputed details are marked as disputed.
- Photos only from Wikimedia Commons with CC0, public domain, CC BY or CC BY-SA, credited exactly (author, licence) on the slide and in the texts; CC BY-SA → line "Slides based on CC BY-SA photos are shared under CC BY-SA 4.0." in the YouTube description. No photos of identifiable private persons. No logos/crests unless the existing items do the same with a free file.
- Alt text (Lars 17.12.2026): every new item JSON has "cover": {"alt": "<one plain sentence describing what the photo shows, no credit>"}. make_calls.py turns it into mediaAltText for the Bluesky image post (4 slides), the Pinterest image pin (slide 1) and both video posts; it stops with an error if cover.alt is missing. YouTube gets none.
- Never reuse an item that already exists in automation/ or media/.
- Every text carries "Enjoy responsibly"; YouTube descriptions and Pinterest also "Legal drinking age only". No calls to drink, no health claims, nothing that appeals to minors, no drinking games or excess.
- Mix of famous and unusual beers and breweries from all continents, including alcohol-free beers; focus on history, place and brewing.
- Before scheduling, check that the beer and brewery still exist under that name.

## TEST: comparison/ranking Short on Fridays (Lars 21.12.2026)
- Fridays 1, 8, 15 and 22 January 2027 only: the item of the day is a comparison or ranking instead of a single item. All other days unchanged. From 23.01.2027 plan normal items again on Fridays until Lars decides. If a run plans one of these Fridays, this section applies; if its photos or facts cannot be completed, use a normal item and log it.
- Still exactly 5 posts that day with the same slots and times (the Short and the videos use the list video; the 4 images are cover, criterion, overview, end).
- Build: item JSON as usual (same file prefix) plus "format": "list". No top-level "flag_file". "colours": []. "facts" = 5 entries (at least 4) in the order shown; each has "big" (year or number, max 6 characters), "head" ("<Name>, <Country>"), "body" (one sentence, max 90 characters), "flag_file" and its own "photo" with exact credit. "story" = what is compared and by which criterion, "profile" = overview list with one [label, country] pair per entry (max 5), "country" = e.g. "five countries", "short" must not repeat a hook line. Set style "bg" to "split", "align" to "center" and "big_first" to true after assign_styles.py. Length is about 30 s.
- Order: for a ranking the strongest entry comes last, so the hook is only answered at the end.
- Facts: name the criterion in the video and in every text (e.g. "by founding year", "by capacity"). All 5 numbers must measure the same thing and come from reliable sources, at least two per entry. "Oldest/biggest/first" only if sources clearly support it; otherwise write "5 of the oldest ..." or leave it out. The independent check verifies each entry and the order.
- Entries may include items already shown as single items; use a new angle. All other rules (sponsors, credits, own music, no clickbait, no comment bait) stay.
- Titles: "<number> <things>: <criterion> #shorts". Run log: mark the item with "LIST TEST". In step 1b report list Shorts separately from normal ones.
- Goal: compare views and average view duration with normal Shorts in the evaluation on 01.02.2027.

## Steps
1. Range: load the Metricool tools (ToolSearch), getScheduledPosts for blogId 8600577 from today to today+30 days. Let L = the last day that has posts. Plan the days L+1 up to and including the next Sunday (normally 7 days, Monday–Sunday). If L+1 is more than 10 days away, log "nothing to do" and stop. If a day before L is missing posts, fill that day too.
1b. Learn from the numbers (Lars 17.12.2026), before picking items: getAnalyticsDataByMetrics for brandId 8600577, from = today minus 28 days, to = today, one call per network (never mix networks in one call):
   - YouTube: YTVP02, YTVP17, YTVP06, YTVP08, YTVP12 (published, title, views, avg view duration, shares)
   - Pinterest: PIPO02, PIPO03, PIPO08, PIPO09, PIPO10, PIPO12 (date, title, impressions, saves, pin clicks, video views)
   - Bluesky: BKPO02, BKPO03, BKPO07, BKPO08, BKPO09, BKPO10 (date, text, type, likes, replies, reposts)
   Compare only posts that are at least 3 days old: top 3 and bottom 3 per network. Look for patterns in topic type, region, hook style (number, record, question, "first"), title wording, Short length and posting day. Append a dated section with 3–5 short findings to automation/learnings.md (create it if missing; keep the file under about 60 lines by condensing older sections) and use them when picking items (step 2) and writing hooks, titles and texts (steps 2 and 5). The rules above always win over findings. Do not change the posting times on your own; only suggest a time change to Lars if at least 4 weeks of data clearly point to it. With little data (new channel, a few hundred views) treat findings as hints, not rules. If analytics are empty or fail, write that in learnings.md and continue.
2. Pick the items (one per day), mixed by country/region and type, following the rules. Research each with web search; write the JSON in the exact format of the existing items (look at the two newest ones).
3. Photos: search with `python3 commons_search.py "<query>" 10` (prints file, size, licence, author). Wikimedia sometimes answers 429 (rate limit): wait 30–60 s and retry; if a file still fails, pick another free photo or a map (see existing JSONs with "map"). Never use a photo without a known free licence.
3b. Styles: `python3 assign_styles.py beer- <slugs in schedule order> <offset>` with offset = number of beer JSONs that already have a "style" (copy assign_styles.py from the football repo pattern if missing; it is a small helper that writes "style" into the JSONs).
4. Build every item. Make a contact sheet of the Short stills and look at it: text must fit, nothing cut off, credits readable, logo correct. Fix and rebuild if needed.
5. Write automation/texts-beers-week<N>.md (N = next number) in the format of the newest one, sections in schedule order.
6. Independent check: start a separate sub-agent (Agent tool) that verifies every fact, number, name, credit, alt text (must match what the image shows) and rule against sources and reports exact fixes. Apply the fixes, rebuild changed items.
7. Commit and push (git add the new JSONs, texts, media/<slug>/ files). Wait about 3 minutes for GitHub Pages; check one media URL is reachable through the browser-free path (if Metricool says "not publicly accessible", wait and retry).
8. make_calls.py, then createScheduledPost for every payload (blogId 8600577). Afterwards getScheduledPosts for the planned range: exactly 5 PENDING posts per day, no errors. Fix anything missing. Before scheduling, check that every Bluesky and Pinterest payload has a filled mediaAltText. If Metricool rejects alt text on a video post, schedule that post again without mediaAltText and log it.
9. Overview image media/week-<monday>.jpg (one row per day: date + post-1..4) and append a line to automation/runlog.md (range, items, Metricool result, check result, the main findings from step 1b). Commit and push.
10. Message to Lars in German (SendUserMessage, and the same as the final answer): "Beers of the World (beers_oftheworldX): Woche <Datum>–<Datum> eingeplant" + per day one line (Tag, Thema, Land) + one line what the independent check changed + one line "Was die Zahlen zeigen" (best Short of the last weeks and what this week does differently because of it). Do NOT send any files (no SendUserFile, no downloads – Lars 18.12.2026); overview image and texts stay in the repository. Say that he can write in the chat until the day before if something should be changed or removed. NO push notification, no e-mail (Lars does not want notifications).
11. If something fails twice, skip only that day, log it and tell Lars which day is missing.
