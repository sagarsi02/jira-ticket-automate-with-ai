import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

JIRA_INSTANCE_URL = os.getenv("JIRA_INSTANCE_URL")
JIRA_USERNAME = os.getenv("JIRA_USERNAME")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")

llm = ChatOpenAI(model="gpt-4o", temperature=0)
