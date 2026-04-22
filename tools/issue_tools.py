import base64
import requests
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from core.jira_client import jira, _j
from config.settings import JIRA_USERNAME, JIRA_API_TOKEN, llm

_IMAGE_TYPES = {
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/gif",
    "image/webp",
    "image/bmp",
}


def _analyze_images(issue_key: str, attachments: list) -> list:
    """Download every image attachment and run GPT-4o vision on it."""
    results = []
    for att in attachments:
        mime = att.get("mimeType", "")
        if mime not in _IMAGE_TYPES:
            continue
        try:
            resp = requests.get(
                att["content"],
                auth=(JIRA_USERNAME, JIRA_API_TOKEN),
                timeout=20,
            )
            resp.raise_for_status()
            b64 = base64.b64encode(resp.content).decode("utf-8")
            msg = HumanMessage(
                content=[
                    {
                        "type": "text",
                        "text": (
                            f"This image is an attachment on Jira issue {issue_key}. "
                            "Analyze it thoroughly: describe what you see, identify any "
                            "errors, UI bugs, diagrams, logs, screenshots, or any detail "
                            "relevant to understanding this ticket."
                        ),
                    },
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime};base64,{b64}"},
                    },
                ]
            )
            analysis = llm.invoke([msg])
            results.append(
                {
                    "filename": att["filename"],
                    "mimeType": mime,
                    "analysis": analysis.content,
                }
            )
        except Exception as e:
            results.append(
                {
                    "filename": att["filename"],
                    "mimeType": mime,
                    "analysis": f"Could not analyze: {e}",
                }
            )
    return results


@tool
def search_issues(jql: str, max_results: int = 25) -> str:
    """Search issues with a JQL query, e.g. 'assignee = currentUser() AND sprint in openSprints()'."""
    try:
        res = jira.jql(
            jql,
            limit=max_results,
            fields=[
                "summary",
                "status",
                "assignee",
                "priority",
                "issuetype",
                "created",
            ],
        )
        issues = res.get("issues", [])
        if not issues:
            return "No issues found."
        return _j(
            [
                {
                    "key": i["key"],
                    "type": i["fields"]["issuetype"]["name"],
                    "summary": i["fields"]["summary"],
                    "status": i["fields"]["status"]["name"],
                    "assignee": (i["fields"].get("assignee") or {}).get(
                        "displayName", "Unassigned"
                    ),
                    "priority": (i["fields"].get("priority") or {}).get("name"),
                    "created": i["fields"]["created"][:10],
                }
                for i in issues
            ]
        )
    except Exception as e:
        return f"Error: {e}"


@tool
def get_issue(issue_key: str) -> str:
    """Get full details of an issue including AI analysis of any image attachments."""
    try:
        i = jira.issue(issue_key)
        f = i["fields"]

        attachments = f.get("attachment", [])
        image_analyses = _analyze_images(issue_key, attachments)

        return _j(
            {
                "key": issue_key,
                "type": f["issuetype"]["name"],
                "summary": f["summary"],
                "description": f.get("description") or "—",
                "status": f["status"]["name"],
                "priority": (f.get("priority") or {}).get("name"),
                "assignee": (f.get("assignee") or {}).get("displayName", "Unassigned"),
                "reporter": (f.get("reporter") or {}).get("displayName"),
                "labels": f.get("labels", []),
                "components": [c["name"] for c in f.get("components", [])],
                "created": f.get("created", "")[:10],
                "updated": f.get("updated", "")[:10],
                "attachments_total": len(attachments),
                "image_analyses": image_analyses,
            }
        )
    except Exception as e:
        return f"Error: {e}"


@tool
def create_issue(
    project_key: str,
    summary: str,
    issue_type: str = "Task",
    description: str = "",
    priority: str = "Medium",
) -> str:
    """Create a new Jira issue. issue_type can be Task, Bug, Story, Epic, Sub-task."""
    try:
        fields: dict = {
            "project": {"key": project_key},
            "summary": summary,
            "issuetype": {"name": issue_type},
            "priority": {"name": priority},
        }
        if description:
            fields["description"] = description
        r = jira.create_issue(fields=fields)
        return f"Created {r['key']}: {summary}"
    except Exception as e:
        return f"Error: {e}"


@tool
def update_issue(
    issue_key: str, summary: str = "", description: str = "", priority: str = ""
) -> str:
    """Update the summary, description, or priority of an issue."""
    try:
        fields: dict = {}
        if summary:
            fields["summary"] = summary
        if description:
            fields["description"] = description
        if priority:
            fields["priority"] = {"name": priority}
        if not fields:
            return "Provide at least one field to update (summary, description, or priority)."
        jira.update_issue_field(issue_key, fields)
        return f"Updated {issue_key}."
    except Exception as e:
        return f"Error: {e}"
