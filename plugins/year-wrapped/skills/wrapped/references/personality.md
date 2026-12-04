# The personality slide

One label, two or three words, and the evidence under it. It works when the person reads it and thinks "that is me", and when a stranger can see why from the numbers. It fails when it is a horoscope: flattering, vague, true of anyone.

## How to pick

Look in `stats.json` for the two or three signals where this person is far from the middle, then name the combination. Rough guide to what counts as far from the middle:

| Signal (in `claude_code` or `combined`) | Notable when | Reads as |
|---|---|---|
| `night_share` (10 pm to 5 am) | above 0.25 | night shift |
| `early_share` (5 am to 9 am) | above 0.20 | before-work builder |
| `weekend_share` | above 0.35, or below 0.10 | weekend builder, or strictly weekdays |
| `longest_streak.days` | 14 or more | daily habit |
| `active_days` vs months covered | a few very heavy days | sprinter, not a daily user |
| `avg_words_per_prompt` | above 40, or below 8 | writes briefs, or speaks in commands |
| `question_share` | above 0.35 | asks before telling |
| `corrections` / prompts | above 0.03 | pushes back on the agent |
| `polite_prompts` / prompts | above 0.10 | says please |
| `images_pasted` | hundreds | shows instead of describing |
| top tools (session files) | browser, terminal, subagents dominating | what kind of work it was |
| `top_phrases` | a phrase repeated dozens of times | their catchphrase |
| number of projects with real volume | one, or many | one long build, or many small ones |

## Writing it

- **Title**: "The" plus two words is plenty: The Night-Shift Builder, The Polite Shipper, The One-Line Commander, The Screenshot Debugger, The Weekend Founder. Make one up that fits the data instead of forcing these.
- **Body**: two or three short sentences, each carrying a number from `stats.json`. The numbers are what make it land.
- **Traits**: three or four pills, each one fact ("30% of prompts were questions").
- Kind, with a little teasing. Nothing about the person's worth, health or habits they did not choose to share. A late-night share is "night shift", never a comment on sleep.
- A catchphrase goes on the slide only if the person has seen it and it gives away nothing private.

Offer two labels when showing the deck text and let the person pick.
