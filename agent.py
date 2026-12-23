import asyncio
import sys

from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, wrap_tool_call
from langchain.chat_models import init_chat_model
from langchain_core.messages import ToolMessage
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver

from config import MAX_MODEL_CALLS, MODEL, ROOT
from prompts import system_prompt
from tools import LOCAL_TOOLS


@wrap_tool_call
async def handle_tool_errors(request, handler):
    try:
        return await handler(request)
    except Exception as error:
        return ToolMessage(content=f"Tool failed: {error}", tool_call_id=request.tool_call["id"], status="error")


async def mcp_tools():
    client = MultiServerMCPClient(
        {"planner": {"command": sys.executable, "args": [str(ROOT / "mcp_server.py")], "transport": "stdio"}}
    )
    return await client.get_tools()


def build_agent(model=None, memory=None):
    tools = LOCAL_TOOLS + asyncio.run(mcp_tools())
    return create_agent(
        model or init_chat_model(MODEL, temperature=0.2),
        tools,
        system_prompt=system_prompt(),
        middleware=[ModelCallLimitMiddleware(run_limit=MAX_MODEL_CALLS, exit_behavior="end"), handle_tool_errors],
        checkpointer=memory or InMemorySaver(),
    )


async def run(agent, text, thread_id):
    steps, answer = [], ""
    config = {"configurable": {"thread_id": thread_id}}
    try:
        async for update in agent.astream({"messages": [("user", text)]}, config, stream_mode="updates"):
            for change in update.values():
                for message in (change or {}).get("messages", []):
                    if message.type == "ai" and message.tool_calls:
                        steps += [f"Action: {c['name']}({c['args']})" for c in message.tool_calls]
                    elif message.type == "tool":
                        steps.append(f"Observation: {str(message.content)[:500]}")
                    elif message.type == "ai":
                        answer = message.text
    except Exception as error:
        answer = f"Something went wrong while talking to the model: {error}"
    return answer or "I couldn't finish that. Try a smaller request.", steps
