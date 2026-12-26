"""Check the two static pages locally and the downloaded policy."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.body = False
        self.text = []
        self.in_style = False
        self.links = set()

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "iframe", "embed", "object", "base", "link", "template", "svg"}:
            raise ValueError(f"unexpected active or embedded content: <{tag}>")
        for key, value in attrs:
            if key.startswith("on") or key in {"src", "srcset", "poster", "ping", "http-equiv", "hidden"}:
                raise ValueError(f"unexpected attribute: {key}")
            if key == "href":
                target = "".join((value or "").split()).lower()
                if tag != "a" or not target or target.startswith(("javascript:", "data:", "vbscript:")):
                    raise ValueError("unexpected link target")
                self.links.add(value)
            if key == "style":
                self.check_css(value or "")
        if tag == "body":
            self.body = True
        if tag == "style":
            self.in_style = True

    def handle_endtag(self, tag):
        if tag == "body":
            self.body = False
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.check_css(data)
        elif self.body:
            self.text.append(data)

    @staticmethod
    def check_css(css):
        if re.search(r"url\s*\(|@import|image-set\s*\(|\\|display\s*:\s*none|visibility\s*:\s*hidden", css, re.I):
            raise ValueError("unexpected CSS resource or hidden content")


def check(name, html):
    page = Page()
    page.feed(html)
    page.close()
    text = " ".join(" ".join(page.text).split())
    if not text:
        raise ValueError("empty body")
    if name == "index.html":
        if "privacy.html" not in page.links:
            raise ValueError("missing privacy link")
        return
    if not re.search(r"(?<![\w.])drive\.file(?!\w|\.\w)", text):
        raise ValueError("missing drive.file scope")
    if re.search(r"\b(?:not|never|doesn't) (?:request|use|need)\b[^.!?]*drive\.file", text, re.I):
        raise ValueError("negated drive.file scope")

    # Check known positive wording. Review new phrasings alongside the policy.
    encryption = (
        r"\b(?:writes|stores|uses) client-side encrypt(?:ed|ion)\b"
        r"|\bencrypts? (?:the |your |my )?(?:backup files|backups|files|data) "
        r"(?:locally|on (?:the|my|your) (?:device|laptop)|before upload)\b"
    )
    no_sharing = (
        r"\bno data is (?:sent to|shared with) (?:any )?third part(?:y|ies)\b"
        r"|\b(?:never shares?|do(?:es)? not share) (?:any )?data with third parties\b"
    )
    if not re.search(encryption, text, re.I) or re.search(r"\b(?:not|never) encrypt\b", text, re.I):
        raise ValueError("missing client-side encryption disclosure")
    if not re.search(no_sharing, text, re.I):
        raise ValueError("missing no-third-party-sharing disclosure")


if __name__ == "__main__":
    paths = sys.argv[1:] or ["index.html", "privacy.html"]
    for path in paths:
        try:
            check(Path(path).name, Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            sys.exit(f"{path}: {error}")
