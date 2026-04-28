import asyncio
import os
from mcp.server import Server
from mcp.server.sse import SseServerTransport
from starlette.applications import Starlette
from starlette.routing import Route

# 1. Define the MCP Server
server = Server("digitalocean-mcp")

@server.tool()
async def echo(text: str) -> str:
    """Echoes the input text back."""
    return f"Echo: {text}"

# 2. Setup SSE Transport
sse = SseServerTransport("/messages")

async def handle_sse(request):
    async with sse.connect_sse(
        request.scope, request.receive, request._send
    ) as streams:
        await server.run(streams[0], streams[1], server.create_initialization_options())

# 3. Create Starlette App
app = Starlette(
    debug=True,
    routes=[
        Route("/sse", endpoint=handle_sse),
        Route("/messages", endpoint=handle_sse, methods=["POST"]),
    ],
)

# Entry point for running via uvicorn
if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
