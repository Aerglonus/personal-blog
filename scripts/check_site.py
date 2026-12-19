"""Check production output without a web server or third-party packages."""
import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

root = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
errors = set()
origin = "https://lonusu.com/"


def check_link(source, url):
    target = urlsplit(urljoin(urljoin(origin, source), url))
    if target.hostname != "lonusu.com":
        return
    path = (root / unquote(target.path).lstrip("/")).resolve()
    if not path.is_relative_to(root):
        errors.add(f"{source}: outside output directory {url}")
        return
    if path.is_dir():
        path /= "index.html"
    if not path.is_file():
        errors.add(f"{source}: missing {url}")


class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        url = fields.get("href") or fields.get("src")
        if url:
            check_link(self.source, url)
        if tag == "a" and url:
            self.links.add(url)
        if tag == "meta" and fields.get("http-equiv") == "refresh":
            self.redirect = fields["content"].split("=", 1)[-1]
            check_link(self.source, self.redirect)


def inspect(route):
    parser = Links()
    parser.source = route
    parser.links = set()
    parser.redirect = None
    parser.feed((root / route / "index.html").read_text(encoding="utf8"))
    parser.close()
    return parser


def xml(path, tag):
    tree = ElementTree.parse(root / path)
    if tree.getroot().tag.split("}")[-1] != tag:
        errors.add(f"Unexpected root element in {path}")
    for node in tree.findall(".//{*}loc"):
        check_link(path, node.text)
    return tree


sitemap = xml("sitemap.xml", "sitemapindex")
for prefix, language in [("", "en"), ("ko/", "ko")]:
    submap = language + "/sitemap.xml"
    if not any(
        loc.text == origin + submap for loc in sitemap.findall(".//{*}loc")
    ):
        errors.add(f"Missing sitemap entry for {language}")
    xml(submap, "urlset")
    xml(prefix + "index.xml", "rss")
    inspect(prefix)
    inspect(prefix + "archives/")
    search = inspect(prefix + "search/")
    posts = json.loads((root / prefix / "search/index.json").read_text(encoding="utf8"))
    paths = set()
    for post in posts:
        path = post["permalink"]
        if not path.startswith("/" + prefix + "p/") or not post["title"] or not post["content"] or "tags" not in post:
            errors.add(f"Invalid {language} search record: {path}")
            continue
        paths.add(path)
        check_link(search.source, path)
        if (root / path.strip("/") / "index.html").is_file():
            inspect(path.lstrip("/"))
    rows = {url for url in search.links if url.startswith("/" + prefix + "p/")}
    if not paths or paths != rows or len(paths) != len(posts):
        errors.add(f"{language} search rows and JSON disagree: {paths ^ rows}")
    for alias in ("extract-data", "migrate-from-ghost", "migrate-from-jekyl",
                  "wsl2-mounting-drive", "migrate-from-gist"):
        route = prefix + "p/" + alias + "/"
        redirect = inspect(route).redirect
        if not redirect or urlsplit(redirect).path not in paths:
            errors.add(f"Invalid alias: {route}")
    print(f"{language}: {len(paths)} indexed posts")

if (root / "agents/index.html").exists():
    errors.add("Agent instructions leaked into the published site")

if errors:
    sys.exit("\n".join(sorted(errors)))
print("Pages, internal links, search, post aliases, RSS and sitemaps passed.")
