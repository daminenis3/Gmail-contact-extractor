import os, re, json, datetime as dt, base64, argparse
import pandas as pd

from email.utils import parseaddr
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

OUT_DIR = r"C:\gmail-scraper"
SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
LABEL_QUERY = "in:inbox is:starred"
DAILY_WINDOW = "newer_than:2d"
CLIENT_SECRET_NAME =

EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
PHONE_RE = re.compile(r'(?:\+?\d{1,2}\s*)?(?:\(?\d{3}\)?[\s\-]?)\d{3}[\s\-]?\d{4}')

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def gmail_service():
    ensure_dir(OUT_DIR)
    token_path = os.path.join(OUT_DIR, "token.json")
    client_secret_path = os.path.join(OUT_DIR, CLIENT_SECRET_NAME)
    if not os.path.exists():
        raise SystemExit("Missing  in C:\\gmail-scraper")
    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secret_path, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=)

def list_all_message_ids(service, query):
    ids = []
    page_token = None
    while True:
        resp = service.users().messages().list(
            userId="me", q=query, maxResults=500, pageToken=page_token
        ).execute()
        ids.extend([m["id"] for m in resp.get("messages", [])])
        page_token = resp.get("nextPageToken")
        if not page_token:
            break
    return ids

def get_message(service, msg_id):
    return service.users().messages().get(userId="me", id=msg_id, format="full").execute()

def parse_body(payload):
    text_chunks = []
    def walk(part):
        if not part: return
        mime = part.get("mimeType", "")
        body = part.get("body", {})
        data = body.get("data")
        if data:
            try:
                decoded = base64.urlsafe_b64decode(data.encode()).decode(errors="ignore")
                if mime.startswith("text/"):
                    if mime == "text/html":
                        decoded = re.sub(r"<[^>]+>", " ", decoded)
                    text_chunks.append(decoded)
            except Exception:
                pass
        for p in part.get("parts", []) or []:
            walk(p)
    walk(payload)
    return "\n".join(text_chunks)

def extract_contacts(text):
    emails = sorted(set(EMAIL_RE.findall(text)))
    phones = sorted(set(m.group(0) for m in PHONE_RE.finditer(text)))
    return emails, phones

def display_name(from_header):
    name, addr = parseaddr(from_header or "")
    return name.strip('"') if name else addr

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()

    service = gmail_service()

    if args.full:
        # Full run: ALL starred emails ever
        query = LABEL_QUERY
    else:
        # Daily run: Only the last 2 days
        query = f"{LABEL_QUERY} {DAILY_WINDOW}"

    print("Searching with query:", query)
    ids = list_all_message_ids(service, query)
    print(f"Found {len(ids)} messages to check.")

    rows = []
    for mid in ids:
        msg = get_message(service, mid)
        payload = msg.get("payload", {})
        headers = {h["name"].lower(): h["value"] for h in payload.get("headers", [])}
        from_ = headers.get("from", "")
        subject = headers.get("subject", "")
        body = parse_body(payload)
        all_text = (from_ or "") + "\n" + (body or "")
        emails, phones = extract_contacts(all_text)
        rows.append({
            "DateExported": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Recruiter Name": display_name(from_),
            "Email(s)": ", ".join(emails),
            "Phone(s)": ", ".join(phones),
            "Subject": subject,
            "Source": f"https://mail.google.com/mail/u/0/#all/{mid}"
        })

    df = pd.DataFrame(rows)
    today = dt.datetime.now().strftime("%Y-%m-%d")
    csv_path = os.path.join(OUT_DIR, f"recruiters_{today}.csv")
    xlsx_path = os.path.join(OUT_DIR, f"recruiters_{today}.xlsx")

    df.to_csv(csv_path, index=False, encoding="utf-8")
    try: df.to_excel(xlsx_path, index=False)
    except: pass

    print("Saved:", csv_path, "and", xlsx_path)

if __name__ == "__main__":
    main()
