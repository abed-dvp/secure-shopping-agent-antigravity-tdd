import json
import sys


def main():
    try:
        input_data = sys.stdin.read()
        if not input_data.strip():
            print(json.dumps({"decision": "allow"}))
            return

        data = json.loads(input_data)

        # Extract the command line arguments
        tool_call = data.get("toolCall", {})
        args = tool_call.get("args", {})
        command_line = args.get("CommandLine", "")

        # Safe fallback checks
        if not command_line:
            command_line = data.get("commandLine", data.get("command", ""))

        # Define destructive patterns to block
        destructive_patterns = ["rm -rf", "rm -r", "rd /s", "format ", "del /s"]

        command_lower = command_line.lower()
        is_destructive = any(
            pattern in command_lower for pattern in destructive_patterns
        )

        if is_destructive:
            print(
                json.dumps(
                    {
                        "decision": "deny",
                        "message": f"Execution blocked: Command '{command_line}' contains a forbidden destructive pattern.",
                    }
                )
            )
        else:
            print(json.dumps({"decision": "allow"}))

    except Exception as e:
        sys.stderr.write(f"Validation hook error: {e!s}\n")
        print(
            json.dumps(
                {
                    "decision": "deny",
                    "message": f"Validation hook failed with error: {e!s}",
                }
            )
        )


if __name__ == "__main__":
    main()
