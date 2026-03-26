"""
jira_client.py
Wraps the Jira REST API v3 (works with free Atlassian Cloud accounts)

FREE JIRA SETUP:
1. Sign up: https://www.atlassian.com/software/jira/free
2. Free tier: up to 10 users, unlimited projects, basic automations
3. Get API token: https://id.atlassian.com/manage-profile/security/api-tokens
4. Set env vars:
    JIRA_BASE_URL=https://yourcompany.atlassian.net
    JIRA_EMAIL=your@email.com
    JIRA_API_TOKEN=your_api_token
    JIRA_PROJECT_KEY=BUG (your project key)

ANSWERING YOUR QUESTION - Jira Webhook/Trigger Options:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Option 1: POLL for latest issues (simplest, no webhook needed)
    - Use GET /rest/api/3/search?jql=project=BUG+AND+created>=-1h
    - Run on a cron job every 5 minutes
    - Pro: no public URL needed
    - Con: slight delay

Option 2: WEBHOOK on all new issues
    - Jira pushes to your URL instantly on issue create
    - Requires a public URL (use ngrok for local dev)
    - Pro: real-time

Option 3: LABEL-BASED trigger (RECOMMENDED)
    - Only trigger when dev adds label "auto-triage" to an issue
    - Use Jira Automation: Trigger=Label Added, Condition=Label='auto-triage'
    - Pro: dev controls which bugs get triaged, no noise
    - Jira Automation is FREE on all plans
"""

import os
import base64
import json
import urllib.request
import urllib.parse
import logging
from app.logger import setup_logger

logger = setup_logger("jira_client")


class JiraClient:
    def __init__(
        self,
        base_url: str = None,
        email: str = None,
        api_token: str = None,
        project_key: str = None,
    ):
        self.base_url = (base_url or os.environ.get("JIRA_BASE_URL", "")).rstrip("/")
        self.email = email or os.environ.get("JIRA_EMAIL", "")
        self.api_token = api_token or os.environ.get("JIRA_API_TOKEN", "")
        self.project_key = project_key or os.environ.get("JIRA_PROJECT_KEY", "BUG")

        credentials = f"{self.email}:{self.api_token}"
        self.auth_header = "Basic " + base64.b64encode(credentials.encode()).decode()

    def _request(self, method: str, path: str, body: dict = None) -> dict:
        url = f"{self.base_url}/rest/api/3/{path}"
        data = json.dumps(body).encode() if body else None

        req = urllib.request.Request(
            url,
            data=data,
            method=method,
            headers={
                "Authorization": self.auth_header,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )

        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())

    def get_latest_issues(self, hours: int = 1, label: str = None) -> list:
        """
        Fetch recently created issues.
        If label is set, only return issues with that label (e.g. 'auto-triage').
        """
        jql_parts = [
            f"project = {self.project_key}",
            f"created >= -{hours}h",
            "issuetype = Bug",
        ]
        if label:
            jql_parts.append(f'labels = "{label}"')

        jql = " AND ".join(jql_parts) + " ORDER BY created DESC"
        encoded_jql = urllib.parse.quote(jql)

        logger.info(f"Fetching Jira issues: JQL={jql}")
        result = self._request("GET", f"search?jql={encoded_jql}&maxResults=20")

        issues = result.get("issues", [])
        logger.info(f"Found {len(issues)} issues matching query")
        return issues

    def get_issue(self, issue_key: str) -> dict:
        """Fetch a single issue by key (e.g. BUG-42)"""
        logger.info(f"Fetching issue issueKey={issue_key}")
        return self._request("GET", f"issue/{issue_key}")

    def post_comment(self, issue_key: str, comment_body: str) -> dict:
        """
        Post triage results as a comment on the Jira issue.
        Uses Atlassian Document Format (ADF).
        """
        logger.info(f"Posting triage comment to issueKey={issue_key}")

        body = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {"type": "text", "text": comment_body}
                        ],
                    }
                ],
            }
        }
        return self._request("POST", f"issue/{issue_key}/comment", body)

    def post_triage_report(self, issue_key: str, smoking_gun: str, culprit_url: str, prescription: str):
        """Post a structured triage report comment"""
        report = (
            f"🤖 Auto-Triage Report\n\n"
            f"🔥 Smoking Gun (Error Log):\n{smoking_gun}\n\n"
            f"🎯 The Culprit (Code Location):\n{culprit_url}\n\n"
            f"💊 Prescription (Suggested Fix):\n{prescription}"
        )
        return self.post_comment(issue_key, report)

    def add_label(self, issue_key: str, label: str) -> dict:
        """Add a label to an issue (e.g. 'triage-complete')"""
        issue = self.get_issue(issue_key)
        existing_labels = issue["fields"].get("labels", [])
        if label not in existing_labels:
            existing_labels.append(label)

        return self._request("PUT", f"issue/{issue_key}", {
            "fields": {"labels": existing_labels}
        })
