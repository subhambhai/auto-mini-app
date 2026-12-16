import json
import random
from datetime import datetime, timezone, timedelta
import requests
import feedparser
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# এখানে কমা (,) দিয়ে আপনার দুটি RSS ফিড বা ওয়েবসাইটের লিংক রাখুন
TARGET_URLS = [
    "https://pornhub.com/feed",
    "https://letsporn.com/rss"
]

MY_CUSTOM_LINK = "https://videy-files.blogspot.com/"
DEFAULT_IMAGE = "https://placehold.co"

ist_tz = timezone(timedelta(hours=5, minutes=30))
current_time = datetime.now(ist_tz).strftime("%I:%M %p")

try:
    with open("posts.json", "r", encoding="utf-8") as f:
        saved_posts = json.load(f)
        if not isinstance(saved_posts, list):
            saved_posts = []
except Exception:
    saved_posts = []

saved_titles = [post.get("title", "") for post in saved_posts]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def get_rss_image(entry):
    if "media_content" in entry and len(entry.media_content) > 0:
        url = entry.media_content[0].get("url")
        if url:
            return url
    if "media_thumbnail" in entry and len(entry.media_thumbnail) > 0:
        url = entry.media_thumbnail[0].get("url")
        if url:
            return url
    if "enclosures" in entry and len(entry.enclosures) > 0:
        url = entry.enclosures[0].get("href") or entry.enclosures[0].get("url")
        if url:
            return url
    
    html_data = ""
    if "content" in entry:
        html_data = entry.content[0].value
    elif "summary" in entry:
        html_data = entry.summary
    if html_data:
        soup = BeautifulSoup(html_data, "html.parser")
        img = soup.find("img")
        if img and img.get("src"):
            return img["src"]
    return DEFAULT_IMAGE

all_fetched_posts = []

for url in TARGET_URLS:
    try:
        response = requests.get(url, headers=headers, timeout=15)
        feed = feedparser.parse(response.content)

        if len(feed.entries) > 0:
            for entry in feed.entries:
                title = entry.title.strip()
                image_url = get_rss_image(entry)
                all_fetched_posts.append({
                    "title": title,
                    "image": image_url,
                    "link": MY_CUSTOM_LINK,
                    "time": current_time
                })
        else:
            soup = BeautifulSoup(response.text, "html.parser")
            cards = soup.find_all(["article", "div"], class_=lambda c: c and any(k in c.lower() for k in ["post", "item", "card", "entry", "article", "news"]))
            if not cards:
                cards = soup.find_all("a")

            for item in cards:
                img_tag = item.find("img")
                if not img_tag:
                    continue
                img_src = img_tag.get("data-src") or img_tag.get("data-lazy-src") or img_tag.get("src") or ""
                if not img_src or any(x in img_src.lower() for x in ["logo", "icon", "avatar", "svg"]):
                    continue
                image_url = urljoin(url, img_src)

                title = ""
                heading = item.find(["h1", "h2", "h3", "h4", "p"])
                if heading and heading.get_text(strip=True):
                    title = heading.get_text(strip=True)
                elif img_tag.get("alt"):
                    title = img_tag.get("alt").strip()

                if title and len(title) > 10:
                    all_fetched_posts.append({
                        "title": title,
                        "image": image_url,
                        "link": MY_CUSTOM_LINK,
                        "time": current_time
                    })
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        continue

unique_fetched = []
seen = set()
for p in all_fetched_posts:
    if p["title"] not in seen:
        seen.add(p["title"])
        unique_fetched.append(p)

unused_posts = [p for p in unique_fetched if p["title"] not in saved_titles]
num_to_pick = random.randint(2, 3)
selected_posts = []

if len(unused_posts) >= num_to_pick:
    selected_posts = random.sample(unused_posts, num_to_pick)
elif len(unused_posts) > 0:
    selected_posts = unused_posts[:]
    remaining = num_to_pick - len(selected_posts)
    used_pool = [p for p in unique_fetched if p["title"] not in [x["title"] for x in selected_posts]]
    if len(used_pool) > 0:
        selected_posts.extend(random.sample(used_pool, min(remaining, len(used_pool))))
elif len(unique_fetched) > 0:
    selected_posts = random.sample(unique_fetched, min(num_to_pick, len(unique_fetched)))

if selected_posts:
    selected_titles = {p["title"] for p in selected_posts}
    saved_posts = [p for p in saved_posts if p["title"] not in selected_titles]
    for post in selected_posts:
        saved_posts.insert(0, post)
    with open("posts.json", "w", encoding="utf-8") as f:
        json.dump(saved_posts[:50], f, ensure_ascii=False, indent=2)
        
