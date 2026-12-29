from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

root = Path(__file__).resolve().parents[1] / "public"
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.ids = set()
        self.links = []
    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        self.links.extend(attrs[key] for key in ("href", "src") if key in attrs)
        if tag == "img":
            assert "alt" in attrs, "All images need alt attributes."
page = Page()
html = (root / "index.html").read_text(encoding="utf-8")
page.feed(html)
for tag in ("html", "title", "header", "main", "h1", "footer"):
    assert tag in page.tags, f"Missing semantic element: {tag}"
assert page.tags.count("h1") == 1
assert "concept stage" in html.lower() and "non-operational" in html.lower()
for link in page.links:
    parsed = urlsplit(link)
    if not parsed.scheme and not parsed.netloc:
        if parsed.path:
            assert (root / parsed.path).is_file(), f"Missing asset: {link}"
        elif parsed.fragment:
            assert parsed.fragment in page.ids, f"Missing anchor: {link}"
assert "<svg" in (root / "logo.svg").read_text(encoding="utf-8")
print("Static page structure and local assets passed.")
