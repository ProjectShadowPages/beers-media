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
- Never reuse an item that already exists in automation/ or media/.
- Every text carries "Enjoy responsibly"; YouTube descriptions and Pinterest also "Legal drinking age only". No calls to drink, no health claims, nothing that appeals to minors, no drinking games or excess.
- Mix of famous and unusual beers and breweries from all continents, including alcohol-free beers; focus on history, place and brewing.
- Before scheduling, check that the beer and brewery still exist under that name.

## Steps
1. Range: load the Metricool tools (ToolSearch), getScheduledPosts for blogId 8600577 from today to today+30 days. Let L = the last day that has posts. Plan the days L+1 up to and including the next Sunday (normally 7 days, Monday–Sunday). If L+1 is more than 10 days away, log "nothing to do" and stop. If a day before L is missing posts, fill that day too.
2. Pick the items (one per day), mixed by country/region and type, following the rules. Research each with web search; write the JSON in the exact format of the existing items (look at the two newest ones).
3. Photos: search with `python3 commons_search.py "<query>" 10` (prints file, size, licence, author). Wikimedia sometimes answers 429 (rate limit): wait 30–60 s and retry; if a file still fails, pick another free photo or a map (see existing JSONs with "map"). Never use a photo without a known free licence.
3b. Styles: `python3 assign_styles.py beer- <slugs in schedule order> <offset>` with offset = number of beer JSONs that already have a "style" (copy assign_styles.py from the football repo pattern if missing; it is a small helper that writes "style" into the JSONs).
4. Build every item. Make a contact sheet of the Short stills and look at it: text must fit, nothing cut off, credits readable, logo correct. Fix and rebuild if needed.
5. Write automation/texts-beers-week<N>.md (N = next number) in the format of the newest one, sections in schedule order.
6. Independent check: start a separate sub-agent (Agent tool) that verifies every fact, number, name, credit and rule against sources and reports exact fixes. Apply the fixes, rebuild changed items.
7. Commit and push (git add the new JSONs, texts, media/<slug>/ files). Wait about 3 minutes for GitHub Pages; check one media URL is reachable through the browser-free path (if Metricool says "not publicly accessible", wait and retry).
8. make_calls.py, then createScheduledPost for every payload (blogId 8600577). Afterwards getScheduledPosts for the planned range: exactly 5 PENDING posts per day, no errors. Fix anything missing.
9. Overview image media/week-<monday>.jpg (one row per day: date + post-1..4) and append a line to automation/runlog.md (range, items, Metricool result, check result). Commit and push.
10. Message to Lars in German (SendUserMessage, and the same as the final answer): "Beers of the World (beers_oftheworldX): Woche <Datum>–<Datum> eingeplant" + per day one line (Tag, Thema, Land) + one line what the independent check changed. Send the overview image and the texts file with SendUserFile. Say that he can write in the chat until the day before if something should be changed or removed. NO push notification, no e-mail (Lars does not want notifications).
11. If something fails twice, skip only that day, log it and tell Lars which day is missing.
