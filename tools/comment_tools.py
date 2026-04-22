from langchain.tools import tool
from core.jira_client import jira, _j


@tool
def get_comments(issue_key: str) -> str:
    """Get all comments on an issue."""
    try:
        res = jira.get(f"rest/api/2/issue/{issue_key}/comment")
        comments = res.get("comments", [])
        if not comments:
            return "No comments."
        return _j(
            [
                {
                    "author": c["author"]["displayName"],
                    "date": c["created"][:10],
                    "body": c["body"],
                }
                for c in comments
            ]
        )
    except Exception as e:
        return f"Error: {e}"


@tool
def add_comment(issue_key: str, body: str) -> str:
    """Add a comment to an issue."""
    try:
        jira.issue_add_comment(issue_key, body)
        return f"Comment added to {issue_key}."
    except Exception as e:
        return f"Error: {e}"
