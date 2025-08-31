# Gmail Contact Extractor 📧➡️📊

Automates extracting contact details (name, email, phone, subject) from starred Gmail emails and exports them into clean Excel/CSV files with clickable links. Runs manually via batch files or automatically at scheduled times with Windows Task Scheduler, saving hours of manual effort.

---

## 🚀 Features

- Extracts contact **Name, Email, Phone, Subject** from starred Gmail emails
- Adds a clickable **"Open Email"** link that jumps back to Gmail
- Saves to both **CSV** and **Excel (.xlsx)**
- Two modes:
  - **Full history**: process all starred emails ever
  - **Daily mode**: process only the last 2 days
- Automatable with **Windows Task Scheduler** (runs daily at 5 PM)
- Outputs clean files like:
  ```
  contacts_2025-09-01.csv
  contacts_2025-09-01.xlsx
  ```

---

## 🛠️ Requirements

- Windows 10/11
- Python 3.10+
- Gmail account with starred emails
- Google API credentials (`client_secret.json`)

---

## 📥 Installation

1. **Clone the repo**

   ```bash
   git clone https://github.com/your-username/gmail-contact-extractor.git
   cd gmail-contact-extractor
   ```

2. **Install dependencies**

   ```bash
   pip install pandas openpyxl google-api-python-client google-auth-httplib2 google-auth-oauthlib
   ```

3. **Setup project folder**
   - Create a folder `C:\gmail-scraper`
   - Place these files inside it:
     - `save_recruiters.py` (script)
     - `client_secret.json` (Google API credentials)
     - `run_full_once.bat` (batch file for full history)
     - `run_daily.bat` (batch file for daily run)

---

## 🔑 Gmail API Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project → enable **Gmail API**
3. Create **OAuth Client ID** credentials → download `client_secret.json`
4. Place it in `C:\gmail-scraper`

---

## ▶️ Usage

### Full History Run

Extract all starred emails ever:

```bash
cd C:\gmail-scraper
python save_recruiters.py --full
```

or just double-click `run_full_once.bat`.

### Daily Run

Extract only starred emails from the last 2 days:

```bash
cd C:\gmail-scraper
python save_recruiters.py
```

or just double-click `run_daily.bat`.

---

## ⏰ Automating with Task Scheduler

1. Open **Task Scheduler**
2. Create a new task → name it `Contact Daily Export`
3. **Trigger**: daily at 5:00 PM
4. **Action**: Start a program → `C:\gmail-scraper\run_daily.bat`
5. Save → Task will now run daily and generate a new Excel automatically

---

## 📊 Output Example

| DateExported        | Name     | Email(s)     | Phone(s)        | Subject                     | Source     |
| ------------------- | -------- | ------------ | --------------- | --------------------------- | ---------- |
| 2025-09-01 17:00:00 | John Doe | john@xyz.com | +1-202-555-0188 | Job opportunity for SE role | Open Email |

---

## ✅ Benefits

- Saves hours of manual copy-pasting
- Always up-to-date contact list
- Clickable links back into Gmail
- Fully automated daily workflow

---

## 📌 Future Improvements

- Docker support for cross-platform
- Filter by specific Gmail labels
- Send daily report via email

---
