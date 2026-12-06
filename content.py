# Content for the Monday 7 December 2026 front page.
# Every fact below was verified against live reporting on 6 Dec 2026
# (Reuters, AP, NYT, ESA, Formula1.com) and is carried in the
# Monday edition, dated 7 December 2026. Stories that broke on
# Sunday 6 December lead Monday's papers; Monday's scheduled
# openings are listed in the diary strip.

MASTHEAD = "THE WORLD TODAY"
DATELINE_LEFT = "MONDAY, 7 DECEMBER 2026"
DATELINE_RIGHT = "WORLD EDITION"

LEAD = {
    "kicker": "MIDDLE EAST \u00b7 STRAIT OF HORMUZ",
    "headline": "Five tankers ablaze in the Strait of Hormuz",
    "body": (
        "Iran said five oil tankers caught fire in the Strait of Hormuz during "
        "what its Revolutionary Guard called an illegal ship-to-ship transfer, "
        "putting the world\u2019s busiest oil waterway at the centre of a "
        "Gulf confrontation."
    ),
    "source": "Sources: Reuters \u00b7 AP \u2014 7 Dec 2026",
    "caption": "Fire on the water: tankers burn in the Strait of Hormuz. \u2014 Illustration",
}

CARDS = [
    {
        "kicker": "PAKISTAN \u00b7 BALOCHISTAN",
        "headline": "Eight hostages killed in attack on Reko Diq mine",
        "body": (
            "Militants struck the Reko Diq copper and gold project, killing "
            "eight hostages, three of them foreign nationals."
        ),
        "source": "Reuters \u2014 7 Dec 2026",
        "icon": "mine",
    },
    {
        "kicker": "ISRAEL \u00b7 GAZA",
        "headline": "Israel says Hamas military chief killed in Gaza",
        "body": (
            "Israel announced the killing as Eisenkot faced a midnight "
            "deadline to form a government."
        ),
        "source": "Reuters \u00b7 NYT \u2014 7 Dec 2026",
        "icon": "city",
    },
    {
        "kicker": "UNITED STATES \u00b7 TEXAS",
        "headline": "Army executes Fort Hood gunman by firing squad",
        "body": (
            "Nidal Hasan, convicted of the 2009 shooting that killed 13, was "
            "executed \u2014 the first since 1961."
        ),
        "source": "AP \u2014 7 Dec 2026",
        "icon": "court",
    },
    {
        "kicker": "UKRAINE \u00b7 WAR",
        "headline": "Twelve killed as Russian strikes hit cities and dam",
        "body": (
            "Attacks killed twelve and hit the Kaniv dam, while MI6 said over "
            "600,000 Russian troops have died."
        ),
        "source": "Reuters \u2014 7 Dec 2026",
        "icon": "dam",
    },
    {
        "kicker": "MARKETS",
        "headline": "Stocks slide as Bitcoin sinks below $45,000",
        "body": (
            "The S&P 500 fell 1.47% and the Nasdaq 2.37%; Bitcoin dropped to "
            "$44,341, down 25% in five days."
        ),
        "source": "Market data \u2014 7 Dec 2026",
        "icon": "chart",
    },
    {
        "kicker": "SCIENCE \u00b7 SPACE",
        "headline": "Gaia maps two billion stars in landmark release",
        "body": (
            "ESA\u2019s Gaia mission released half of its 11-year dataset \u2014 "
            "the most detailed chart of our galaxy ever made."
        ),
        "source": "ESA \u2014 7 Dec 2026",
        "icon": "stars",
    },
]

SPORT = {
    "kicker": "SPORT \u00b7 FORMULA 1",
    "headline": "Verstappen steals Abu Dhabi thriller on the penultimate lap",
    "body": (
        "Verstappen passed Piastri on lap 57 of 58 to win the finale. "
        "Antonelli is the 2026 champion."
    ),
    "source": "Formula1.com \u00b7 Reuters \u2014 7 Dec 2026",
}

DIARY = (
    "TODAY \u2014 GITEX Summit opens in Dubai \u00b7 Abu Dhabi Finance Week opens "
    "\u00b7 Telangana summit opens \u00b7 BWC session opens in Geneva"
)

BRIEFS = (
    "IN BRIEF \u2014 Gambia counts votes \u00b7 "
    "Australia\u2019s under-16 ban hits 1.5m accounts \u00b7 "
    "Tunnel fire in Fujian kills 26"
)

# Style key for every text on the page, so the font atlas generator
# renders glyphs only for the characters each style actually uses.
# (style_key, text) pairs, in reading order.
STYLE_STRINGS = (
    [("masthead", MASTHEAD), ("dateline", DATELINE_LEFT),
     ("dateline", DATELINE_RIGHT), ("kicker", LEAD["kicker"]),
     ("lead_head", LEAD["headline"]), ("lead_body", LEAD["body"]),
     ("source", LEAD["source"]), ("caption", LEAD["caption"])]
    + [(s, c[k]) for c in CARDS for (s, k) in
       (("kicker", "kicker"), ("card_head", "headline"),
        ("card_body", "body"), ("source", "source"))]
    + [("kicker", SPORT["kicker"]), ("sport_head", SPORT["headline"]),
       ("card_body", SPORT["body"]), ("source", SPORT["source"]),
       ("footer", DIARY), ("footer", BRIEFS)]
)
