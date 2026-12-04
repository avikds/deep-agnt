def call_tool(request):
    """Handle an MCP tools/call request."""

    request_id = request.get("id")
    params = request.get("params") or {}

    name = params.get("name")
    arguments = params.get("arguments", {})

    # Validate tool name and arguments.
    if (
        not isinstance(name, str)
        or name not in HANDLERS
        or not isinstance(arguments, dict)
    ):
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "error": {
                "code": -32602,
                "message": "Invalid params"
            }
        }

    # Execute the requested tool.
    try:
        value = HANDLERS[name](**arguments)

        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": str(value)
                    }
                ]
            }
        }

    except Exception as exc:
        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": {
                "content": [
                    {
                        "type": "text",
                        "text": type(exc).__name__ + ": " + str(exc)
                    }
                ],
                "isError": True
            }
        }
