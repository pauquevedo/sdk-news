# The Daily Fill Rate

The SDK team's morning paper: competitors, mediation, publishers (US, EMEA, APAC, China), tech for Android, iOS,
backend and QA, DSPs and networks, a version radar of ad SDKs and the latest ad tech podcasts.

**Read it:** https://pauquevedo.github.io/sdk-news/

## How it works

```
GitHub Actions, every morning before 7:00 Berlin (.github/workflows/daily.yml)
  build/news.py      ~150 public feeds and news searches → filter → rank → one block per headline → photos
  build/radar.py     latest SDK versions (Maven, Swift Package Manager tags, pub.dev, npm)
  build/podcasts.py  latest episodes with their audio
  build/reading.py   Claude and Gemini each write a short reading per section, without seeing each other
  build/site.py      data/meta.json and feed.xml
  → commit data/ → GitHub Pages serves index.html
```

- Only headline, medium, time, link and the publisher's own photo are shown. Nothing is copied.
- The readings need two repository secrets: `ANTHROPIC_API_KEY` and `GEMINI_API_KEY`. Without them the page still works.
- Sources and filters live in `build/sources.py`.
