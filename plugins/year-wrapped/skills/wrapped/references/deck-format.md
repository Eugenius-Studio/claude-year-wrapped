# Deck format (`wrapped.json`)

One file drives both the carousel and the stories.

```json
{
  "year": 2026,
  "handle": "@yourhandle",
  "tag": "Claude Wrapped 2026",
  "theme": "bold",
  "slides": [ { "type": "cover", "...": "..." } ]
}
```

`handle` and `tag` are the two small footer texts. `theme` is a name in `themes/` or a path to a theme file.

## Fields every slide can have

| Field | What it does |
|---|---|
| `type` | one of the types below |
| `kicker` | small label at the top, shown in capitals ("Month by month") |
| `sub` | a sentence under the main content |
| `footnote` | small quiet line at the bottom; use it to say what a number counts or from which date |
| `surface` | 0, 1 or 2: which of the theme's color sets to use. Leave it out and the slides rotate on their own |

In `title`, `text`, `label`, `sub` and `body`, wrap words in `*asterisks*` to color them with the accent. Keep an accent to one short run per slide.

Text that does not fit is shrunk. If a slide looks small, it has too many words.

## Slide types

### `cover`
```json
{"type": "cover", "kicker": "Claude Wrapped", "title": "2026",
 "sub": "My year of building with Claude Code, counted."}
```
`title` is set very large; keep it to the year or two short words.

### `number`
One big number with what it counts.
```json
{"type": "number", "kicker": "Prompts", "lead": "This year I typed",
 "value": 2324, "label": "prompts into Claude Code",
 "sub": "Counted from Feb 19 to Dec 3.",
 "stats": [{"value": "13", "label": "days in a row, my longest streak"}]}
```
- `value`: a number counts up in the video. A string ("cd", "11 am") is shown as is.
- `prefix`, `suffix`: around a numeric value ("$", "%", "h").
- `compact`: true turns 7772159 into 7.8M.
- `stats`: up to three small numbers under the main one. Their `value` is text, so format it yourself ("7.8M", "91%").

### `columns`
Vertical columns: 12 months, 24 hours or 7 weekdays.
```json
{"type": "columns", "kicker": "Month by month", "title": "My busiest month was *July*",
 "values": [0, 224, 282, 143, 81, 63, 348, 338, 343, 224, 262, 16],
 "labels": ["J","F","M","A","M","J","J","A","S","O","N","D"],
 "sub": "348 prompts in July."}
```
The tallest column is in the accent color with its value above it; set `highlight` (index from 0) to pick another. For 24 hours, label only a few columns and leave the rest as empty strings: `"12a"` at index 0, `"6a"` at 6, `"12p"` at 12, `"6p"` at 18.

### `bars`
A ranking, up to six rows.
```json
{"type": "bars", "kicker": "Tools", "title": "What Claude reached for",
 "items": [{"label": "Terminal commands", "value": 3980, "display": "3,980"}],
 "footnote": "Tool calls counted from Oct 10."}
```
`display` is the text shown at the right; without it the value is shown in compact form (4K).

### `list`
Numbered rows with a title and a quieter second line, up to six. Made for "what I built".
```json
{"type": "list", "kicker": "What I built", "title": "Where the prompts went",
 "items": [{"title": "The mobile app", "sub": "771 prompts, 214 commits"}]}
```

### `persona`
```json
{"type": "persona", "kicker": "My Claude personality", "title": "The Polite Shipper",
 "body": "I said please or thanks in 309 prompts. My most typed phrase was \"commit and push\".",
 "traits": ["30% of prompts were questions", "Weekdays, 11 am"]}
```
`traits` are short pills, up to eight; three or four look best.

### `quote`
```json
{"type": "quote", "kicker": "The year in one line",
 "text": "I left my job in April. By December I had *two products live*.",
 "attribution": "optional small line"}
```

### `closing`
```json
{"type": "closing", "kicker": "Your turn", "title": "What does your year look like?",
 "cta": "Comment WRAPPED and I'll send you the skill that made this.",
 "sub": "optional line under the ask"}
```

## Themes

A theme is a JSON file in `themes/`:

```json
{
  "name": "mine",
  "surfaces": [
    {"bg": "#1B1A19", "panel": "#282523", "text": "#F4EFE6", "accent": "#E07A4D", "muted": "#9C958A"}
  ],
  "fonts": {
    "display": [{"file": "assets/fonts/PlayfairDisplay-Variable.ttf", "weight": 800}],
    "display_italic": [{"file": "assets/fonts/PlayfairDisplay-Italic-Variable.ttf", "weight": 800}],
    "body": [{"file": "assets/fonts/Montserrat-VariableFont_wght.ttf", "weight": 500}],
    "body_bold": [{"file": "assets/fonts/Montserrat-VariableFont_wght.ttf", "weight": 700}]
  },
  "italic_on": "edges",
  "safe": {"top": 250, "bottom": 460, "left": 60, "right": 150},
  "handle": "@yourhandle"
}
```

- `surfaces`: one to four color sets. Slides rotate through them so the deck has rhythm. `bg` is the slide background, `panel` the card color when laid over footage, `muted` is for small labels. Check that `text`, `accent` and `muted` are all readable on `bg`.
- `graphics`: `"bands"` adds loud pattern strips (stripes, checks, waves, zigzags, discs) along the bottom of each carousel slide and the top and bottom of each story, where they scroll slowly. `"none"`, the default, leaves slides flat. Each surface can name two `shapes` colors for its bands: `"shapes": ["#FF4FA3", "#5B3DF5"]`. Bands are not drawn over footage.
- `rotation`: the order surfaces are used in, by index, for example `[0, 1, 2, 3, 2, 0, 3, 1]`. Leave it out for a calm dark, light, dark, accent rhythm.
- `fonts`: each role is a list tried in order, so a system font can come first with a bundled one as fallback. Paths are relative to the skill folder or absolute. `weight` applies to variable fonts; `index` picks a face inside a `.ttc`.
- `italic_on`: `"edges"` sets the display font in italic on the first, middle and last slide only; `"all"` or `"none"` are the other choices.
- `safe`: pixels of a 1080x1920 story covered by the app's own buttons. Content stays inside.

Three themes ship: `bold` (the default; Montserrat Black, bands), `ember` and `cupsofcode` (both Playfair Display for headings, flat).

The bundled fonts (Montserrat, Playfair Display) are under the SIL Open Font License.
