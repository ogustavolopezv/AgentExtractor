import os
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()  # carga llaves desde .env; nunca escritas en el código

cliente = MultiServerMCPClient({
    "sheets": {
        "url": os.environ["MCP_SHEETS_URL"],
        "transport": "streamable_http",
        "headers": {"Authorization": f"Bearer {os.environ['MCP_SHEETS_TOKEN']}"},
    },
    "calendar": {
        "url": os.environ["MCP_CALENDAR_URL"],
        "transport": "streamable_http",
        "headers": {"Authorization": f"Bearer {os.environ['MCP_CALENDAR_TOKEN']}"},
    },
})
