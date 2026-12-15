def export_tokens(tokens: dict[str, str]) -> str:
    lines = [f"{name}:{value}" for name, value in sorted(tokens.items())]
    return "\n".join(lines) + "\n"
