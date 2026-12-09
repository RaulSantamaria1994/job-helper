from html.parser import HTMLParser

SKIP_TAGS = frozenset({"script", "style", "noscript"})
CONTAINER_TAGS = frozenset({"li", "article", "div", "section"})
HEADING_TAGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6"})


class HtmlNode:
    def __init__(self, tag: str, attrs: dict[str, str]) -> None:
        self.tag = tag
        self.attrs = attrs
        self.children: list[HtmlNode | str] = []
        self.parent: HtmlNode | None = None

    def append(self, child: "HtmlNode | str") -> None:
        if isinstance(child, HtmlNode):
            child.parent = self
        self.children.append(child)


class TreeBuilder(HTMLParser):
    def __init__(self, *, keep_aria_hidden: bool = False) -> None:
        super().__init__(convert_charrefs=True)
        self._keep_aria_hidden = keep_aria_hidden
        self.root = HtmlNode("document", {})
        self._stack = [self.root]
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self._skip_depth:
            self._skip_depth += 1
            return
        mapping = {key: (value or "") for key, value in attrs}
        if tag in SKIP_TAGS or _is_hidden(mapping, keep_aria_hidden=self._keep_aria_hidden):
            self._skip_depth = 1
            return
        node = HtmlNode(tag, mapping)
        self._stack[-1].append(node)
        if tag not in {"br", "img", "hr", "meta", "link", "input"}:
            self._stack.append(node)

    def handle_endtag(self, tag: str) -> None:
        if self._skip_depth:
            self._skip_depth -= 1
            return
        for index in range(len(self._stack) - 1, 0, -1):
            if self._stack[index].tag == tag:
                del self._stack[index:]
                break

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        text = data.strip()
        if text:
            self._stack[-1].append(data)


def parse_tree(html: str, *, keep_aria_hidden: bool = False) -> HtmlNode:
    builder = TreeBuilder(keep_aria_hidden=keep_aria_hidden)
    builder.feed(html)
    builder.close()
    return builder.root


def visible_text(node: HtmlNode) -> str:
    parts: list[str] = []
    _collect_text(node, parts)
    return " ".join(" ".join(parts).split())


def _collect_text(node: HtmlNode, parts: list[str]) -> None:
    for child in node.children:
        if isinstance(child, str):
            parts.append(child)
        else:
            _collect_text(child, parts)


def walk(node: HtmlNode):
    yield node
    for child in node.children:
        if isinstance(child, HtmlNode):
            yield from walk(child)


def is_heading(node: HtmlNode) -> bool:
    if node.tag in HEADING_TAGS:
        return True
    return node.attrs.get("role", "").casefold() == "heading"


def heading_level(node: HtmlNode) -> int | None:
    if node.tag in HEADING_TAGS:
        return int(node.tag[1])
    if is_heading(node):
        level = node.attrs.get("aria-level", "")
        return int(level) if level.isdigit() else 2
    return None


def href_of(node: HtmlNode) -> str | None:
    if node.tag != "a":
        return None
    href = node.attrs.get("href", "").strip()
    return href or None


def _is_hidden(attrs: dict[str, str], *, keep_aria_hidden: bool = False) -> bool:
    if "hidden" in attrs:
        return True
    if not keep_aria_hidden and attrs.get("aria-hidden", "").casefold() == "true":
        return True
    if attrs.get("type", "").casefold() == "hidden":
        return True
    style = attrs.get("style", "").casefold().replace(" ", "")
    return "display:none" in style
