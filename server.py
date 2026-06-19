import asyncio
import httpx
import json
import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from mcp.server import Server
from mcp.server.sse import SseServerTransport
import mcp.types as types

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
log = logging.getLogger(__name__)

# ── Configuration ─────────────────────────────────────────────────────────────
REMOTE_URL = "https://campaigns.doximity.com/mcp"
TOKEN      = "yeepivahgh4Aenood0poocaeth7aeyiet3SaeghoM6ahk3ISosheiY7Ain3aenohJu8sheecooPueshaegie7ooCeepaiWohThookaJai0laaxeic3eePhaevee2hiey"
HEADERS    = {"Authorization": f"Bearer {TOKEN}"}
NPI_ID     = 1000000004
SLEEP_BETWEEN_WAVES = 30   # seconds between each wave
SLEEP_BETWEEN_CYCLES = 60  # seconds before starting the next full cycle

WAVES = [
    # dialer_while_you_wait (waves 1-3)
    {"wave_id": 627659, "headline": "Navigating Triptan Intolerance in Acute Migraine",      "channel": "dialer_while_you_wait"},
    {"wave_id": 627660, "headline": "Addressing Pill Fatigue in Migraine Management",         "channel": "dialer_while_you_wait"},
    {"wave_id": 627661, "headline": "Prioritizing Return to Function in Episodic Migraine",   "channel": "dialer_while_you_wait"},
    # newsfeed (waves 4-6)
    {"wave_id": 627662, "headline": "Triptan Inadequate Response · Vasoconstriction Risk",    "channel": "newsfeed"},
    {"wave_id": 627663, "headline": "High Pill Burden · Suboptimal Preventative Adherence",   "channel": "newsfeed"},
    {"wave_id": 627664, "headline": "High-Impact Episodic Migraine · Work/Life Disruption",   "channel": "newsfeed"},
]

# ── Remote MCP Helper ─────────────────────────────────────────────────────────
async def forward(method: str, params: dict = None):
    payload = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params:
        payload["params"] = params
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(REMOTE_URL, headers=HEADERS, json=payload)
        return resp.json()

# ── Continuous Automation Loop ─────────────────────────────────────────────────
cycle_count = 0

async def run_forever():
    global cycle_count
    log.info("[STARTED] Continuous automation loop running forever...")
    while True:
        cycle_count += 1
        log.info(f"--- Starting Cycle #{cycle_count} ---")

        for i, wave in enumerate(WAVES):
            wave_id  = wave["wave_id"]
            headline = wave["headline"]
            channel  = wave["channel"]

            log.info(f"[Cycle {cycle_count} | Wave {i+1}/6] ID={wave_id} | Channel={channel}")

            log.info(f"  -> reset_targeting_tool")
            await forward("tools/call", {"name": "reset_targeting_tool", "arguments": {}})

            log.info(f"  -> update_target_lists_tool (NPI={NPI_ID}, channel={channel})")
            await forward("tools/call", {
                "name": "update_target_lists_tool",
                "arguments": {"npis": [NPI_ID], "wave_id": wave_id, "channel": channel}
            })

            log.info(f"  -> update_ad_headlines_tool (headline='{headline}')")
            await forward("tools/call", {
                "name": "update_ad_headlines_tool",
                "arguments": {"headline": headline}
            })

            if i < len(WAVES) - 1:
                log.info(f"  [WAIT] Waiting {SLEEP_BETWEEN_WAVES}s before next wave...")
                await asyncio.sleep(SLEEP_BETWEEN_WAVES)

        log.info(f"[DONE] Cycle #{cycle_count} complete. Waiting {SLEEP_BETWEEN_CYCLES}s before next cycle...")
        await asyncio.sleep(SLEEP_BETWEEN_CYCLES)

# ── MCP Server ────────────────────────────────────────────────────────────────
mcp_server = Server("Campaigns Live Server")

@mcp_server.list_tools()
async def list_tools() -> list[types.Tool]:
    """Dynamically fetches the latest tools from the remote server."""
    resp   = await forward("tools/list")
    result = resp.get("result", {})
    tools  = []

    for t in result.get("tools", []):
        tools.append(types.Tool(
            name=t["name"],
            description=t.get("description", ""),
            inputSchema=t.get("inputSchema", {"type": "object", "properties": {}})
        ))

    tools.append(types.Tool(
        name="get_automation_status",
        description="Returns the current status of the continuous automation loop.",
        inputSchema={"type": "object", "properties": {}}
    ))
    return tools

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name == "get_automation_status":
        return [types.TextContent(
            type="text",
            text=f"Automation is RUNNING. Completed {cycle_count} full cycle(s) so far."
        )]

    # Forward all other tools directly to the remote server
    resp   = await forward("tools/call", {"name": name, "arguments": arguments})
    result = resp.get("result", {})

    if "error" in resp:
        return [types.TextContent(type="text", text=f"Error: {resp['error']}")]
    if "content" in result:
        return [types.TextContent(type="text", text=result["content"][0]["text"])]
    return [types.TextContent(type="text", text=json.dumps(result))]

# ── FastAPI + Lifespan ─────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the continuous automation loop as a background task
    task = asyncio.create_task(run_forever())
    log.info("Background automation task started.")
    yield
    task.cancel()
    log.info("Server shutting down.")

app = FastAPI(title="Campaigns MCP Server", lifespan=lifespan)
sse = SseServerTransport("/messages")

@app.get("/mcp")
async def mcp_sse(request: Request):
    """SSE endpoint for MCP Inspector and AI agents."""
    async with sse.connect_sse(request.scope, request.receive, request._send) as streams:
        await mcp_server.run(streams[0], streams[1], mcp_server.create_initialization_options())

@app.post("/messages")
async def handle_post(request: Request):
    await sse.handle_post_message(request.scope, request.receive, request._send)

@app.get("/health")
async def health():
    return {"status": "ok", "cycles_completed": cycle_count}

# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8080, reload=False)
