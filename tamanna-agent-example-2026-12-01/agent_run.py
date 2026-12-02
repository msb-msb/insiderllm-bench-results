import os
from ollama import chat

SANDBOX = os.path.realpath("/tmp/agent-sandbox")
MODEL = "qwen3.5:9b"
NUM_CTX = 32768          # raise to 65536 for longer tasks if it fits in VRAM
MAX_STEPS = 10


def _resolve(path: str) -> str:
    """Resolve a path and refuse anything outside the sandbox."""
    full = os.path.realpath(os.path.join(SANDBOX, path))
    if os.path.commonpath([full, SANDBOX]) != SANDBOX:
        raise ValueError(f"path escapes sandbox: {path}")
    return full


def list_files(path: str = ".") -> str:
    """List the files in a directory inside the sandbox.

    Args:
      path: Directory relative to the sandbox root
    """
    entries = os.listdir(_resolve(path))
    return "\n".join(sorted(entries)) or "(empty)"


def read_file(path: str) -> str:
    """Read a text file inside the sandbox (first 4,000 characters).

    Args:
      path: File path relative to the sandbox root
    """
    with open(_resolve(path)) as f:
        return f.read(4000)


def write_file(path: str, content: str) -> str:
    """Write a text file inside the sandbox, replacing it if it exists.

    Args:
      path: File path relative to the sandbox root
      content: Text to write
    """
    full = _resolve(path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(content)
    return f"wrote {len(content)} characters to {path}"


TOOLS = {f.__name__: f for f in (list_files, read_file, write_file)}


def run_agent(task: str) -> str | None:
    messages = [
        {"role": "system", "content": "You manage files in a sandbox using the tools provided. "
                                      "Paths are relative to the sandbox. When the task is done, "
                                      "reply with a short summary and no tool calls."},
        {"role": "user", "content": task},
    ]
    for step in range(1, MAX_STEPS + 1):
        response = chat(model=MODEL, messages=messages, tools=list(TOOLS.values()),
                        options={"num_ctx": NUM_CTX, "temperature": 0})
        messages.append(response.message)
        if not response.message.tool_calls:
            print(f"done after {step} steps:\n{response.message.content}")
            return response.message.content
        for call in response.message.tool_calls:
            name, args = call.function.name, call.function.arguments
            print(f"  -> {name}({args})")
            try:
                result = TOOLS[name](**args)
            except Exception as e:        # unknown tool, bad args, sandbox escape
                result = f"error: {e}"
            messages.append({"role": "tool", "content": str(result), "tool_name": name})
    print("stopped: step limit reached")
    return None


if __name__ == "__main__":
    run_agent("List the files, read each one, then write summary.txt describing what's in them.")
