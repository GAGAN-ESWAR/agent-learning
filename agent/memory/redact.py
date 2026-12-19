import re

# strings that have the shape of a key or a card number
KEY_SHAPES = re.compile(r"AIza[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z]{20,}|\b\d{12,19}\b")

# "<label> is/=/: <value>": the value is hidden, the label stays
LABELLED = re.compile(
    r"(password|passwd|secret|api[ _-]?key|bearer|access token|auth token)(\s*(?:is|=|:)\s*)\S+",
    re.IGNORECASE,
)


def redact(text):
    text = KEY_SHAPES.sub("[redacted]", text)
    text = LABELLED.sub(lambda m: m.group(1) + m.group(2) + "[redacted]", text)
    return text