"""Answer every question twice: from memory, and grounded with the Microsoft
Learn MCP Server's search and fetch tools. Everything else is held constant:
model, temperature, system prompt and date.

    uv run python -m learn_grounding.run
"""
from __future__ import annotations

import asyncio
import json
import time

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from learn_grounding.common import RESULTS, SETTINGS, TEMPERATURE, client, load_questions

SYSTEM = (
    "You are an expert on Microsoft Azure answering a developer's question. "
    f"Today's date is {SETTINGS['today']}. Answer in one to three sentences with "
    "the specific fact asked for. If you are not sure, say so rather than guess."
)
GROUNDED_EXTRA = (
    " You can search and read the current Microsoft Learn documentation with the "
    "tools provided. Use them to check your answer before replying."
)

TOOLS = [
    {"type": "function", "name": "microsoft_docs_search",
     "description": "Search official Microsoft Learn documentation. Returns up to "
                    "10 short excerpts with titles and URLs.",
     "parameters": {"type": "object", "properties": {
         "query": {"type": "string"}}, "required": ["query"]}},
    {"type": "function", "name": "microsoft_docs_fetch",
     "description": "Fetch a full Microsoft Learn page as Markdown, by URL.",
     "parameters": {"type": "object", "properties": {
         "url": {"type": "string"}}, "required": ["url"]}},
]


def _respond(instructions: str, items: list, tools: bool):
    # Responses API: reasoning models keep their reasoning across tool turns here.
    return client.responses.create(
        model=SETTINGS["answer_model"], instructions=instructions, input=items,
        **TEMPERATURE, **({"tools": TOOLS} if tools else {}))


def _add(usage: dict, u) -> None:
    usage["prompt_tokens"] = usage.get("prompt_tokens", 0) + u.input_tokens
    usage["completion_tokens"] = usage.get("completion_tokens", 0) + u.output_tokens


def answer_from_memory(question: str) -> dict:
    usage: dict = {}
    t0 = time.perf_counter()
    resp = _respond(SYSTEM, [{"role": "user", "content": question}], tools=False)
    _add(usage, resp.usage)
    return {"answer": resp.output_text, "tool_calls": [],
            "latency_ms": int((time.perf_counter() - t0) * 1000), "usage": usage}


async def answer_grounded(question: str, session: ClientSession) -> dict:
    usage: dict = {}
    calls: list[dict] = []
    items: list = [{"role": "user", "content": question}]
    t0 = time.perf_counter()
    while True:
        allow_tools = len(calls) < SETTINGS["max_tool_calls"]
        resp = _respond(SYSTEM + GROUNDED_EXTRA, items, tools=allow_tools)
        _add(usage, resp.usage)
        fcs = [o for o in resp.output if o.type == "function_call"]
        if not fcs:
            break
        items += [o.model_dump(exclude_none=True) for o in resp.output]
        for fc in fcs:
            args = json.loads(fc.arguments)
            result = await session.call_tool(fc.name, args)
            text = "\n".join(c.text for c in result.content if hasattr(c, "text"))
            if fc.name == "microsoft_docs_fetch":
                text = text[:SETTINGS["fetch_max_chars"]]
            calls.append({"tool": fc.name, "args": args})
            items.append({"type": "function_call_output", "call_id": fc.call_id, "output": text})
    return {"answer": resp.output_text, "tool_calls": calls,
            "latency_ms": int((time.perf_counter() - t0) * 1000), "usage": usage}


async def main() -> None:
    questions = load_questions()
    RESULTS.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS / "runs.jsonl"
    async with streamable_http_client(SETTINGS["mcp_url"]) as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()
            with out_path.open("w") as out:
                for i, q in enumerate(questions, 1):
                    for mode in ("memory", "grounded"):
                        r = (answer_from_memory(q["question"]) if mode == "memory"
                             else await answer_grounded(q["question"], session))
                        r.update({"id": q["id"], "mode": mode})
                        out.write(json.dumps(r) + "\n")
                        out.flush()
                        print(f"[{i}/{len(questions)}] {q['id']} {mode}: "
                              f"{len(r['tool_calls'])} tool calls, {r['answer'][:80]!r}")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
