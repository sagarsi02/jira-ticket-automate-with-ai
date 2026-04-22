from langchain.tools import tool
from core.jira_client import jira, _j


@tool
def get_transitions(issue_key: str) -> str:
    """Get available status transitions for an issue."""
    try:
        return _j(
            [
                {"id": t["id"], "name": t["name"]}
                for t in jira.get_issue_transitions(issue_key)
            ]
        )
    except Exception as e:
        return f"Error: {e}"


@tool
def transition_issue(issue_key: str, status_name: str) -> str:
    """Move an issue to a new status by name, e.g. 'In Progress', 'Done', 'Failed', 'In Review'."""
    try:
        transitions = jira.get_issue_transitions(issue_key)
        match = next(
            (t for t in transitions if t["name"].lower() == status_name.lower()), None
        )
        if not match:
            return f"'{status_name}' not found. Available: {[t['name'] for t in transitions]}"
        jira.post(
            f"rest/api/2/issue/{issue_key}/transitions",
            data={"transition": {"id": str(match["id"])}},
        )
        return f"Transitioned {issue_key} → '{match['name']}'."
    except Exception as e:
        return f"Error: {e}"
