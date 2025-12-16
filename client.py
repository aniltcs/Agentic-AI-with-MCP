import os
import asyncio
from dotenv import load_dotenv

from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

load_dotenv()
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

async def main():
    # Basic local servers
    servers_config = {
        "math": {
            "command": "python",
            "args": ["mathserver.py"],  # use absolute path if needed
            "transport": "stdio",
        },
        "weather": {
            "url": "http://127.0.0.1:8000/mcp",
            "transport": "streamable_http",
        },
    }

    # Add Exa MCP server
    exa_api_key = os.getenv("EXA_API_KEY")  # set in .env if needed
    headers = {"Authorization": f"Bearer {exa_api_key}"} if exa_api_key else {}

    servers_config["exa_search"] = {
        "url": "https://mcp.exa.ai/mcp",
        "transport": "streamable_http",
        "headers": headers,
        "timeout": 60,
    }

    # Initialize MultiServer MCP client
    client = MultiServerMCPClient(servers_config)

    # Load all tools
    tools = await client.get_tools()
    print("Loaded tools:")
    for t in tools:
        print(" -", t.name)

    # Initialize language model and agent
    # model = ChatGroq(model="llama-3.1-8b-instant")
    model = ChatOpenAI(
        model="gpt-4o",
    )
    agent = create_react_agent(model, tools)

    SYSTEM_PROMPT = """
You are an agent with access to ONLY these tools:
- add
- multiple
- get_weather
- web_search_exa
- get_code_context_exa

You MUST NOT call any other tools.
"""

    # Query Exa Search for latest AI news
    try:
        # math_response = await agent.ainvoke(
        # {"messages": [{"role":"system","content":SYSTEM_PROMPT},{"role": "user", "content": "what's 3 x 12?"}]})
        # print("Math response:", math_response['messages'][-1].content)

        weather_response = await agent.ainvoke(
        {"messages": [{"role":"system","content":SYSTEM_PROMPT},{"role": "user", "content": "what is the weather in California?"}]})
        print("Weather response:", weather_response['messages'][-1].content)

        # search_response = await agent.ainvoke(
        #     {
        #         "messages": [
        #             {"role": "system", "content": SYSTEM_PROMPT},
        #             {"role": "user", "content": "Give me the latest news in AI."},
        #         ],
        #         # Use the exact registered tool name for web search
        #         "tools": ["web_search_exa"]
        #     }
        # )
        # print("Exa Search response:", search_response['messages'][-1].content)
    except Exception as e:
        print("Error calling Exa Search:", e)

asyncio.run(main())
