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

## Support this

I left my job this year and I don't have an income right now. If Year Wrapped made you smile or gave you something to post, I'd appreciate a sponsorship on GitHub. Any amount helps.

<a href="https://github.com/sponsors/AidaIssayeva"><img src="https://img.shields.io/badge/Sponsor-%E2%9D%A4-ea4aaa?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="Sponsor AidaIssayeva on GitHub" height="32"></a>

## Fonts

Montserrat (the default look) and Playfair Display (the two serif themes), under the SIL Open Font License. The license texts are in `plugins/year-wrapped/skills/wrapped/assets/fonts/`.

## License

MIT. See [LICENSE](LICENSE).
