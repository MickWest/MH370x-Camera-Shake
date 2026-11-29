#!/usr/bin/env bash
# Hide a comment from a new account when it links a download. Called by .github/workflows/hide-download-links.yml.
# A known campaign posts fake "fix" comments on GitHub issues that link an archive with password-stealing malware.
# Environment: BODY (the comment), LOGIN (its author), NODE_ID (the comment's node ID), ISSUE, REPO, GH_TOKEN,
# DRY_RUN ("true": report only), MAX_AGE_DAYS (default 60: an account younger than this is "new").
set -euo pipefail
MAX_AGE_DAYS=${MAX_AGE_DAYS:-60}

# File hosts and link shorteners often used for such downloads, and file types that can carry a program.
HOSTS='mediafire\.com|mega\.(nz|io)|gofile\.io|pixeldrain\.com|anonfiles|file\.io|transfer\.sh|wetransfer\.com|we\.tl'
HOSTS="$HOSTS"'|sendspace\.com|dropbox\.com|drive\.google\.com|1drv\.ms|onedrive\.live\.com|box\.com'
HOSTS="$HOSTS"'|bit\.ly|tinyurl\.com|t\.ly|is\.gd|cutt\.ly|rb\.gy|shorturl\.at|rebrand\.ly'
EXT='\.(zip|rar|7z|exe|msi|scr|bat|cmd|ps1|vbs|jar|apk|dmg|pkg|iso|lnk|dll)([?#/]|$)'

links=$(printf '%s' "$BODY" | grep -oiE 'https?://[^][:space:]()<>"]+' || true)
hit=$(printf '%s\n' "$links" | grep -iE "($HOSTS)|$EXT" | head -1 || true)
if [ -z "$hit" ]; then
    echo "no download link: no action"
    exit 0
fi
echo "download link: $hit"

created=$(gh api "users/$LOGIN" --jq .created_at 2>/dev/null || true)
age=$(python3 -c '
import datetime, sys
c = sys.argv[1]
if not c:
    print(0)
else:
    c = datetime.datetime.fromisoformat(c.replace("Z", "+00:00"))
    print((datetime.datetime.now(datetime.timezone.utc) - c).days)' "$created")
echo "account $LOGIN created ${created:-unknown}: $age days old (new below $MAX_AGE_DAYS)"
if [ "$age" -ge "$MAX_AGE_DAYS" ]; then
    echo "account is not new: no action"
    exit 0
fi
if [ "$DRY_RUN" = "true" ]; then
    echo "dry run: this comment would be hidden"
    exit 0
fi

hidden=$(gh api graphql -f query='query($id: ID!) { node(id: $id) { ... on Minimizable { isMinimized } } }' \
    -f id="$NODE_ID" --jq .data.node.isMinimized)
if [ "$hidden" = "true" ]; then
    echo "already hidden: no action"
    exit 0
fi
gh api graphql -f query='mutation($id: ID!) { minimizeComment(input: {subjectId: $id, classifier: SPAM}) { minimizedComment { isMinimized } } }' \
    -f id="$NODE_ID" > /dev/null
gh issue comment "$ISSUE" --repo "$REPO" --body "A comment from a new account that linked a download was hidden \
automatically. **Do not download or run files linked in comments**: a known campaign posts fake fixes on GitHub that \
install password-stealing software. A maintainer will check the hidden comment. See \`CONTRIBUTING.md\`, \"Safety\"."
echo "hidden, and a warning posted"
