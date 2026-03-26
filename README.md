# 🐛 Bug Triage Demo — Automated Bug Triage Agent

Demo project for the **Automated Bug Triage Agent** — a LangGraph-powered agent that automatically investigates Jira bugs by correlating logs, stack traces, and source code.

---

## 📁 Project Structure

```
bug-triage-demo/
├── app/
│   ├── main.py                  # Flask e-commerce API (with intentional bugs)
│   ├── logger.py                # JSON structured logging setup
│   ├── database.py              # In-memory fake DB (with buggy data)
│   ├── services.py              # Business logic (intentional errors)
│   ├── logtail_integration.py   # BetterStack Logtail shipper
│   ├── jira_client.py           # Jira REST API v3 client
│   └── jira_webhook_listener.py # Webhook endpoint for Jira events
├── scripts/
│   └── simulate_traffic.py      # Generates 100 requests with realistic errors
├── logs/                        # Auto-created: app.log + errors.log
├── .env.example                 # Copy to .env and fill in tokens
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

```bash
git clone https://github.com/yourname/bug-triage-demo
cd bug-triage-demo
pip install -r requirements.txt
cp .env.example .env          # Fill in your tokens

# Terminal 1: Start the app
python -m app.main

# Terminal 2: Generate logs
python scripts/simulate_traffic.py
```

Logs appear in `logs/app.log` (JSON) and `logs/errors.log`.

---

## 📊 Free Logging Platform — BetterStack Logtail

**Why Logtail?**
- ✅ **Free tier**: 1 GB/month ingestion, 3-day retention
- ✅ Live tail, full-text search, structured field filtering
- ✅ Query by `userId`, `level`, `module` etc. — perfect for triage agent
- ✅ HTTP ingest (no agent binary needed)

**Setup:**
1. Sign up at [https://betterstack.com/logs](https://betterstack.com/logs)
2. Create a **Source** → select Python
3. Copy your **Source Token**
4. Set `LOGTAIL_SOURCE_TOKEN=your_token` in `.env`
5. Add to your logger:
   ```python
   from app.logtail_integration import attach_logtail
   logger = attach_logtail(setup_logger("main"))
   ```

**Other free options:**
| Platform | Free Tier | Best For |
|---|---|---|
| BetterStack Logtail | 1GB/mo, 3d retention | ✅ Recommended |
| Grafana Cloud (Loki) | 50GB/mo, 14d retention | Self-hosted feel |
| Papertrail | 48hr search, 7d archive | Simple setup |
| Seq (self-hosted) | Unlimited | Local dev |

---

## 🎫 Free Jira Setup

1. Sign up at [https://www.atlassian.com/software/jira/free](https://www.atlassian.com/software/jira/free)
2. **Free forever**: up to 10 users, unlimited projects, 2GB storage
3. Create a project (e.g. key: `BUG`)
4. Get API token: [https://id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens)

---

## 🔗 Jira API — Triggering the Agent

### ❓ Does Jira provide an API for latest issues?

**YES — three approaches:**

### Option 1: Poll with JQL (No public URL needed)
```python
# Fetch all new bugs from last hour
client.get_latest_issues(hours=1)

# JQL used internally:
# project = BUG AND created >= -1h AND issuetype = Bug ORDER BY created DESC
```
Run on a cron job every 5 minutes. Simple, works without exposing a public endpoint.

### Option 2: Webhook on ALL new issues (Real-time)
- Jira Settings → System → WebHooks → Create
- Event: **Issue Created**
- URL: `https://your-server.com/webhook/jira`
- Requires a public URL (use [ngrok](https://ngrok.com) for local dev: `ngrok http 8080`)

### Option 3: Label-based trigger ⭐ RECOMMENDED
Use **Jira Automation** (free on all plans, no coding needed):
```
TRIGGER:  Issue Created  (or Field Value Changed → Labels)
CONDITION: Labels contains "auto-triage"
ACTION:   Send web request → POST https://your-server.com/webhook/jira
```
Devs just add the label `auto-triage` to any issue → agent kicks off automatically.
This gives you **control over which issues get triaged** vs blanket processing everything.

---

## 🤖 Bugs Seeded for Demo

| Bug | Trigger | Error Type |
|---|---|---|
| Login for `user_003` | Missing `email` field in DB | `KeyError` |
| Login for `user_004` | `None` password hash | `TypeError` |
| Order for `prod_002` | Out of stock | `ValueError` |
| Payment (30% chance) | Gateway timeout | `TimeoutError` |
| Payment with `amount=None` | Null amount | `TypeError` |

---

## 🗺️ Next Steps — Building the Agent

1. **Log Synthesis**: Query Logtail API with `userId` + timestamp from Jira ticket summary
2. **Code Mapping**: Parse stack trace → map to file/line in this repo
3. **Contextual Briefing**: Post triage report back to Jira via `jira_client.post_triage_report()`
4. **LangGraph**: Wire steps 1–3 as a stateful graph with retry logic
