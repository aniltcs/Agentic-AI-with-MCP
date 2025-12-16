import httpx, asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def test():
    headers = {
        "Authorization": f"Bearer {os.getenv('EXA_API_KEY')}",
        "Accept": "application/json, text/event-stream"  # important
    }
    
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            r = await client.post(
                "https://mcp.exa.ai/mcp",
                json={"jsonrpc": "2.0", "method": "listTools", "params": {}, "id": 1},
                headers=headers
            )
            print(r.status_code)
            print("Text: ",r.text)
        except Exception as e:
            print("Error:")
            print(e)

asyncio.run(test())
