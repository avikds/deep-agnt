def checked_call(registry, name, arguments, schema):
    """Validate arguments against the schema, then call."""

    properties = schema.get("properties", {})
    required = schema.get("required", [])

    # Check required arguments
    for field in required:
        if field not in arguments:
            return False, f"missing required argument '{field}'"

    # Check for undeclared arguments
    for field in arguments:
        if field not in properties:
            return False, f"unexpected argument '{field}'"

    # Check argument types
    for field, value in arguments.items():
        expected = properties[field].get("type")

        if expected == "number":
            valid = type(value) in (int, float)
        elif expected == "integer":
            valid = type(value) is int
        elif expected == "string":
            valid = isinstance(value, str)
        elif expected == "boolean":
            valid = isinstance(value, bool)
        elif expected == "object":
            valid = isinstance(value, dict)
        elif expected == "array":
            valid = isinstance(value, list)
        else:
            valid = True

        if not valid:
            return False, f"argument '{field}' must be {expected}"

    # Execute the registered tool
    try:
        result = registry.call(name, arguments)
        return True, result
    except ToolError as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)
