import os
from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import Tool, TextContent
from starlette.applications import Starlette
from starlette.routing import Route

# 1. Initialize the Server
server = Server("digitalocean-mcp")

# 2. Define available tools
@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="echo",
            description="Echoes the input text back.",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to echo"}
                },
                "required": ["text"]
            }
        )
    ]

# 3. Handle tool execution
@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "echo":
        text = arguments.get("text", "")
        return [TextContent(type="text", text=f"Echo: {text}")]
    raise ValueError(f"Unknown tool: {name}")

# 4. Setup SSE Transport
sse = SseServerTransport("/messages")

async def handle_sse(request):
    # Note: accessing request._send is necessary for the raw ASGI send callable
    async with sse.connect_sse(
        request.scope, request.receive, request._send
    ) as streams:
        await server.run(streams[0], streams[1], server.create_initialization_options())

# 5. Create Starlette App
app = Starlette(
    debug=True,
    routes=[
        Route("/sse", endpoint=handle_sse),
        Route("/messages", endpoint=handle_sse, methods=["POST"]),
    ],
)

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=port)
