"""Pick the part of a source chunk that actually supports the answer."""
import re

NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def digits(text: str) -> str:
    return text.replace(",", "")


def make_snippet(text: str, answer: str, width: int = 300) -> str:
    """Centre the snippet on a figure that also appears in the answer; else show the start."""
    wanted = {digits(m.group()) for m in NUMBER.finditer(answer) if len(digits(m.group())) >= 3}
    for figure in sorted(wanted, key=len, reverse=True):  # longest figures first: most specific
        for m in NUMBER.finditer(text):
            if digits(m.group()) == figure:
                start = max(0, m.start() - width // 2)
                return ("…" if start else "") + text[start:start + width]
    return text[:width]