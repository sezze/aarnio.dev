#!/usr/bin/env python3
"""
Generate RSS feed from blog posts.
Deterministic: same input files produce same output.
"""

import re
from datetime import datetime, timezone
from pathlib import Path
from html import escape
from html.parser import HTMLParser

class MetaParser(HTMLParser):
    """Parse HTML to extract meta tags and title."""
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.title = None
        self.in_title = False
        
    def handle_starttag(self, tag, attrs):
        if tag == 'meta':
            attrs_dict = dict(attrs)
            name = attrs_dict.get('name')
            content = attrs_dict.get('content')
            if name and content:
                self.meta[name] = content
        elif tag == 'title':
            self.in_title = True
            
    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
            
    def handle_data(self, data):
        if self.in_title:
            self.title = data.strip()

def extract_content(html_content):
    """Extract text content from article tag, excluding h1 title."""
    # Simple extraction: get text between <article class="prose"> and </article>
    match = re.search(r'<article[^>]*>(.*?)</article>', html_content, re.DOTALL)
    if match:
        content = match.group(1)
        # Remove h1 tag and its content
        content = re.sub(r'<h1[^>]*>.*?</h1>', '', content, flags=re.DOTALL)
        # Remove HTML tags, keep text
        text = re.sub(r'<[^>]+>', '', content)
        # Clean up whitespace
        text = ' '.join(text.split())
        return text[:500] + '...' if len(text) > 500 else text
    return ''

def parse_post_file(file_path):
    """Parse a post HTML file and extract metadata."""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    parser = MetaParser()
    parser.feed(content)
    
    date_str = parser.meta.get('date', '')
    if not date_str:
        return None
    
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        return None
    
    title = parser.title or Path(file_path).stem.replace('-', ' ').title()
    # Remove " - Sebastian Aarnio" suffix if present
    title = re.sub(r'\s*-\s*Sebastian Aarnio\s*$', '', title)
    
    description = extract_content(content)
    
    # Remove .html extension from link
    link_name = file_path.name.replace('.html', '')
    return {
        'title': title,
        'date': date,
        'description': description,
        'link': link_name
    }

def generate_rss(public_dir, output_file, site_url='https://aarnio.dev'):
    """Generate RSS feed XML."""
    public_dir = Path(public_dir)
    output_file = Path(output_file)
    
    # Find all HTML files in public/posts directory
    posts_dir = public_dir / 'posts'
    post_files = sorted([f for f in posts_dir.glob('*.html')], reverse=True)
    
    # Parse all posts
    posts = []
    for post_file in post_files:
        post_data = parse_post_file(post_file)
        if post_data:
            posts.append(post_data)
    
    # Sort by date, newest first (deterministic)
    posts.sort(key=lambda x: x['date'], reverse=True)
    
    # Use newest post date for lastBuildDate (deterministic)
    last_build_date = posts[0]['date'].strftime('%a, %d %b %Y 00:00:00 +0000') if posts else datetime.now(timezone.utc).strftime('%a, %d %b %Y 00:00:00 +0000')
    
    # Generate RSS XML
    rss_items = []
    for post in posts:
        pub_date = post['date'].strftime('%a, %d %b %Y 00:00:00 +0000')
        rss_items.append(f'''    <item>
      <title>{escape(post['title'])}</title>
      <link>{site_url}/{post['link']}</link>
      <description>{escape(post['description'])}</description>
      <pubDate>{pub_date}</pubDate>
      <guid isPermaLink="true">{site_url}/{post['link']}</guid>
    </item>''')
    
    rss_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Sebastian Aarnio</title>
    <link>{site_url}</link>
    <description>I help humanity understand the universe at xAI.</description>
    <language>en-us</language>
    <lastBuildDate>{last_build_date}</lastBuildDate>
{chr(10).join(rss_items)}
  </channel>
</rss>'''
    
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(rss_content)
    
    print(f"Generated RSS feed with {len(posts)} posts: {output_file}")

if __name__ == '__main__':
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    public_dir = project_root / 'public'
    output_file = project_root / 'public' / 'feed.xml'
    
    generate_rss(public_dir, output_file)
