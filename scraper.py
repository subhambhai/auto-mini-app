import json
import feedparser
from bs4 import BeautifulSoup

# নিচের ২টি লিংক আপনার নিজের মতো পরিবর্তন করুন
TARGET_RSS_URL = "https://www.pornhub.com/feed"  # টার্গেট ওয়েবসাইটের RSS লিংক (সাধারণত সাইটের শেষে /feed বা /rss থাকে)
MY_CUSTOM_LINK = "https://videy-files.blogspot.com/"     # আপনার নিজের যে লিংকটি পোস্টে বসবে
DEFAULT_IMAGE = "https://placeholder.com"

with open("posts.json", "r", encoding="utf-8") as f:
    saved_posts = json.load(f)

saved_titles = [post["title"] for post in saved_posts]
feed = feedparser.parse(TARGET_RSS_URL)

def extract_image(entry):
    if "media_content" in entry and len(entry.media_content) > 0:
        return entry.media_content[0].get("url")
    if "media_thumbnail" in entry and len(entry.media_thumbnail) > 0:
        return entry.media_thumbnail[0].get("url")
    
    html_content = ""
    if "content" in entry:
        html_content = entry.content[0].value
    elif "summary" in entry:
        html_content = entry.summary
        
    if html_content:
        soup = BeautifulSoup(html_content, "html.parser")
        img = soup.find("img")
        if img and img.get("src"):
            return img["src"]
            
    return DEFAULT_IMAGE

new_posts_added = False

for entry in feed.entries[:10]:
    title = entry.title
    if title not in saved_titles:
        image_url = extract_image(entry)
        
        post_data = {
            "title": title,
            "image": image_url,
            "link": MY_CUSTOM_LINK
        }
        saved_posts.insert(0, post_data)
        new_posts_added = True

if new_posts_added:
    with open("posts.json", "w", encoding="utf-8") as f:
        json.dump(saved_posts[:50], f, ensure_ascii=False, indent=2)
