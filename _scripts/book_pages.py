"""Source-backed public book pages for sitemap and local Find discovery."""
from __future__ import annotations
from collections import Counter
from html.parser import HTMLParser
import book_metadata
from search_metadata_contract import SchemaDocument
from pathlib import Path
import re
from xml.etree import ElementTree as ET

ORIGIN = "https://nolankido.com"
PERSON = ORIGIN + "/about/#nolan-kido"
UPDATED = "2026-11-29"
BOOKS = [
    {"slug": "one-workflow-at-a-time", "title": "One Workflow at a Time",
     "seo": "One Workflow at a Time: Practical AI Book | Nolan Kido",
     "description": "Nolan Kido's One Workflow at a Time examines small-business AI pilots, complete workflow costs, verification, and human approvals. Read free companion methods.",
     "book_description": "A practical guide to testing one bounded AI workflow, checking outputs and deciding whether it is useful after the full cost of review.",
     "alternate_name": "One Workflow at a Time: How Small Business Owners Can Test AI Before Spending More Time or Money",
     "interest": "technology", "modified": "2026-11-22"},
    {"slug": "how-to-play-no-limit-texas-holdem",
     "title": "How to Play No-Limit Texas Hold’em",
     "seo": "How to Play No-Limit Texas Hold’em: Book | Nolan Kido",
     "description": "About How to Play No-Limit Texas Hold’em by Nolan Kido: a beginner poker book covering rules, position, betting, ranges and decision review, with free practice.",
     "book_description": "A beginner guide to no-limit Texas Hold’em covering hand construction, betting, position, pot odds, ranges and review of decisions.",
     "interest": "poker", "modified": "2026-11-22"},
    {"slug": "ai-works-human-decides", "title": "AI Works, Human Decides",
     "seo": "AI Works, Human Decides: Book by Nolan Kido",
     "description": "Explore Nolan Kido's book AI Works, Human Decides, on delegating work, checking evidence and keeping responsibility. Try a free decision-review exercise.",
     "book_description": "A book about using AI for practical tasks while retaining human judgment, verification, and responsibility.",
     "interest": "technology", "modified": "2026-11-24"},
    {"slug": "the-definitive-guide-to-icm", "title": "The Definitive Guide to ICM",
     "seo": "The Definitive Guide to ICM: Tournament Poker Book | Nolan Kido",
     "description": "The Definitive Guide to ICM by Nolan Kido explains tournament prize equity and the Independent Chip Model. Explore a free worked poker example.",
     "book_description": "A tournament poker book about the Independent Chip Model, prize equity, and the effect of payout structures on decisions.",
     "interest": "poker", "modified": "2026-11-29"},
]

HUB_ROUTE = "/books/"
HUB_URL = ORIGIN + HUB_ROUTE
HUB_SOURCE = Path("_source/books/index.html")
HUB_OUTPUT = Path("books/index.html")
HUB_TITLE = "Books by Nolan Kido | Practical AI and Texas Hold’em"
HUB_DESCRIPTION = ("Books by Nolan Kido: AI Works, Human Decides; One Workflow at a Time; "
                   "How to Play No-Limit Texas Hold’em; The Definitive Guide to ICM.")


def route(item):
    return "/books/" + item["slug"] + "/"


def book_entity(item: dict) -> dict:
    """One reviewed work identity, separate from page copy and retail editions."""
    url = ORIGIN + route(item)
    entity = {"@type": "Book", "@id": url + "#book", "name": item["title"],
              "url": url, "description": item["book_description"],
              "author": {"@id": PERSON}}
    if item.get("alternate_name"):
        entity["alternateName"] = item["alternate_name"]
    entity["mainEntityOfPage"] = {"@id": url + "#webpage"}
    return entity


def entity_list() -> list[dict]:
    return [{"@type": "ListItem", "position": position, "item": book_entity(item)}
            for position, item in enumerate(BOOKS, start=1)]


def validate_identity_graph(document: dict) -> None:
    """Check the complete authored graph's Book nodes, not other person claims."""
    if not isinstance(document, dict) or not isinstance(document.get("@graph"), list):
        raise ValueError("Author identity graph must contain a graph list")
    works = [node for node in document["@graph"]
             if isinstance(node, dict) and node.get("@type") == "Book"]
    expected = [book_entity(item) for item in BOOKS]
    if len(works) != len(expected) or any(works.count(entity) != 1 for entity in expected):
        raise ValueError("Author identity graph must match all reviewed book entities")


# Preserve the named third-work contract for existing callers and historical tests.
THIRD_BOOK = book_entity(BOOKS[2])


