"""MCP Server: Exposes tools via JSON-RPC over stdio following the Model Context Protocol."""
import json
import sys

TOOLS = {
    "get_weather": {
        "description": "Get current weather for a city",
        "parameters": {"city": {"type": "string", "required": True}},
    },
    "calculate": {
        "description": "Evaluate a math expression",
        "parameters": {"expression": {"type": "string", "required": True}},
    },
    "search_docs": {
        "description": "Search documentation by keyword",
        "parameters": {"query": {"type": "string", "required": True}},
    },
    "get_time": {
        "description": "Get current time in a timezone",
        "parameters": {"timezone": {"type": "string", "required": False}},
    },
}

WEATHER_DATA = {
    "san jose": {"temp": 72, "condition": "Sunny", "humidity": 45},
    "new york": {"temp": 55, "condition": "Cloudy", "humidity": 62},
    "london": {"temp": 48, "condition": "Rainy", "humidity": 78},
    "tokyo": {"temp": 65, "condition": "Clear", "humidity": 50},
    "paris": {"temp": 52, "condition": "Overcast", "humidity": 68},
}

DOCS = [
    {"title": "Getting Started", "content": "Install the SDK with pip install mcp-sdk. Initialize a server with McpServer()."},
    {"title": "Tools", "content": "Register tools using @server.tool decorator. Each tool has a name, description, and parameters schema."},
    {"title": "Resources", "content": "Expose data as resources with @server.resource. Clients can read resources by URI."},
    {"title": "Prompts", "content": "Define reusable prompts with @server.prompt. Prompts can include dynamic content and tool references."},
    {"title": "Transport", "content": "MCP supports stdio and HTTP transports. Use stdio for local tools, HTTP for remote services."},
]


def handle_request(req):
    method = req.get("method", "")
    params = req.get("params", {})
    req_id = req.get("id")

    if method == "initialize":
        return {"id": req_id, "result": {
            "protocolVersion": "2024-11-05",
            "serverInfo": {"name": "demo-mcp-server", "version": "1.0.0"},
            "capabilities": {"tools": {"listChanged": False}},
        }}

    elif method == "tools/list":
        tool_list = [{"name": k, "description": v["description"], "inputSchema": {
            "type": "object",
            "properties": {pk: {"type": pv["type"]} for pk, pv in v["parameters"].items()},
            "required": [pk for pk, pv in v["parameters"].items() if pv.get("required")],
        }} for k, v in TOOLS.items()]
        return {"id": req_id, "result": {"tools": tool_list}}

    elif method == "tools/call":
        tool_name = params.get("name", "")
        args = params.get("arguments", {})
        result = execute_tool(tool_name, args)
        return {"id": req_id, "result": {"content": [{"type": "text", "text": result}]}}

    return {"id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def execute_tool(name, args):
    if name == "get_weather":
        city = args.get("city", "").lower()
        data = WEATHER_DATA.get(city, {"temp": 60, "condition": "Unknown", "humidity": 50})
        return f"Weather in {args.get('city', city)}: {data['temp']}°F, {data['condition']}, Humidity: {data['humidity']}%"

    elif name == "calculate":
        expr = args.get("expression", "")
        allowed = set("0123456789+-*/.() ")
        if all(c in allowed for c in expr):
            try:
                return f"{expr} = {eval(expr)}"
            except Exception:
                return f"Error evaluating: {expr}"
        return "Invalid expression"

    elif name == "search_docs":
        query = args.get("query", "").lower()
        results = [d for d in DOCS if query in d["title"].lower() or query in d["content"].lower()]
        if results:
            return "\n\n".join(f"**{d['title']}**\n{d['content']}" for d in results)
        return f"No documentation found for '{query}'"

    elif name == "get_time":
        from datetime import datetime, timezone
        return f"Current UTC time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}"

    return f"Unknown tool: {name}"


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            resp = handle_request(req)
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
        except json.JSONDecodeError:
            err = {"id": None, "error": {"code": -32700, "message": "Parse error"}}
            sys.stdout.write(json.dumps(err) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
