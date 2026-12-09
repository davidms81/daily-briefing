"""Rebuild feed.xml and index.html from episodes/*.json (one JSON per episode).

Each episode JSON: {"date": "2026-12-09", "title": ..., "description": ..., "file": "episodes/2026-12-09.mp3",
                    "bytes": 123, "duration": 1700}
Keeps only the newest KEEP episodes (older MP3s are deleted to keep the repo small).
"""
import json, os, glob, html
from datetime import datetime, timezone
from email.utils import format_datetime

BASE = "https://davidms81.github.io/daily-briefing/"
KEEP = 14
ROOT = os.path.dirname(os.path.abspath(__file__))

eps = []
for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json")), reverse=True):
    eps.append((f, json.load(open(f))))

for f, e in eps[KEEP:]:
    for p in (f, os.path.join(ROOT, e["file"])):
        if os.path.exists(p):
            os.remove(p)
eps = [e for _, e in eps[:KEEP]]

def pub(e):
    d = datetime.strptime(e["date"], "%Y-%m-%d").replace(hour=10, tzinfo=timezone.utc)  # 5am ET
    return format_datetime(d)

def dur(s):
    return f"{s // 3600:d}:{(s % 3600) // 60:02d}:{s % 60:02d}"

items = "".join(f"""
  <item>
    <title>{html.escape(e['title'])}</title>
    <description>{html.escape(e['description'])}</description>
    <pubDate>{pub(e)}</pubDate>
    <guid isPermaLink="false">daily-briefing-{e['date']}</guid>
    <enclosure url="{BASE}{e['file']}" length="{e['bytes']}" type="audio/mpeg"/>
    <itunes:duration>{dur(e['duration'])}</itunes:duration>
  </item>""" for e in eps)

feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
<channel>
  <title>The Daily Briefing</title>
  <link>{BASE}</link>
  <language>en-us</language>
  <description>A private, AI-generated morning briefing on top stories, world news, business and tech, summarised from public reporting.</description>
  <itunes:author>Daily Briefing</itunes:author>
  <itunes:image href="{BASE}cover.jpg"/>
  <itunes:explicit>false</itunes:explicit>
  <itunes:block>Yes</itunes:block>{items}
</channel>
</rss>
"""
open(os.path.join(ROOT, "feed.xml"), "w").write(feed)

rows = "".join(f'<li><a href="{e["file"]}">{html.escape(e["title"])}</a></li>' for e in eps)
open(os.path.join(ROOT, "index.html"), "w").write(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>The Daily Briefing</title>
<style>body{{font-family:system-ui,sans-serif;max-width:40rem;margin:3rem auto;padding:0 1rem;line-height:1.5}}</style>
</head><body><h1>The Daily Briefing</h1>
<p>Podcast feed: <a href="feed.xml">{BASE}feed.xml</a></p><ul>{rows}</ul></body></html>
""")
print(f"feed built with {len(eps)} episodes")
