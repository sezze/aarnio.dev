#!/usr/bin/env python3
"""
Update posts list in index.html and posts/index.html.
Populates <ul> with posts sorted by date (newest first).
"""

import re
from datetime import datetime
from pathlib import Path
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
    
    title = parser.title or file_path.stem.replace('-', ' ').title()
    # Remove " - Sebastian Aarnio" suffix if present
    title = re.sub(r'\s*-\s*Sebastian Aarnio\s*$', '', title)
    
    return {
        'title': title,
        'date': date,
        'filename': file_path.name
    }

def update_posts_list(public_dir, index_file, is_posts_page=False):
    """Update the posts list in an HTML file."""
    public_dir = Path(public_dir)
    index_file = Path(index_file)
    
    # Find all HTML files in public/posts directory
    posts_dir = public_dir / 'posts'
    post_files = [f for f in posts_dir.glob('*.html')]
    
    # Parse all posts
    posts = []
    for post_file in post_files:
        post_data = parse_post_file(post_file)
        if post_data:
            posts.append(post_data)
    
    # Sort by date, newest first (deterministic)
    posts.sort(key=lambda x: x['date'], reverse=True)
    
    # Read the index file
    with open(index_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Limit posts for home page
    if not is_posts_page:
        display_posts = posts[:2]
    else:
        display_posts = posts
    
    # Generate the list items
    list_items = []
    for post in display_posts:
        # Remove .html extension from filename
        post_name = post['filename'].replace('.html', '')
        # Links are always relative to root now
        link = post_name
        list_items.append(f'        <li><a href="{link}">{post["title"]}</a></li>')
    
    list_content = '\n'.join(list_items)
    
    # For home page, always add the "More" link
    if not is_posts_page:
        list_content += '\n        <li><a href="posts">More</a></li>'
    
    # Replace the <ul> content
    # Match <ul>...</ul> but be careful with nested content
    pattern = r'(<ul>)(.*?)(</ul>)'
    
    def replace_ul(match):
        return f'{match.group(1)}\n{list_content}\n      {match.group(3)}'
    
    updated_content = re.sub(pattern, replace_ul, content, flags=re.DOTALL)
    
    # Write back
    with open(index_file, 'w', encoding='utf-8') as f:
        f.write(updated_content)
    
    print(f"Updated {index_file} with {len(display_posts)} posts" + (f" (showing 2 of {len(posts)})" if not is_posts_page and len(posts) > 2 else ""))

if __name__ == '__main__':
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    public_dir = project_root / 'public'
    
    # Update home page
    update_posts_list(public_dir, public_dir / 'index.html', is_posts_page=False)
    
    # Update posts page
    update_posts_list(public_dir, public_dir / 'posts.html', is_posts_page=True)
