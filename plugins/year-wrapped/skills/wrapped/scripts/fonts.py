"""Where to look for fonts when a theme does not name its own.

No font files ship with the skill. Each role is a list tried in order:
Montserrat if the person has it (dropped into assets/fonts/ or installed),
then a heavy sans that comes with the operating system.
"""

_MONTSERRAT_DIRS = [
    "assets/fonts",                              # inside the skill folder, if the person put it there
    "~/Library/Fonts", "/Library/Fonts",         # macOS
    "~/AppData/Local/Microsoft/Windows/Fonts", "C:/Windows/Fonts",
    "~/.local/share/fonts", "~/.fonts", "/usr/share/fonts/truetype/montserrat",
]


def _montserrat(weight):
    return [{"file": "%s/Montserrat-%s.ttf" % (d, weight)} for d in _MONTSERRAT_DIRS]


DEFAULT_FONTS = {
    "display": _montserrat("Black") + [
        {"file": "/System/Library/Fonts/Avenir Next.ttc", "index": 8},        # Heavy
        {"file": "/System/Library/Fonts/Supplemental/Arial Black.ttf"},
        {"file": "C:/Windows/Fonts/ariblk.ttf"},
        {"file": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"},
        {"file": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"},
    ],
    "body": _montserrat("SemiBold") + [
        {"file": "/System/Library/Fonts/Avenir Next.ttc", "index": 2},        # Demi Bold
        {"file": "/System/Library/Fonts/HelveticaNeue.ttc", "index": 0},
        {"file": "C:/Windows/Fonts/seguisb.ttf"},
        {"file": "C:/Windows/Fonts/arial.ttf"},
        {"file": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"},
        {"file": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"},
    ],
    "body_bold": _montserrat("ExtraBold") + [
        {"file": "/System/Library/Fonts/Avenir Next.ttc", "index": 0},        # Bold
        {"file": "/System/Library/Fonts/HelveticaNeue.ttc", "index": 1},
        {"file": "C:/Windows/Fonts/segoeuib.ttf"},
        {"file": "C:/Windows/Fonts/arialbd.ttf"},
        {"file": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"},
        {"file": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"},
    ],
}
DEFAULT_FONTS["display_italic"] = DEFAULT_FONTS["display"]
