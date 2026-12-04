# Year Wrapped

Your year with Claude as an Instagram carousel (1080x1350 slides) and vertical story videos (1080x1920). It reads the Claude data already on your machine, plus a claude.ai export if you give it one, and sends nothing anywhere.

## Install

In Claude Code (the terminal, or the Code tab of the Claude desktop app):

```
/plugin marketplace add Eugenius-Studio/claude-year-wrapped
/plugin install year-wrapped@year-wrapped
```

Restart Claude Code, then say: `make my Claude wrapped for 2026`

You need Python 3.9 or newer with Pillow (`python3 -m pip install pillow`), and ffmpeg for the videos (`brew install ffmpeg` on a Mac).

More in [INSTALL.txt](INSTALL.txt): what the numbers cover, how to use it if you only chat with Claude in the app, themes, and cards over your own video.

## Fonts

Playfair Display and Montserrat, under the SIL Open Font License. The license texts are in `plugins/year-wrapped/skills/wrapped/assets/fonts/`.
