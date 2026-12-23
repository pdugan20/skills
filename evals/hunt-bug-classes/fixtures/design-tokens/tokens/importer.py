def import_tokens(text: str) -> dict[str, str]:
    tokens: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        name, value = line.split(":")
        tokens[name] = value
    return tokens
