import json
from atlassian import Jira
from config.settings import JIRA_INSTANCE_URL, JIRA_USERNAME, JIRA_API_TOKEN

jira = Jira(
    url=JIRA_INSTANCE_URL,
    username=JIRA_USERNAME,
    password=JIRA_API_TOKEN,
    cloud=True,
)


def _j(obj) -> str:
    return json.dumps(obj, indent=2, default=str)