class _NativeBookLinks(HTMLParser):
    """Count native anchor hrefs, excluding comments and inert HTML examples."""
    RAW_TEXT = frozenset({'title', 'textarea', 'xmp', 'iframe', 'noembed',
                          'noframes', 'plaintext'})

    def __init__(self, document):
        super().__init__(convert_charrefs=True)
        self.links = Counter()
        self._templates = 0
        self._raw_text = None
        self.feed(document)
        self.close()

    def handle_starttag(self, tag, attrs):
        if self._raw_text is not None:
            return
        if tag in self.RAW_TEXT:
            self._raw_text = tag
            return
        if tag == 'template':
            self._templates += 1
            return
        if tag != 'a' or self._templates:
            return
        hrefs = [value for key, value in attrs if key == 'href']
        if len(hrefs) > 1:
            raise ValueError('Ambiguous native link: repeated href attribute')
        if hrefs and hrefs[0] is not None:
            self.links[hrefs[0]] += 1

    def handle_endtag(self, tag):
        if self._raw_text is not None:
            if tag == self._raw_text and tag != 'plaintext':
                self._raw_text = None
            return
        if tag == 'template' and self._templates:
            self._templates -= 1


def native_links(document):
    """Return counts of exact native destinations; no guessed URL aliases."""
    return _NativeBookLinks(document).links


def published(root: Path) -> list[dict]:
    items = []
    inbound = {}
    for item in BOOKS:
        path = Path("books") / item["slug"] / "index.html"
        src = Path("_source/books") / (item["slug"] + ".html")
        source, target = root / src, root / path
        if not source.exists() and not target.exists():
            continue
        if not source.is_file() or not target.is_file():
            raise ValueError("Book page must match exact public source: " + item["slug"])
        raw = target.read_bytes()
        if source.read_bytes() != raw:
            raise ValueError("Book page must match exact public source: " + item["slug"])
        html = raw.decode("utf-8")
        url = ORIGIN + route(item)
        if html.count('<link rel="canonical" href="' + url + '">') != 1 or html.count('<meta property="og:url" content="' + url + '">') != 1:
            raise ValueError("Book canonical and Open Graph URL must match")
        if len(re.findall(r"<h1\b", html)) != 1 or 'content="noindex' in html.lower() or "—" in html:
            raise ValueError("Book must be indexable, accessible and free of em dashes")
        schemas = SchemaDocument(html).schemas
        if len(schemas) != 1:
            raise ValueError("Book must have one schema record")
        schema = schemas[0]
        book_metadata.validate(html, title=item["seo"], heading=item["title"],
                               description=item["description"], url=url, schema=schema)
        book_metadata.validate_page_identity(schema, url=url, origin=ORIGIN, author_id=PERSON)
        entity = schema.get("mainEntity", {})
        if (schema.get("@type") != "WebPage" or schema.get("url") != url or schema.get("dateModified") != item["modified"]
            or entity.get("@type") != "Book" or entity.get("@id") != url + "#book"
            or entity.get("author", {}).get("@id") != PERSON
            or schema.get("about", {}).get("@id") != url + "#book"
            or entity.get("mainEntityOfPage", {}).get("@id") != url + "#webpage"
            or entity.get("isbn") is not None or entity.get("offers") is not None or entity.get("datePublished") is not None):
            raise ValueError("Book identity or provenance schema invalid")
        if entity != book_entity(item):
            raise ValueError("Book page differs from reviewed identity: " + item["slug"])
        for link in ("index.html", "creative/index.html"):
            if link not in inbound:
                inbound[link] = native_links((root / link).read_text(encoding="utf-8"))
            if route(item) not in inbound[link]:
                raise ValueError("Book needs inbound link from " + link)
        items.append(item)
    return items

def hub_record(root: Path) -> dict | None:
    """Register an author catalog only when its full source and public page agree."""
    return _hub_record(root)


