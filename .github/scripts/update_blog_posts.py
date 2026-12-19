import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

README_PATH = "README.md"
MAX_POSTS = 5
FEED_URL = "https://blog.victor.co.zm/rss.xml"  # Hashnode's GraphQL API now requires Pro


def fetch_posts():
    # Cloudflare 403s the default Python-urllib User-Agent
    req = urllib.request.Request(FEED_URL, headers={"User-Agent": "engineervix-readme-bot/1.0"})
    with urllib.request.urlopen(req, timeout=15) as response:
        root = ET.fromstring(response.read())

    posts = []
    for item in root.findall("./channel/item")[:MAX_POSTS]:
        title = item.findtext("title", "Untitled")
        url = item.findtext("link", "")
        published = item.findtext("pubDate", "")
        if published:
            date = parsedate_to_datetime(published).strftime("%b %d, %Y")
            posts.append(f"- [{title}]({url}) — {date}")
        else:
            posts.append(f"- [{title}]({url})")

    return posts


def update_readme(posts):
    with open(README_PATH, "r") as f:
        content = f.read()

    post_list = "\n".join(posts)
    replacement = f"<!-- BLOG-POST-LIST:START -->\n{post_list}\n<!-- BLOG-POST-LIST:END -->"
    new_content = re.sub(
        r"<!-- BLOG-POST-LIST:START -->.*?<!-- BLOG-POST-LIST:END -->",
        lambda _: replacement,  # callable so backslashes in titles aren't read as regex escapes
        content,
        flags=re.DOTALL,
    )

    with open(README_PATH, "w") as f:
        f.write(new_content)


if __name__ == "__main__":
    posts = fetch_posts()
    if not posts:
        print("No posts found — skipping README update.")
        sys.exit(1)
    update_readme(posts)
    print(f"Updated README with {len(posts)} posts.")
