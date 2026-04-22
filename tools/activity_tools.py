from langchain.tools import tool
from core.jira_client import jira, _j


@tool
def get_activity(issue_key: str) -> str:
    """Get full activity / change history of an issue (status changes, assignments, field edits)."""
    try:
        res = jira.get(f"rest/api/2/issue/{issue_key}?expand=changelog")
        histories = res.get("changelog", {}).get("histories", [])
        if not histories:
            return "No activity found."
        return _j(
            [
                {
                    "author": h["author"]["displayName"],
                    "date": h["created"][:16],
                    "changes": [
                        {
                            "field": it["field"],
                            "from": it.get("fromString"),
                            "to": it.get("toString"),
                        }
                        for it in h["items"]
                    ],
                }
                for h in histories[-25:]
            ]
        )
    except Exception as e:
        return f"Error: {e}"


@tool
def assign_issue(issue_key: str, email_or_name: str) -> str:
    """Assign an issue to a user by their email or display name."""
    try:
        users = jira.get(f"rest/api/2/user/search?query={email_or_name}")
        if not users:
            return f"No user found matching '{email_or_name}'."
        user = users[0]
        jira.assign_issue(issue_key, user["accountId"])
        return f"Assigned {issue_key} to {user['displayName']}."
    except Exception as e:
        return f"Error: {e}"
