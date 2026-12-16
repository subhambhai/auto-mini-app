import json
import random
import requests
import feedparser
from bs4 import BeautifulSoup
from urllib.parse import urljoin

TARGET_URL = "https://letsporn.com/rss"
MY_CUSTOM_LINK = "https://videy-files.blogspot.com/"
DEFAULT_IMAGE = "https://placeholder.com"

with open("posts.json", "r", encoding="utf-8") as f:
    saved_posts = json.load(f)

saved_titles = [post["title"] for post in saved_posts]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

response = requests.get(TARGET_URL, headers=headers, timeout=15)
feed = feedparser.parse(response.content)
all_fetched_posts = []

# ১. RSS ফিড থেকে সব পোস্ট সংগ্রহ করা
if len(feed.entries) > 0:
    for entry in feed.entries:
        title = entry.title.strip()
        image_url = DEFAULT_IMAGE
        if "media_content" in entry and len(entry.media_content) > 0:
            image_url = entry.media_content[0].get("url", DEFAULT_IMAGE)
        elif "media_thumbnail" in entry and len(entry.media_thumbnail) > 0:
            image_url = entry.media_thumbnail[0].get("url", DEFAULT_IMAGE)

        all_fetched_posts.append({
            "title": title,
            "image": image_url,
            "link": MY_CUSTOM_LINK
        })

# ২. RSS না থাকলে সাধারণ HTML পেজ থেকে সব পোস্ট সংগ্রহ করা
else:
    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.find_all(["article", "div"], class_=lambda c: c and any(k in c.lower() for k in ["post", "item", "card", "entry", "article", "news"]))
    if not cards:
        cards = soup.find_all("a")

    for item in cards:
        img_tag = item.find("img")
        if not img_tag:
            continue
        img_src = img_tag.get("data-src") or img_tag.get("src") or ""
        if not img_src or any(x in img_src.lower() for x in ["logo", "icon", "avatar", "svg"]):
            continue
        image_url = urljoin(TARGET_URL, img_src)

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
                "link": MY_CUSTOM_LINK
            })

# ডুপ্লিকেট বাদ দিয়ে ইউনিক লিস্ট তৈরি
unique_fetched = []
seen = set()
for p in all_fetched_posts:
    if p["title"] not in seen:
        seen.add(p["title"])
        unique_fetched.append(p)

# অব্যবহৃত পোস্টগুলো আলাদা করা
unused_posts = [p for p in unique_fetched if p["title"] not in saved_titles]

# প্রতিবার ২ থেকে ৩টি পোস্ট বাছাই করার সংখ্যা ঠিক করা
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
    # নির্বাচিত পোস্টগুলো আগে থেকে থাকলে পুরনো জায়গা থেকে সরিয়ে একদম ওপরে নতুনভাবে বসানো
    selected_titles = {p["title"] for p in selected_posts}
    saved_posts = [p for p in saved_posts if p["title"] not in selected_titles]
    
    for post in selected_posts:
        saved_posts.insert(0, post)

    with open("posts.json", "w", encoding="utf-8") as f:
        json.dump(saved_posts[:50], f, ensure_ascii=False, indent=2)
        
