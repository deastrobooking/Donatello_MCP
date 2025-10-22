"""
Example MCP Client

Demonstrates how to connect to the Hello World MCP server
and call the hello_world tool with authentication.
"""

import asyncio
import os
from fastmcp import Client

async def main():
    auth_token = os.getenv("MCP_AUTH_TOKEN")
    if not auth_token:
        print("Error: MCP_AUTH_TOKEN environment variable not set")
        print("Please set it with your authentication token:")
        print('export MCP_AUTH_TOKEN="your-token-here"')
        return
    
    server_url = "http://localhost:8000/mcp/"
    
    print(f"Connecting to MCP server at {server_url}...")
    
    try:
        async with Client(server_url, auth=auth_token) as client:
            print("✓ Connected successfully!\n")
            
            print("Listing available tools...")
            tools = await client.list_tools()
            print(f"✓ Found {len(tools)} tool(s):\n")
            
            for tool in tools:
                print(f"  - {tool.name}: {tool.description}")
            
            print("\nCalling hello_world tool with default parameters...")
            result = await client.call_tool("hello_world", {})
            print(f"✓ Result: {result.content[0].text}\n")
            
            print("Calling hello_world tool with custom name...")
            result = await client.call_tool(
                "hello_world",
                {"name": "FastMCP User"}
            )
            print(f"✓ Result: {result.content[0].text}\n")
            
            print("Success! The MCP server is working correctly.")
            
    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check that the server is running on port 8000")
        print("2. Verify your MCP_AUTH_TOKEN is correct")
        print("3. Check server logs for error messages")

if __name__ == "__main__":
    asyncio.run(main())
