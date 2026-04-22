from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

from config.settings import llm
from tools import ALL_TOOLS
from agent.prompt import prompt

_agent = create_tool_calling_agent(llm, ALL_TOOLS, prompt)

executor = AgentExecutor(
    agent=_agent,
    tools=ALL_TOOLS,
    verbose=True,
    handle_parsing_errors=True,
)

_history = InMemoryChatMessageHistory()

_agent_with_history = RunnableWithMessageHistory(
    executor,
    lambda _: _history,
    input_messages_key="input",
    history_messages_key="chat_history",
)


def run(user_input: str) -> str:
    result = _agent_with_history.invoke(
        {"input": user_input},
        config={"configurable": {"session_id": "main"}},
    )
    return result["output"]
