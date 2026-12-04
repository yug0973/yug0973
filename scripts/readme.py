"""Writes README.md: every image, its light-theme twin and its alt text in one place.

    python scripts/readme.py

The skills alt text comes from build.py's ARSENAL, so the words always match the sheet.
"""
from pathlib import Path

from build import describe

ROOT = Path(__file__).resolve().parent.parent
GH = "https://github.com/yug0973"
EMAIL = "yugbrahmbhatt000@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/yug-brahmbhatt-b866bb285/"

CARDS = [  # (asset, link, alt): the same facts as render/card.html
    ("card-1", f"{GH}/analytics-engine",
     "Analytics Engine, JavaScript: events go through Kafka into PostgreSQL and Redis, with live metrics and alerts over WebSockets."),
    ("card-2", f"{GH}/ai-mentor",
     "AI Mentor, TypeScript and Python: an LLM interview finds your level, then builds a roadmap with weekly reviews and daily nudges."),
    ("card-3", "https://github.com/Neverfinished005/autonomous-security-platform/pull/1",
     "AUTOSP, TypeScript and Python: I built the platform's dashboard UI and GitHub sign-in in pull request 1, and its landing page."),
    ("card-4", f"{GH}/SmartDemand",
     "SmartDemand, TypeScript and Python: forecasts demand from a sales CSV with seasonal and festival factors, and plans production."),
    ("card-5", f"{GH}/Expense-Tracker-App",
     "Expense Tracker, Dart and Flutter: an app that tracks expenses and savings, and works out what you can really spend."),
]


def pic(name, alt, width="100%", ext="webp"):
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.{ext}"/>'
            f'<img src="assets/{name}.{ext}" width="{width}" alt="{alt}"/></picture>')


def card(asset, link, alt):
    return f'<a href="{link}">{pic(asset, alt, "32%")}</a>'


def main():
    hero = pic("hero", "YUG in liquid-chrome letters on a mirror, ringed by a band of metal. Full-stack developer, open to "
                       "software engineering internships. Frontend: React, Next.js, Tailwind, Three.js. Backend: Node.js, "
                       "Python, PostgreSQL, Kafka. AI and ML: LLM APIs, pandas, NumPy.")
    city = pic("city", "My contributions over the last year as a city of chrome pillars, one pillar per day and taller on busier "
                       "days, with the year's total. Rebuilt every day by a GitHub Action.")
    buttons = (f'<a href="mailto:{EMAIL}">{pic("btn-mail", f"Email me at {EMAIL}", "49%")}</a> '
               f'<a href="{LINKEDIN}">{pic("btn-in", "Connect with me on LinkedIn", "49%")}</a>')
    md = f"""<div align="center">

{hero}

**Final-year B.Tech CSE student, graduating in 2027.** I build full-stack web apps with React, Node.js and Python, and add LLM features where they help.<br/>
My strongest project is [Analytics Engine]({GH}/analytics-engine): events flow through Kafka into PostgreSQL and Redis, and a React dashboard shows live metrics and alerts over WebSockets.<br/>
**Open to software engineering internships.** [Email](mailto:{EMAIL}) · [LinkedIn]({LINKEDIN})

{" ".join(card(*c) for c in CARDS[:3])}<br/>
{" ".join(card(*c) for c in CARDS[3:])}

<br/>

{pic("sheet-arsenal", "Skills, all used in my repos. " + describe(), ext="svg")}

<br/>

{city}

<br/>

{buttons}

</div>
"""
    (ROOT / "README.md").write_text(md, encoding="utf-8")
    print("README.md", len(md), "bytes")


if __name__ == "__main__":
    main()
