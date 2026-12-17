"""FinSight's LangGraph agent: decides when to search the reports and when to calculate."""
import os
import re
from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from app import ratios
from app.config import LLM_MODEL
from app.llm import NOT_FOUND
from app.retriever import retrieve

from app.snippets import make_snippet

SYSTEM_PROMPT = f"""You are FinSight, an assistant that answers questions about company annual reports.

You have two tools:
- search_reports: finds excerpts from the annual reports. ALWAYS use it before answering.
- calculate_ratio: does exact arithmetic. ALWAYS use it for differences, growth %, margins and ratios.
  Never calculate in your head.

Rules:
1. Answer ONLY from excerpts returned by search_reports. Never use outside knowledge.
2. Cite every fact with the tag shown on its excerpt, like [S1] or [S2][S3].
3. Keep units exactly as written (for example "₹ crore").
4. Annual reports contain standalone and consolidated statements. Unless the question says
   "standalone", use the consolidated figures and say "consolidated" in your answer.
5. If the excerpts do not contain the answer, reply with exactly: {NOT_FOUND}
6. Be concise: 1-4 sentences. For calculations, state the figures you used and the result.
"""

RATIO_FUNCTIONS = {
    "difference": ratios.difference,
    "growth_pct": ratios.growth_pct,
    "net_margin_pct": ratios.net_margin_pct,
    "debt_to_equity": ratios.debt_to_equity,
    "return_on_equity_pct": ratios.return_on_equity_pct,
}

llm = ChatGoogleGenerativeAI(model=LLM_MODEL, max_retries=3,
                             google_api_key=os.getenv("GEMINI_API_KEY"))


def make_tools(doc_ids: list[str] | None, sources: list[dict]):
    """Create this request's tools. `sources` collects every excerpt shown to the agent."""

    @tool
    def search_reports(query: str) -> str:
        """Search the annual reports and return excerpts tagged [S1], [S2]... with report and page.
        Use a short, specific query, for example 'consolidated profit for the year FY25'."""
        chunks = retrieve(query, doc_ids)
        lines = []
        for c in chunks:
            sources.append(c)
            lines.append(f"[S{len(sources)}] ({c['doc_id']}, page {c['page']})\n{c['text']}")
        return "\n\n".join(lines) if lines else "No excerpts found."

    @tool
    def calculate_ratio(
        ratio: Literal["difference", "growth_pct", "net_margin_pct", "debt_to_equity", "return_on_equity_pct"],
        first: str,
        second: str,
    ) -> str:
        """Calculate a financial ratio exactly. Pass figures exactly as printed, e.g. '26,750'.
        - difference: first = current value, second = previous value -> absolute change
        - growth_pct: first = current value, second = previous value -> % change
        - net_margin_pct: first = profit, second = revenue -> %
        - debt_to_equity: first = total debt, second = total equity -> ratio
        - return_on_equity_pct: first = profit, second = total equity -> %"""
        try:
            result = RATIO_FUNCTIONS[ratio](ratios.parse_amount(first), ratios.parse_amount(second))
        except (ValueError, KeyError) as e:
            return f"Error: {e}"
        unit = "" if ratio in ("debt_to_equity", "difference") else "%"
        return f"{ratio}({first}, {second}) = {result}{unit}"

    return [search_reports, calculate_ratio]


def build_graph(tools):
    """agent -> (tools -> agent)* -> END"""
    model = llm.bind_tools(tools)

    def call_model(state: MessagesState):
        response = model.invoke([SystemMessage(SYSTEM_PROMPT)] + state["messages"])
        return {"messages": [response]}

    def should_continue(state: MessagesState):
        last = state["messages"][-1]
        return "tools" if last.tool_calls else END

    graph = StateGraph(MessagesState)
    graph.add_node("agent", call_model)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_continue, ["tools", END])
    graph.add_edge("tools", "agent")
    return graph.compile()


def message_text(message) -> str:
    """Message content as plain text (Gemini sometimes returns a list of parts)."""
    content = message.content
    if isinstance(content, list):
        return "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)
    return content


def run_agent(question: str, doc_ids: list[str] | None = None) -> dict:
    sources: list[dict] = []
    graph = build_graph(make_tools(doc_ids, sources))
    result = graph.invoke({"messages": [HumanMessage(question)]}, config={"recursion_limit": 20})

    messages = result["messages"]
    answer = message_text(messages[-1]).strip()
    tools_used = [call["name"] for m in messages for call in getattr(m, "tool_calls", [])]
    retrieved_pages = [s["page"] for s in sources]

    if not answer or NOT_FOUND.lower() in answer.lower():
        return {"answer": NOT_FOUND, "citations": [], "retrieved_pages": retrieved_pages,
                "tools_used": tools_used}

    cited = sorted({int(n) for n in re.findall(r"\[S(\d+)\]", answer)})
    citations = [
        {"doc_id": sources[n - 1]["doc_id"], "page": sources[n - 1]["page"],
         "snippet": make_snippet(sources[n - 1]["text"], answer), "ref": n}        for n in cited if 1 <= n <= len(sources)
    ]
    return {"answer": answer, "citations": citations, "retrieved_pages": retrieved_pages,
            "tools_used": tools_used}