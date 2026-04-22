from langchain.tools import tool
from core.jira_client import jira, _j


@tool
def log_work(issue_key: str, time_spent: str, comment: str = "") -> str:
    """Log work / time on an issue. time_spent format: '2h', '30m', '1h 30m', '1d'."""
    try:
        data: dict = {"timeSpent": time_spent}
        if comment:
            data["comment"] = comment
        jira.post(f"rest/api/2/issue/{issue_key}/worklog", data=data)
        return f"Logged {time_spent} on {issue_key}."
    except Exception as e:
        return f"Error: {e}"


@tool
def get_worklogs(issue_key: str) -> str:
    """Get all work logs (time tracking entries) for an issue."""
    try:
        res = jira.get(f"rest/api/2/issue/{issue_key}/worklog")
        logs = res.get("worklogs", [])
        if not logs:
            return "No work logged."
        return _j(
            [
                {
                    "author": w["author"]["displayName"],
                    "timeSpent": w["timeSpent"],
                    "started": w["started"][:10],
                    "comment": w.get("comment", ""),
                }
                for w in logs
            ]
        )
    except Exception as e:
        return f"Error: {e}"
