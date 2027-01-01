import base64

import pytest

import main
from codes import body_text, find_code


def encode(text):
    return base64.urlsafe_b64encode(text.encode()).decode().rstrip("=")


@pytest.mark.parametrize(("text", "code"), [
    ("קוד האימות שלך הוא 482913. לשאלות: 03-7388888", "482913"),
    ("Your code: 0042", "0042"),
    ("05/06/2024 12:30\nYour one-time password is 77120\nCopyright 2024", "77120"),
    ("482913 is your verification code", "482913"),
    ("Order 99881234 shipped. Use code 551200 to log in", "551200"),
    ("Call 1-800-123456 or 054-1234567", None),
    ("See you in 2024", None),
    ("", None),
])
def test_find_code(text, code):
    assert find_code(text) == code


def test_body_prefers_plain_text_deep_inside():
    payload = {"mimeType": "multipart/mixed", "parts": [
        {"mimeType": "multipart/alternative", "parts": [
            {"mimeType": "text/html", "body": {"data": encode("<b>no</b>")}},
            {"mimeType": "text/plain", "body": {"data": encode("קוד 123456")}}]}]}
    assert body_text(payload) == "קוד 123456"


def test_body_of_html_without_the_style():
    page = "<head><style>p{color:#123456}</style></head><p>Code&nbsp;<b>654321</b></p>"
    payload = {"mimeType": "text/html", "body": {"data": encode(page)}}
    assert "123456" not in body_text(payload)
    assert find_code(body_text(payload)) == "654321"


class Gmail:
    """Answers like the Gmail API. The email arrives at the third look."""

    def __init__(self):
        self.looks, self.queries = 0, []

    def list(self, userId, q, maxResults):
        self.looks += 1
        self.queries.append(q)
        self.answer = {"messages": [{"id": "a"}]} if self.looks >= 3 else {}
        return self

    def get(self, userId, id, format):
        self.answer = {"payload": {
            "mimeType": "text/plain", "headers": [{"name": "Subject", "value": "Login"}],
            "body": {"data": encode("Your code is 314159")}}}
        return self

    def execute(self):
        return self.answer


def test_waits_until_the_email_arrives():
    gmail, now = Gmail(), [0]
    found = main.wait_for_code(gmail, "from:x", 1000.5, 60, clock=lambda: now[0],
                               sleep=lambda s: now.__setitem__(0, now[0] + s))
    assert found == ("314159", "Login")
    assert gmail.queries[0] == "from:x after:1000"


def test_gives_up():
    gmail, now = Gmail(), [0]
    assert main.wait_for_code(gmail, "", 0, 1, pause=1, clock=lambda: now[0],
                              sleep=lambda s: now.__setitem__(0, now[0] + s)) is None
