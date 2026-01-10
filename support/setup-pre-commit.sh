#!/bin/bash
# Setup pre-commit hook to automatically generate RSS feed and update posts list

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
HOOK_FILE="$PROJECT_ROOT/.git/hooks/pre-commit"

# Create .git/hooks directory if it doesn't exist
mkdir -p "$PROJECT_ROOT/.git/hooks"

# Create pre-commit hook
cat > "$HOOK_FILE" << 'EOF'
#!/bin/bash
# Pre-commit hook: Generate RSS feed and update posts list

# Get the project root (parent of .git directory)
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

cd "$PROJECT_ROOT" || exit 1

# Generate RSS feed
echo "Generating RSS feed..."
python3 support/gen-rss.py || exit 1

# Update posts list
echo "Updating posts list..."
python3 support/update-posts-list.py || exit 1

# Stage the generated files
git add public/feed.xml public/index.html public/posts.html

echo "✓ Pre-commit checks passed"
EOF

# Make the hook executable
chmod +x "$HOOK_FILE"

echo "✓ Pre-commit hook installed at $HOOK_FILE"
echo ""
echo "The hook will automatically:"
echo "  1. Generate RSS feed (support/gen-rss.py)"
echo "  2. Update posts list (support/update-posts-list.py)"
echo "  3. Stage the generated files"
echo ""
echo "To remove the hook, delete: $HOOK_FILE"