def _hub_record(root: Path, validated: list[dict] | None = None) -> dict | None:
    source, target = root / HUB_SOURCE, root / HUB_OUTPUT
    if not source.exists() and not target.exists():
        return None
    if not source.is_file() or not target.is_file():
        raise ValueError("Books catalog requires source and published HTML")
    raw = target.read_bytes()
    if not raw or source.read_bytes() != raw:
        raise ValueError("Books catalog published HTML differs from source")
    html = raw.decode("utf-8")
    if (html.count('<link rel="canonical" href="' + HUB_URL + '">') != 1
            or html.count('<meta property="og:url" content="' + HUB_URL + '">') != 1
            or len(re.findall(r'<h1\b', html)) != 1
            or len(re.findall(r'<main\b', html)) != 1
            or 'noindex' in html.lower() or '—' in html):
        raise ValueError("Books catalog requires one indexable canonical and accessible landmarks")
    metas = re.findall(r'<meta name="description" content="([^"]+)">', html)
    if len(metas) != 1 or metas[0].replace("&#x27;", "'") != HUB_DESCRIPTION:
        raise ValueError("Books catalog description must match reviewed metadata")
    schemas = SchemaDocument(html).schemas
    if len(schemas) != 1:
        raise ValueError("Books catalog requires one JSON-LD record")
    data = schemas[0]
    book_metadata.validate(html, title=HUB_TITLE, heading="Books by Nolan Kido",
                           description=HUB_DESCRIPTION, url=HUB_URL, schema=data)
    book_metadata.validate_page_identity(data, url=HUB_URL, origin=ORIGIN, author_id=PERSON)
    collection = data.get("mainEntity", {})
    items = collection.get("itemListElement", [])
    expected = published(root) if validated is None else validated
    if (len(expected) != len(BOOKS) or data.get("@type") != "CollectionPage"
            or data.get("url") != HUB_URL or data.get("@id") != HUB_URL + "#webpage"
            or data.get("description") != HUB_DESCRIPTION or data.get("dateModified") != UPDATED
            or data.get("about", {}).get("@id") != PERSON or collection.get("@type") != "ItemList"
            or collection.get("@id") != HUB_URL + "#book-list"
            or len(items) != len(expected)):
        raise ValueError("Books catalog must list the exact published author works")
    # Keep the original reader fragment, not a duplicate structured identity.
    if ("mentions" in data or items[2].get("item") != THIRD_BOOK
            or html.count('id="book-ai-works-human-decides"') != 1
            or THIRD_BOOK["description"] not in html):
        raise ValueError("Books catalog third-title provenance or anchor mismatch")
    links = native_links(html)
    for position, (entry, book) in enumerate(zip(items, expected), start=1):
        if (entry != {"@type": "ListItem", "position": position, "item": book_entity(book)}
                or links[route(book)] != 1):
            raise ValueError("Books catalog contains unsupported or duplicate work data")
        book_html = (root / "books" / book["slug"] / "index.html").read_text(encoding="utf-8")
        if HUB_ROUTE not in native_links(book_html):
            raise ValueError("Individual book pages must link back to the author catalog")
    for location in ("index.html", "creative/index.html", "about/index.html", "bio/index.html"):
        if HUB_ROUTE not in native_links((root / location).read_text(encoding="utf-8")):
            raise ValueError("Books catalog needs a native link from " + location)
    return {"route": HUB_ROUTE, "url": HUB_URL, "modified": UPDATED}


AI_HUB_ROUTE = "/books/ai/"
AI_HUB_URL = ORIGIN + AI_HUB_ROUTE
AI_HUB_SOURCE = Path("_source/books/ai.html")
AI_HUB_OUTPUT = Path("books/ai/index.html")
AI_HUB_HEADING = "AI books by Nolan Kido"
AI_HUB_TITLE = "AI Books by Nolan Kido | Practical AI and Human Judgment"
AI_HUB_DESCRIPTION = "Compare Nolan Kido’s AI books, AI Works, Human Decides and One Workflow at a Time. Learn responsible AI adoption and small-business workflow evaluation."
AI_HUB_UPDATED = "2026-11-29"
AI_BOOK_SLUGS = ("ai-works-human-decides", "one-workflow-at-a-time")


def ai_hub_expected(root: Path) -> bool:
    """A present or advertised collection must not silently disappear.

    Older isolated fixtures that contain neither collection file nor any of
    the reviewed links still have no collection. Read both authored and
    generated inbound pages so a pending source edit also triggers the guard.
    """
    if any((root / path).exists() for path in (AI_HUB_SOURCE, AI_HUB_OUTPUT)):
        return True
    for relative in (HUB_SOURCE, HUB_OUTPUT, Path('_source/home.html'),
                     Path('index.html'), Path('_source/technology/home.html'),
                     Path('technology/index.html')):
        page = root / relative
        if page.is_file() and AI_HUB_ROUTE in native_links(page.read_text(encoding='utf-8')):
            return True
    return False


def ai_hub_record(root: Path) -> dict | None:
    """Validate the AI-only collection without registering it as another Book."""
    return _ai_hub_record(root)


