"""Waits for the email with the login code, and copies the code. Run: python main.py"""
import argparse
import sys
import time
from pathlib import Path

import pyperclip
from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from codes import body_text, find_code, subject

HERE = Path(__file__).parent
CREDENTIALS, TOKEN = HERE / "credentials.json", HERE / "token.json"
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]  # it can read, and nothing else


def sign_in():
    """Opens the browser the first time. After that it uses the saved token."""
    saved = Credentials.from_authorized_user_file(TOKEN, SCOPES) if TOKEN.exists() else None
    if saved and not saved.valid and saved.refresh_token:
        try:
            saved.refresh(Request())
        except RefreshError:  # access was taken back, or expired
            saved = None
    if not saved or not saved.valid:
        if not CREDENTIALS.exists():
            sys.exit("credentials.json is missing. The README says how to get it.")
        saved = InstalledAppFlow.from_client_secrets_file(CREDENTIALS, SCOPES).run_local_server(
            port=0)
    TOKEN.write_text(saved.to_json())
    TOKEN.chmod(0o600)
    return saved


def newest_code(messages, query, since):
    """(code, subject) from the newest email after `since`, or None."""
    found = messages.list(userId="me", q=f"{query} after:{int(since)}", maxResults=5).execute()
    for item in found.get("messages", ()):
        message = messages.get(userId="me", id=item["id"], format="full").execute()
        title = subject(message["payload"])
        code = find_code(f"{title}\n{body_text(message['payload'])}")
        if code:
            return code, title
    return None


def wait_for_code(messages, query, since, timeout, pause=2, clock=time.monotonic,
                  sleep=time.sleep):
    end = clock() + timeout
    while True:
        found = newest_code(messages, query, since)
        if found or clock() >= end:
            return found
        sleep(pause)


def main():
    parser = argparse.ArgumentParser(description="Copy the login code from your email.")
    parser.add_argument("--from", dest="sender", metavar="ADDRESS",
                        help="only look at emails from this address or domain")
    parser.add_argument("--timeout", type=int, default=90,
                        help="how many seconds to wait for the email (default 90)")
    parser.add_argument("--recent", type=int, default=3,
                        help="also accept an email from the last few minutes (default 3)")
    parser.add_argument("--print", action="store_true", help="print the code, don't copy it")
    args = parser.parse_args()

    started = time.time()
    messages = build("gmail", "v1", credentials=sign_in()).users().messages()
    query = f"from:{args.sender}" if args.sender else ""
    print("Waiting for the email...")
    try:
        found = wait_for_code(messages, query, started - args.recent * 60, args.timeout)
    except KeyboardInterrupt:
        return 130
    if not found:
        print("No code arrived. Ask the site to send it again, then run this once more.")
        return 1

    code, title = found
    if args.print:
        print(code)
        return 0
    try:
        pyperclip.copy(code)
        print(f"Copied {code} from \"{title}\". Press Ctrl+V.")
    except pyperclip.PyperclipException:
        print(f"Your code is {code}. I could not copy it on this computer.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
