from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
import asyncio

load_dotenv()

os.environ["GROQ_API_KEY"]=os.getenv("GROQ_API_KEY")

async def main():
    client=MultiServerMCPClient(
        {
            "math":{
                "command":"python",
                "args":["mathserver.py"], ## Ensure correct absolute path
                "transport":"stdio",
            
            },
            "weather": {
                "url": "http://127.0.0.1:8000/mcp",  # Ensure server is running here
                "transport": "streamable_http",
            },
        }
    )

    tools=await client.get_tools()
    model=ChatGroq(model="llama-3.1-8b-instant")
    agent=create_react_agent(
        model,tools
    )

    SYSTEM_PROMPT = """
You are an agent with access to ONLY these tools:
- math
- weather

You MUST NOT call any other tools.
"""

    math_response = await agent.ainvoke(
        {"messages": [{"role":"system","content":SYSTEM_PROMPT},{"role": "user", "content": "what's 3 x 12?"}]}
    )

    print("Math response:", math_response['messages'][-1].content)

    # weather_response = await agent.ainvoke(
    #     {"messages": [{"role":"system","content":SYSTEM_PROMPT},{"role": "user", "content": "what is the weather in California?"}]}
    # )
    # print("Weather response:", weather_response['messages'][-1].content)

    # search_response = await agent.ainvoke(
    #     {"messages": [{"role":"system","content":SYSTEM_PROMPT},{"role": "user", "content": "what are latest news in AI?"}]}
    # )
    # print("Weather response:", search_response['messages'][-1].content)

asyncio.run(main())