def _ai_hub_record(root: Path, validated: list[dict] | None = None) -> dict | None:
    source, target = root / AI_HUB_SOURCE, root / AI_HUB_OUTPUT
    if not ai_hub_expected(root):
        return None
    if not source.is_file() or not target.is_file():
        raise ValueError("AI books collection requires source and published HTML")
    raw = target.read_bytes()
    if not raw or source.read_bytes() != raw:
        raise ValueError("AI books collection published HTML differs from source")
    html = raw.decode("utf-8")
    if len(re.findall(r'<main\b', html)) != 1 or chr(0x2014) in html:
        raise ValueError("AI books collection requires one main landmark")
    schemas = SchemaDocument(html).schemas
    if len(schemas) != 1:
        raise ValueError("AI books collection requires one JSON-LD record")
    data = schemas[0]
    book_metadata.validate(html, title=AI_HUB_TITLE, heading=AI_HUB_HEADING,
                           description=AI_HUB_DESCRIPTION, url=AI_HUB_URL, schema=data)
    book_metadata.validate_page_identity(data, url=AI_HUB_URL, origin=ORIGIN, author_id=PERSON)
    works = published(root) if validated is None else validated
    by_slug = {item["slug"]: item for item in works}
    expected = [{"@type": "ListItem", "position": i, "item": book_entity(by_slug[slug])}
                for i, slug in enumerate(AI_BOOK_SLUGS, 1)]
    if (data.get("@type") != "CollectionPage" or data.get("dateModified") != AI_HUB_UPDATED
            or data.get("about") != {"@id": PERSON}
            or data.get("mainEntity") != {"@type": "ItemList", "@id": AI_HUB_URL + "#book-list",
                                         "name": AI_HUB_HEADING, "itemListElement": expected}):
        raise ValueError("AI books collection must describe only the two reviewed AI works")
    links = native_links(html)
    for slug in AI_BOOK_SLUGS:
        if links[route(by_slug[slug])] != 1:
            raise ValueError("AI books collection must link each reviewed book once")
    if HUB_ROUTE not in links:
        raise ValueError("AI books collection must link back to the complete catalog")
    for location in (HUB_OUTPUT, Path("index.html"), Path("technology/index.html")):
        if AI_HUB_ROUTE not in native_links((root / location).read_text(encoding="utf-8")):
            raise ValueError("AI books collection requires an inbound link from " + str(location))
    return {"route": AI_HUB_ROUTE, "url": AI_HUB_URL, "modified": AI_HUB_UPDATED}


def registry_records(root: Path) -> tuple[list[dict], dict | None, dict | None]:
    """Validate one fresh inventory for this operation only, with no shared cache."""
    works = published(root)
    hub = _hub_record(root, works)
    ai_hub = _ai_hub_record(root, works)
    return works, hub, ai_hub


def add_to_sitemap(root_sitemap: ET.Element, root: Path) -> None:
    # Validate every record before changing the caller's XML tree. In particular,
    # a rejected AI collection must not leave a partially appended book inventory.
    works, hub, ai_hub = registry_records(root)
    if hub is not None:
        entry = ET.SubElement(root_sitemap, "url")
        ET.SubElement(entry, "loc").text = hub["url"]
        ET.SubElement(entry, "lastmod").text = hub["modified"]
    for book in works:
        url = ET.SubElement(root_sitemap, "url")
        ET.SubElement(url, "loc").text = ORIGIN + route(book)
        ET.SubElement(url, "lastmod").text = book["modified"]
    if ai_hub is not None:
        entry = ET.SubElement(root_sitemap, "url")
        ET.SubElement(entry, "loc").text = ai_hub["url"]
        ET.SubElement(entry, "lastmod").text = ai_hub["modified"]

def find_entries(root: Path) -> list[dict]:
    works, hub, ai_hub = registry_records(root)
    entries = [{"path": route(b), "title": b["title"], "search_title": b["seo"],
                "description": b["description"], "interests": [b["interest"], "creative"],
                "home": b["interest"], "kind": "book", "date": ""}
               for b in works]
    if hub is not None:
        entries.append({"path": HUB_ROUTE, "title": "Books by Nolan Kido",
                        "search_title": HUB_TITLE, "description": HUB_DESCRIPTION,
                        "interests": ["creative", "technology", "poker"], "home": "creative",
                        "kind": "collection", "date": ""})
    if ai_hub is not None:
        entries.append({"path": AI_HUB_ROUTE, "title": AI_HUB_HEADING,
                        "search_title": AI_HUB_TITLE, "description": AI_HUB_DESCRIPTION,
                        "interests": ["technology", "creative"], "home": "technology",
                        "kind": "collection", "date": ""})
    return entries
