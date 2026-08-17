#!/usr/bin/env python3
"""
Fetch one or more URLs and extract their H2-H6 heading structure verbatim
(literal DOM text, not an LLM summary) as nested Markdown blocks.

Usage:
    python3 extract_headings.py <url1> [url2] [url3] ...

Output: a JSON array on stdout, one object per URL, in the same order as
given:
    {
      "url": "...",
      "status": "ok" | "error",
      "reason": "..."        # present when status == "error"
      "heading_count": N,    # present when status == "ok"
      "markdown": "..."      # ready-to-use "## url\n- H2: ...\n  - H3: ..." block
    }
"""
import sys
import json
import gzip
import zlib
import re
import urllib.request
import urllib.error
import urllib.parse
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor, as_completed

USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")

SKIP_TAGS = {"script", "style", "noscript", "nav", "header", "footer"}
HEADING_TAGS = {"h2", "h3", "h4", "h5", "h6"}


class HeadingExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = []          # [{"level": int, "text": str}]
        self._skip_stack = []
        self._cur_level = None
        self._cur_text = []

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self._skip_stack.append(tag)
        elif tag in HEADING_TAGS and not self._skip_stack:
            self._cur_level = int(tag[1])
            self._cur_text = []

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS and self._skip_stack and self._skip_stack[-1] == tag:
            self._skip_stack.pop()
        elif tag in HEADING_TAGS and self._cur_level == int(tag[1]):
            text = " ".join("".join(self._cur_text).split())
            if text:
                self.headings.append({"level": self._cur_level, "text": text})
            self._cur_level = None
            self._cur_text = []

    def handle_data(self, data):
        if self._cur_level is not None and not self._skip_stack:
            self._cur_text.append(data)


def detect_encoding(raw: bytes, content_type: str) -> str:
    m = re.search(r"charset=([\w-]+)", content_type or "", re.I)
    if m:
        return m.group(1)
    head = raw[:2048]
    m = re.search(rb'charset=["\']?([\w-]+)', head, re.I)
    if m:
        return m.group(1).decode("ascii", "ignore")
    return "utf-8"


def normalize_url(url: str) -> str:
    """Percent-encode non-ASCII path/query/fragment and IDNA-encode a
    non-ASCII host, so URLs with Cyrillic (common on RU sites) don't crash
    urllib, which only accepts ASCII."""
    parts = urllib.parse.urlsplit(url)
    netloc = parts.netloc
    try:
        netloc.encode("ascii")
    except UnicodeEncodeError:
        host, sep, port = netloc.partition(":")
        netloc = host.encode("idna").decode("ascii") + sep + port
    path = urllib.parse.quote(parts.path, safe="/%:@!$&'()*+,;=")
    query = urllib.parse.quote(parts.query, safe="=&%:@!$'()*+,;")
    fragment = urllib.parse.quote(parts.fragment, safe="")
    return urllib.parse.urlunsplit((parts.scheme, netloc, path, query, fragment))


def fetch(url: str, timeout: int = 15) -> dict:
    req = urllib.request.Request(
        normalize_url(url),
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            content_type = resp.headers.get("Content-Type", "")
            encoding_header = resp.headers.get("Content-Encoding", "")
    except urllib.error.HTTPError as e:
        return {"url": url, "status": "error", "reason": f"HTTP {e.code}"}
    except urllib.error.URLError as e:
        return {"url": url, "status": "error", "reason": f"connection failed: {e.reason}"}
    except Exception as e:
        return {"url": url, "status": "error", "reason": f"fetch failed: {e}"}

    if encoding_header == "gzip":
        try:
            raw = gzip.decompress(raw)
        except Exception:
            pass
    elif encoding_header == "deflate":
        try:
            raw = zlib.decompress(raw)
        except Exception:
            pass

    charset = detect_encoding(raw, content_type)
    try:
        html = raw.decode(charset, errors="replace")
    except LookupError:
        html = raw.decode("utf-8", errors="replace")

    parser = HeadingExtractor()
    try:
        parser.feed(html)
    except Exception as e:
        return {"url": url, "status": "error", "reason": f"HTML parse failed: {e}"}

    if not parser.headings:
        # Very small body + no headings usually means JS-rendered content
        # with nothing meaningful in the server-sent HTML, or a bot-block
        # interstitial page.
        visible_len = len(re.sub(r"<[^>]+>", "", html))
        reason = ("no H2-H6 tags found in server-rendered HTML (page may be "
                   "JS-rendered or blocked bots)" if visible_len < 3000
                   else "no H2-H6 tags found on this page")
        return {"url": url, "status": "error", "reason": reason}

    return {"url": url, "status": "ok", "headings": parser.headings}


def to_markdown(url: str, headings: list) -> str:
    lines = [f"## {url}"]
    stack = []  # list of heading levels currently open, shallow to deep
    for h in headings:
        level = h["level"]
        while stack and stack[-1] >= level:
            stack.pop()
        indent = "  " * len(stack)
        lines.append(f"{indent}- H{level}: {h['text']}")
        stack.append(level)
    return "\n".join(lines)


def process(url: str) -> dict:
    result = fetch(url)
    if result["status"] == "ok":
        result["heading_count"] = len(result["headings"])
        result["markdown"] = to_markdown(url, result["headings"])
        del result["headings"]
    else:
        result["markdown"] = f"## {url}\n⚠️ Не удалось получить содержимое — {result['reason']}"
    return result


def main():
    urls = sys.argv[1:]
    if not urls:
        print("Usage: extract_headings.py <url1> [url2] ...", file=sys.stderr)
        sys.exit(1)

    results_by_url = {}
    with ThreadPoolExecutor(max_workers=min(8, len(urls))) as ex:
        futures = {ex.submit(process, u): u for u in urls}
        for fut in as_completed(futures):
            r = fut.result()
            results_by_url[r["url"]] = r

    ordered = [results_by_url[u] for u in urls]
    print(json.dumps(ordered, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
