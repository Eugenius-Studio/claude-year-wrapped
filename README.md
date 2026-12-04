# Year Wrapped

Your year with Claude as an Instagram carousel (1080x1350 slides) and vertical story videos (1080x1920). It reads the Claude data already on your machine, plus a claude.ai export if you give it one, and sends nothing anywhere.

## What you get

Story videos, 1080x1920, with numbers that count up and pattern bands that move. You can open on your own photo. This is the start of mine. [Watch the whole reel on Instagram](https://www.instagram.com/reel/Dgg8jkihaN4/), or [download the video](https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/wrapped-stories.mp4).

<a href="https://www.instagram.com/reel/Dgg8jkihaN4/"><img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/wrapped-stories.gif" width="300" alt="The first 20 seconds of the story video: a photo intro, then animated stat slides"></a>

A carousel for the feed, 1080x1350, from the same slides:

<img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-01.jpg" width="190" alt="Slide 1"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-02.jpg" width="190" alt="Slide 2"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-03.jpg" width="190" alt="Slide 3"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-04.jpg" width="190" alt="Slide 4">

<img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-05.jpg" width="190" alt="Slide 5"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-06.jpg" width="190" alt="Slide 6"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-07.jpg" width="190" alt="Slide 7"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-08.jpg" width="190" alt="Slide 8">

<img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-09.jpg" width="190" alt="Slide 9"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-10.jpg" width="190" alt="Slide 10"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-11.jpg" width="190" alt="Slide 11"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-12.jpg" width="190" alt="Slide 12"> <img src="https://raw.githubusercontent.com/Eugenius-Studio/claude-year-wrapped/main/docs/example/slide-13.jpg" width="190" alt="Slide 13">

These are my real 2026 numbers. Yours come from your own machine.

## Install

In Claude Code (the terminal, or the Code tab of the Claude desktop app):

```
/plugin marketplace add Eugenius-Studio/claude-year-wrapped
/plugin install year-wrapped@year-wrapped
```

Restart Claude Code, then say: `make my Claude wrapped for 2026`

You need Python 3.9 or newer with the [Pillow](https://pillow.readthedocs.io/en/stable/installation/basic-installation.html) imaging library, and [ffmpeg](https://ffmpeg.org/download.html) for the videos.

More in [INSTALL.txt](INSTALL.txt): what the numbers cover, how to use it if you only chat with Claude in the app, themes, and cards over your own video.

## Support this

I left my job this year and I don't have an income right now. If Year Wrapped made you smile or gave you something to post, I'd appreciate a sponsorship on GitHub. Any amount helps.

<a href="https://github.com/sponsors/AidaIssayeva"><img src="https://img.shields.io/badge/Sponsor-%E2%9D%A4-ea4aaa?style=for-the-badge&logo=githubsponsors&logoColor=white" alt="Sponsor AidaIssayeva on GitHub" height="32"></a>

## Font

No font files are included. The examples above use [Montserrat](https://fonts.google.com/specimen/Montserrat). If you install it (Black, ExtraBold and SemiBold), your slides use it too; otherwise they use a heavy font that comes with your system.

## License

MIT. See [LICENSE](LICENSE).
