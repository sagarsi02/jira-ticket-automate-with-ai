from langchain.tools import tool
from core.jira_client import jira, _j


@tool
def list_projects() -> str:
    """List all Jira projects the user has access to."""
    try:
        return _j(
            [
                {"key": p["key"], "name": p["name"]}
                for p in jira.get("rest/api/2/project")
            ]
        )
    except Exception as e:
        return f"Error: {e}"
