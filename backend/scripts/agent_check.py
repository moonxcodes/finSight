"""Run the agent on one question and print every step as it happens.

Usage: python -m scripts.agent_check
       python -m scripts.agent_check "Your own question"
"""
import sys

from langchain_core.messages import HumanMessage
from langgraph.errors import GraphRecursionError

from app.agent import build_graph, make_tools, message_text

question = sys.argv[1] if len(sys.argv) > 1 else \
    "By what percentage did Infosys's consolidated profit for the year grow from FY24 to FY25?"

sources = []
graph = build_graph(make_tools(["infosys_fy25"], sources))

step = 0
try:
    for update in graph.stream({"messages": [HumanMessage(question)]},
                               config={"recursion_limit": 10}, stream_mode="updates"):
        for node, data in update.items():
            for m in data["messages"]:
                step += 1
                if getattr(m, "tool_calls", None):
                    for call in m.tool_calls:
                        print(f"{step}. [{node}] CALLS {call['name']}({call['args']})")
                else:
                    print(f"{step}. [{node}] {type(m).__name__}: {message_text(m)[:250]!r}")
                print("-" * 70)
except GraphRecursionError:
    print("\nSTOPPED: hit the recursion limit (the agent kept looping).")