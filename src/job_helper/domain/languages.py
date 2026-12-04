from job_helper.domain.text_match import contains_term

LANGUAGE_NAMES: dict[str, tuple[str, ...]] = {
    "spanish": ("spanish", "español", "espanol", "castellano"),
    "english": ("english", "inglés", "ingles"),
    "french": ("french", "francés", "frances", "français"),
    "german": ("german", "alemán", "aleman", "deutsch"),
    "portuguese": ("portuguese", "portugués", "portugues"),
    "italian": ("italian", "italiano"),
    "dutch": ("dutch", "neerlandés", "neerlandes", "nederlands"),
    "catalan": ("catalan", "catalán"),
}


def mentions_unaccepted_language(text: str, accepted: tuple[str, ...]) -> bool:
    accepted_keys = {normalize_key(item) for item in accepted}
    allowed_names: set[str] = set()
    for key, names in LANGUAGE_NAMES.items():
        if key in accepted_keys or any(normalize_key(name) in accepted_keys for name in names):
            allowed_names.update(normalize_key(name) for name in names)
            allowed_names.add(key)
    for names in LANGUAGE_NAMES.values():
        for name in names:
            if normalize_key(name) in allowed_names:
                continue
            if contains_term(text, name):
                return True
    return False


def normalize_key(value: str) -> str:
    return value.casefold().strip()
