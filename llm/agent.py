from llm.tools import get_calls, trace_path

class CodeAgent:
    def __init__(self):
        self.tools = {
            "get_calls": get_calls,
            "trace_path": trace_path
        }

    def run(self, tool, arg):
        return self.tools[tool](arg)
