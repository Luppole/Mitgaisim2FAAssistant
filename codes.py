"""Finds the code in an email. No Gmail here, so it is easy to test."""
import base64
import html
import re

# Words that stand next to a code, in Hebrew and in English
HINT = re.compile(r"קוד|סיסמ|אימות|code|otp|password|verification|one.?time", re.IGNORECASE)
NUMBER = re.compile(r"(?<![\d.,:/\-#])\d{4,8}(?![\d.,:/\-]*\d)")
REACH = 60


def find_code(text):
    """The number that is most likely to be the code, or None.

    Emails are full of numbers: dates, phone numbers, addresses. The code is the one closest
    to a word such as "code", and six digits is the most common length.
    """
    hints = [m.start() for m in HINT.finditer(text)]
    best = None
    for match in NUMBER.finditer(text):
        digits = match[0]
        distance = min((abs(match.start() - h) for h in hints), default=REACH * 2)
        score = max(0, REACH - distance) + (20 if len(digits) == 6 else 0)
        if re.fullmatch(r"(19|20)\d\d", digits):  # a year
            score -= 25
        if score > 0 and (best is None or score > best[0]):
            best = (score, digits)
    return best[1] if best else None


def body_text(payload):
    """The text of a Gmail message. Uses the HTML part when there is no plain one."""
    parts = list(_parts(payload))
    for kind in ("text/plain", "text/html"):
        texts = [_decode(p) for p in parts if p.get("mimeType") == kind]
        text = "\n".join(t for t in texts if t.strip())
        if text:
            return _strip_tags(text) if kind == "text/html" else text
    return ""


def _parts(part):
    yield part
    for child in part.get("parts", ()):
        yield from _parts(child)


def _decode(part):
    data = part.get("body", {}).get("data", "")
    return base64.urlsafe_b64decode(data + "=" * (-len(data) % 4)).decode("utf-8", "replace")


def _strip_tags(text):
    text = re.sub(r"(?is)<(style|script|head)\b.*?</\1>", " ", text)
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def subject(payload):
    for header in payload.get("headers", ()):
        if header["name"].lower() == "subject":
            return header["value"]
    return ""
