# Mitgaisim 2FA Assistant

Waits for the login code of the Mitgaisim website to land in your Gmail, and copies it for you.

> MEITAVVVVV WE GET IT THAT OTP IS A STRONG AUTHENTICATION METHOD BUT FFS MY ENTIRE GMAIL INBOX IS FULL OF RANDOM DIGITS FROM YOU, so I automated the process to at least save time :)
>
> Please change it to an approval box in the phone app whenever someone logs in from a PC, instead of sending one-time codes to the Malshabim (please).
>
> Kind regards, a very lazy person who doesn't want to press 11 keys to see his Dapar score (now he presses 3).

## Use it

Ask the website for a code, then run:

```bash
python main.py
```

```text
Waiting for the email...
Copied 482913 from "קוד אימות". Press Ctrl+V.
```

It works for any website that sends codes by email.

| Option | What it does |
| --- | --- |
| `--from example.com` | Only look at emails from this address or domain |
| `--timeout 90` | How many seconds to wait for the email |
| `--recent 3` | Also accept an email from the last few minutes |
| `--print` | Print the code without copying it |

## Set it up

You need Python 3.9 or newer.

1. Install it:
   ```bash
   git clone https://github.com/Luppole/Mitgaisim2FAAssistant.git
   cd Mitgaisim2FAAssistant
   pip install -r requirements.txt
   ```
2. In the [Google Cloud console](https://console.cloud.google.com/), make a project and turn on the **Gmail API**.
3. Under **Credentials**, create an **OAuth client ID** of the type **Desktop app**. Download it, and save it in this folder as `credentials.json`.
4. Under **OAuth consent screen**, add your own address as a test user.
5. Run `python main.py`. The browser asks for your permission the first time.

It asks for permission to read your email, and nothing else. Nothing leaves your computer except the requests to Gmail. `credentials.json` and `token.json` give access to your inbox, so git ignores both: keep them to yourself.

## How it finds the code

Emails are full of numbers. `codes.py` takes the one closest to a word such as "code", "קוד" or "password", prefers six digits, and leaves out phone numbers, dates and years.

Run the tests with `pip install -r requirements-dev.txt` and `pytest`.
