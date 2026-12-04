---
name: wrapped
description: Make a "Claude Wrapped" year-end recap from the person's own Claude usage - prompts typed, active days, streaks, busiest month and hour, top tools and models, what they built, a personality label and one line about the year - as an Instagram carousel (1080x1350 PNG slides) and vertical 9:16 story videos (animated stat cards, or cards laid over their own footage). Reads only local data (Claude Code history and session files, plus an optional claude.ai export) and sends nothing anywhere. Use whenever someone asks for a Claude wrapped, year in review, year-end recap, "my year with Claude", "my Claude stats", "how much did I use Claude this year", a Spotify-Wrapped-style post about their AI or coding year, or a shareable carousel, story or reel of their Claude Code numbers, even if they never say "wrapped".
---

# Claude Wrapped

Turn a year of someone's Claude usage into something they would post: a carousel for the Instagram feed and short vertical videos for stories. The numbers come from files already on their machine. The work is in choosing which numbers are worth a slide, saying exactly what each one counts, and keeping private things off the slides.

Scripts are in `scripts/` next to this file. They need Python 3.9+ with the Pillow imaging library, and ffmpeg for the videos. Nothing makes a network call. No font files are included: the slides use Montserrat when the person has it installed and a heavy system font otherwise, so the type can look a little different from one computer to the next.

## The flow

1. **Collect** the stats into `stats.json`.
2. **Ask** the few things the data cannot tell you.
3. **Write the deck** (`wrapped.json`) and show its text to the person before rendering.
4. **Render** the carousel and the stories, look at them yourself, then hand them over.

Put everything in one output folder. Ask where, or default to `~/claude-wrapped-<year>/`.

## 1. Collect

```bash
python3 scripts/collect.py --out <folder>/stats.json --year 2026 [--export <claude.ai export zip or folder>]
```

It reads three places inside `~/.claude` and, if given, a claude.ai export:

| Source | What it gives | How far back |
|---|---|---|
| `history.jsonl` | every prompt typed in Claude Code: counts by month, hour and weekday, streaks, projects, common phrases | usually the whole year |
| `projects/**/*.jsonl` | full sessions: tools, models, tokens, files edited, subagents, active hours | often only the last weeks, because old session files get cleaned up |
| `stats-cache.json` | daily totals Claude Code saved earlier | may stop months ago |
| claude.ai export | chats from the web and phone apps: conversations, messages, titles | whatever the export holds |

Which sources matter depends on the person:

- **They use Claude Code** (the terminal, or the Code tab of the desktop app): `~/.claude` has their year. The claude.ai export is an optional extra; mention it once and do not make them wait for it.
- **They only chat with Claude in the app or on the phone**: there is nothing useful on their machine, and the export is the whole wrapped. Walk them through it in plain words: in claude.ai open Settings, then Privacy, then Export data; a download link arrives by email, often within minutes but sometimes hours; give Claude the zip without unzipping it. If `collect.py` says it found no activity, this is the person you are talking to.

Read `stats.json` after it is written. Read its `notes` first: they say which numbers cover only part of the year.

### Say what every number counts

The sources reach back different distances, so "tool calls this year" may really be "tool calls since October 10". A wrapped that overstates is worse than one with smaller numbers, because the person posts it under their own name and someone will ask. For every number on a slide:

- say in plain words what it counts ("prompts typed into Claude Code", not "interactions")
- if it covers part of the year, say from when, on the slide (the `footnote` or `kicker` field is made for this)
- never add partial-year numbers to full-year ones to make a bigger total
- never invent or estimate a number that is not in `stats.json`. If something would be fun but is not there, leave it out.

## 2. Ask

Ask these together, in plain words, once. Skip any the conversation already answered.

- **Handle and look.** Their handle for the footer, and which theme. `bold` is the default: loud color blocks, heavy sans type and moving pattern bands, the look people expect from a year-end recap. `ember` (warm dark, flat slides) is quieter. Any other file in `themes/` can be used by name. If they have brand colors and fonts, copy a theme in `themes/` to a new file and change the values; see `references/deck-format.md`.
- **What they built.** Show the project list from `stats.json` (`claude_code.projects`, with prompts and commits) and ask which ones can be named, what each should be called in public, and what to leave out. Folder names are often code names, client names or employer repos. Do not put a project on a slide that they have not approved.
- **Anything off limits.** Money, health, family, job search, clients, employer. Phrases and chat titles in `stats.json` can touch all of these.
- **Footage.** Whether they want plain animated cards (no recording needed) or cards over a clip of their own.

## 3. Write the deck

Write `<folder>/wrapped.json`. The format and every slide type are in `references/deck-format.md`; read it before writing the first deck.

A carousel holds attention when each slide has one idea and the order has a shape. Which shape depends on what the person does with Claude, and the data tells you: if `stats.json` has `claude_code` with real volume, they build things; if it has only `claude_ai`, they talk to Claude in the app. Never show a chat-app user slides about tools, models, tokens or commits. Those words mean nothing to them and their data does not have them.

**Someone who builds with Claude Code**, 10 to 13 slides:

