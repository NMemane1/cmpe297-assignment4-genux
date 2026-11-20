"""MCP Client: Connects to the MCP server via subprocess stdio and calls tools."""
import json
import subprocess
import sys
import os


class McpClient:
    def __init__(self, server_script):
        self.proc = subprocess.Popen(
            [sys.executable, server_script],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, cwd=os.path.dirname(os.path.abspath(server_script)) or ".",
        )
        self._id = 0

    def _next_id(self):
        self._id += 1
        return self._id

    def send(self, method, params=None):
        req = {"jsonrpc": "2.0", "id": self._next_id(), "method": method}
        if params:
            req["params"] = params
        self.proc.stdin.write(json.dumps(req) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        return json.loads(line) if line else {"error": "No response"}

    def initialize(self):
        return self.send("initialize", {"protocolVersion": "2024-11-05", "clientInfo": {"name": "demo-client", "version": "1.0.0"}})

    def list_tools(self):
        resp = self.send("tools/list")
        return resp.get("result", {}).get("tools", [])

    def call_tool(self, name, arguments=None):
        resp = self.send("tools/call", {"name": name, "arguments": arguments or {}})
        result = resp.get("result", {})
        content = result.get("content", [])
        return content[0]["text"] if content else str(resp.get("error", "No result"))

    def close(self):
        if self.proc.poll() is None:
            self.proc.stdin.close()
            self.proc.terminate()


if __name__ == "__main__":
    server_path = os.path.join(os.path.dirname(__file__), "server.py")
    client = McpClient(server_path)
    print("Initializing MCP connection...")
    init = client.initialize()
    print(f"Server: {init.get('result', {}).get('serverInfo', {})}")

    print("\nAvailable tools:")
    for tool in client.list_tools():
        print(f"  - {tool['name']}: {tool['description']}")

    print("\nCalling get_weather for San Jose:")
    print(f"  {client.call_tool('get_weather', {'city': 'San Jose'})}")

    print("\nCalling calculate:")
    print(f"  {client.call_tool('calculate', {'expression': '(42 + 18) * 3'})}")

    print("\nSearching docs for 'tools':")
    print(f"  {client.call_tool('search_docs', {'query': 'tools'})}")

    print("\nGetting time:")
    print(f"  {client.call_tool('get_time')}")

    client.close()
    print("\nDone.")
