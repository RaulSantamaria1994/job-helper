import unicodedata


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    without_marks = "".join(char for char in decomposed if unicodedata.category(char) != "Mn")
    return without_marks.casefold()


def contains_term(haystack: str, term: str) -> bool:
    needle = normalize(term).strip()
    if not needle:
        return False
    hay = normalize(haystack)
    start = 0
    while True:
        index = hay.find(needle, start)
        if index == -1:
            return False
        before = hay[index - 1] if index > 0 else ""
        after_index = index + len(needle)
        after = hay[after_index] if after_index < len(hay) else ""
        if _is_boundary(before) and _is_boundary(after):
            return True
        start = index + 1


def _is_boundary(char: str) -> bool:
    if char == "":
        return True
    return not (char.isalnum())
