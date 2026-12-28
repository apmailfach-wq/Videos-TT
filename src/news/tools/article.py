"""Print the paragraphs of news articles: python3 -I tools/article.py <url> [...]"""
import html, re, subprocess, sys
for u in sys.argv[1:]:
    s = subprocess.run(["curl", "-sL", "-m", "25", "-A", "Mozilla/5.0", u], capture_output=True, text=True, errors="ignore").stdout
    s = re.sub(r"(?is)<(script|style).*?</\1>", "", s)
    p = [html.unescape(re.sub(r"<[^>]+>", "", m)) for m in re.findall(r"(?s)<p[ >].*?</p>", s)]
    print("\n##", u, "\n", re.sub(r"\s+", " ", " ".join(x for x in p if len(x) > 60))[:2500])