1. **Cover** - the year, one line under it.
2. **The big count** - prompts typed, with the date range.
3. **A small human detail** - the first prompt of the year, or the longest, if it is harmless.
4. **Month by month** - columns, the busiest month in the title.
5. **Days and streak** - active days, longest streak, busiest day.
6. **Hour by hour** - columns, the peak hour in the title.
7. **What I built** - the approved list.
8. **Tools** - what Claude reached for most (rename tools to plain words: "Bash" is "terminal commands").
9. **One more big number** - tool calls, files edited, tokens.
10. **Models** - who answered.
11. **Personality** - one label and the evidence for it. See `references/personality.md`.
12. **The year in one line** - one sentence, theirs.
13. **Closing** - a question back to the viewer and one ask.

**Someone who chats with Claude in the app** (claude.ai export only), 10 to 12 slides:

1. **Cover**.
2. **The big count** - conversations started, messages sent, with the date range.
3. **What I asked about** - bars. Read `claude_ai.titles` and group the chats into five or six everyday topics ("work emails", "meal plans", "trips"), counting chats in each. This is the slide people recognise themselves in, so spend your effort here. Show the person the topics and counts before they go on a slide, and drop any topic they would not post (health, money, relationships, job search are common ones).
4. **Month by month**.
5. **Hour by hour**.
6. **Days and streak** - with files and photos shared if there are many.
7. **Longest conversation** - what it was about, in a word or two, if they approve it.
8. **What Claude helped me do** - a list of three to five outcomes in their words ("wrote the emails I was avoiding"), built from the topics. Ask them; do not guess at outcomes from titles alone.
9. **Personality**.
10. **The year in one line**.
11. **Closing**.

Someone with both sources gets the builder shape with one or two chat slides added (the topics slide is the best one to add).

Drop slides the data cannot support and do not pad.

Writing rules, because these get posted under a real name:

- First person, the way the person talks. If they have a writing-voice skill or past posts in reach, follow those.
- One idea per slide. A title someone can read in two seconds.
- Mark the one or two words that carry the slide with `*asterisks*`; they render in the accent color.
- No raw prompt text, phrases or chat titles on a slide unless the person saw that exact text and said yes.
- The closing slide asks for one thing only.

**Show the deck text before rendering.** List each slide's words in the chat and wait for a yes or edits. The "what I built" list, the personality label and the year-in-one-line are guesses about a person; they should get to correct them before they are baked into images.

## 4. Render

```bash
python3 scripts/render.py carousel --deck <folder>/wrapped.json --out <folder>/carousel
python3 scripts/render.py stories  --deck <folder>/wrapped.json --out <folder>/stories
```

- `carousel` writes `slide-01.png` and onward, 1080x1350 (Instagram's 4:5 feed size).
- `stories` writes `story-01.mp4` and onward, 1080x1920, 6 seconds each, with numbers counting up and bars growing, plus `wrapped-full.mp4` with all of them in a row (usable as a Reel). Change the length with `--seconds`.
- Both take `--theme <name or path>`; without it the deck's `theme` is used.

Story content stays inside the area Instagram's own buttons do not cover (the theme's `safe` values: 250 px top, 460 bottom, 60 left, 150 right). In the `bold` theme the pattern bands fill the space outside it and scroll slowly; in the quiet themes that space is left empty on purpose.

### Opening on a photo

```bash
python3 scripts/render.py stories --deck <folder>/wrapped.json --out <folder>/stories \
  --intro <photo> --intro-text "My 2026|with Claude,|counted." --intro-focus 0.5,0.6
```

A face in the first second holds people better than a title card. `--intro` opens the stories on the person's own photo, full screen, with a short hook line on color blocks (lines split with `|`, three short lines at most), then wipes into the first slide. It becomes `story-00.mp4` and the start of `wrapped-full.mp4`. `--intro-focus` is where the face sits in the photo, as x,y from 0 to 1; look at the photo and set it, so the crop to 9:16 keeps the face. The photo is cropped and slowly pushed in, never recolored. Offer this when the person has a photo they like; write the hook in their words.

### Footage

```bash
python3 scripts/render.py stories --deck <folder>/wrapped.json --out <folder>/stories-footage --footage <clip>
```

The clip is scaled and cropped to fill 9:16 and left otherwise untouched; each slide becomes a card over the lower part of the frame so a face in the upper half stays clear. The clip loops if it is shorter than the whole deck.

iPhone clips are often HDR, and HDR laid under graphics looks washed out. The script warns when it sees one. Convert a copy first and never change the original. On a Mac: `avconvert -s <clip.MOV> -o <clip-sdr.mov> -p Preset1920x1080 --replace` (Apple's own tone mapping); elsewhere use ffmpeg with `zscale` and `tonemap=hable`.

### Look before handing over

Open three or four of the PNGs and pull a late frame from two of the videos (`ffmpeg -ss 5 -i story-04.mp4 -frames:v 1 check.png`). Check that nothing overlaps or is cut off, that long titles did not shrink to something unreadable, and that every number matches `stats.json`. A slide with too much on it gets shrunk to fit; if it looks small, cut words in the deck and rerun instead of accepting it.

Then tell the person where the files are, which numbers cover only part of the year, and anything left out and why. Offer a caption for the post if they want one. Posting is theirs to do.

## When things are missing

- **No `~/.claude` data for the year**: say so, and offer the claude.ai export route.
- **A new user with a few weeks of data**: make a shorter deck and call it what it is ("my first six weeks with Claude").
- **Pillow missing**: point the person to Pillow's own installation page (pillow.readthedocs.io) and let them install it. **ffmpeg missing**: the carousel still works; for the videos point them to ffmpeg.org's download page or their system's package manager.
- **Another year**: `--year 2025` works for whatever the files still hold.
