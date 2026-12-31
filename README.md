<div align="center">

<h1>Grounding an LLM in Microsoft Learn</h1>

<p><b>50 Azure questions answered from memory and again with the Microsoft Learn MCP Server, each checked against a quote from the current Learn page.</b></p>

<p>
  <a href="results/report.md"><img src="https://img.shields.io/badge/Report-results-257de0?style=for-the-badge" alt="Report: results"></a>
  <a href="https://learn.microsoft.com/training/support/mcp"><img src="https://img.shields.io/badge/Microsoft%20Learn-MCP%20Server-0078D4?style=for-the-badge" alt="Microsoft Learn: MCP Server"></a>
  <a href="data/questions.jsonl"><img src="https://img.shields.io/badge/Questions-50%20with%20quotes-f47230?style=for-the-badge" alt="Questions: 50 with quotes"></a>
</p>

<p>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.13%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="python: 3.13+"></a>
  <a href="#headline"><img src="https://img.shields.io/badge/model-gpt--5.4--mini-6e7781?style=flat-square" alt="model: gpt-5.4-mini"></a>
  <a href="#how-it-works"><img src="https://img.shields.io/badge/MCP-streamable%20HTTP-0078D4?style=flat-square" alt="MCP: streamable HTTP"></a>
  <a href="https://docs.astral.sh/uv/"><img src="https://img.shields.io/badge/deps-uv-DE5FE9?style=flat-square&logo=uv&logoColor=white" alt="deps: uv"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-yellow?style=flat-square" alt="licence: MIT"></a>
</p>

</div>

<p align="center"><img src="assets/banner.png" width="100%" alt="learn-grounding-eval banner"></p>

Does grounding an LLM in the [Microsoft Learn MCP Server](https://learn.microsoft.com/training/support/mcp) fix its answers about Azure? A measured comparison on 50 factual questions about Microsoft Foundry, Azure AI Search, Azure OpenAI and the Azure Developer CLI, each with ground truth quoted from the current Microsoft Learn page.

- **50 questions with ground truth quoted from Microsoft Learn,** on Microsoft Foundry, Azure AI Search, Azure OpenAI and the Azure Developer CLI.
- **30% correct from memory, 98% grounded,** with the same model, prompt and temperature.
- **Recent facts are where memory fails:** 17% against 100% on renames, new limits and new commands from 2025-2026.
- **Memory was confidently wrong.** Allowed to say "I am not sure", the model abstained once and gave a specific wrong answer 34 times.
- **Grounding is cheap:** about 1.5 s and 1.2 tool calls more per question, and the Learn MCP Server is free with no sign-in.

## Architecture

```mermaid
flowchart LR
    A["questions.jsonl<br>answer, URL, quote"]:::data --> B["From memory<br>gpt-5.4-mini"]:::train
    A --> C["Grounded<br>gpt-5.4-mini + tools"]:::train
    C <--> D["Microsoft Learn MCP Server<br>docs search, docs fetch"]:::azure
    B --> E["LLM judge<br>correct, outdated, wrong, abstained"]:::score
    C --> E
    E --> F["results/report.md"]:::score
    classDef data fill:#e8f1fd,stroke:#257de0,color:#0b1020
    classDef train fill:#fff1e8,stroke:#f47230,color:#0b1020
    classDef azure fill:#0078d4,stroke:#004e8c,color:#ffffff
    classDef score fill:#e9f8ef,stroke:#2ea043,color:#0b1020
```

<p align="center"><em>The same model answers twice; only the tools change.</em></p>

## Contents

- [Architecture](#architecture)
- [Headline](#headline)
- [How it works](#how-it-works)
- [Limitations](#limitations)
- [How the questions were checked](#how-the-questions-were-checked)
- [Citation](#citation)
- [Licence](#licence)

## Headline

The same model (`gpt-5.4-mini`, temperature 0, same system prompt, told today's date) answered every question twice: once from memory, once with the Learn MCP Server's search and fetch tools.

| Setup | Correct | Wrong | Abstained | Median latency | Tool calls per question |
| --- | --- | --- | --- | --- | --- |
| Memory | 15/50 (30%) | 34/50 (68%) | 1/50 | 0.9 s | 0 |
| Grounded in Microsoft Learn | 49/50 (98%) | 1/50 (2%) | 0/50 | 2.4 s | 1.2 |

Split by the kind of fact:

| Facts | Memory | Grounded |
| --- | --- | --- |
| Recent (renames, new limits, new commands, 2025-2026) | 5/30 (17%) | 30/30 (100%) |
| Stable (long-standing behaviour) | 10/20 (50%) | 19/20 (95%) |

The most useful finding is not that memory is out of date; that is expected. It is that memory was confidently wrong. The system prompt explicitly allowed "I am not sure", yet the model abstained once in 50 questions and gave a specific, wrong answer 34 times: a 1 GB limit that is 3 GB, three supported data zones where there is one, a billing model described backwards.

Grounding cost about 1.5 seconds and 1.2 tool calls per question.

## How it works

- `data/questions.jsonl`: 50 questions. Each has the ground-truth answer, the Learn URL, a verbatim supporting quote, an area, and a `kind` of `recent` or `stable`.
- `src/learn_grounding/run.py`: answers each question from memory and grounded. The grounded setup exposes `microsoft_docs_search` and `microsoft_docs_fetch` as function tools and forwards the calls to `https://learn.microsoft.com/api/mcp` over streamable HTTP. Fetched pages are cut to 15,000 characters. At most six tool calls per question.
- `src/learn_grounding/score.py`: an LLM judge labels each answer `correct`, `outdated`, `wrong` or `abstained` against the ground truth and quote, and writes `results/report.md`.
- `config/eval.yaml`: models, date, limits and paths.
- `results/`: raw answers with tool calls (`runs.jsonl`), judged answers (`runs_scored.jsonl`) and the report.

```bash
uv sync
export OPENAI_API_KEY=...   # or inject it with your secrets manager
uv run python -m learn_grounding.run
uv run python -m learn_grounding.score
```

The published run used about 344,000 input and 7,000 output tokens to answer (most of it fetched Learn pages in the grounded setup) and 28,000 input and 3,500 output tokens to judge. The Learn MCP Server is free and needs no sign-in.

## Limitations

Read these before quoting the numbers.

1. **Question selection favours retrieval.** The questions were drafted by reading Learn pages found through the same search the grounded setup uses, so every answer is known to be findable. On questions whose answers are buried, spread across pages or absent from Learn, grounding will do worse than 98%.
2. **Recent facts are over-represented.** 30 of 50 questions are about things that changed in 2025-2026, which is where memory is weakest. The stable-fact split (50% against 95%) is the fairer comparison of everyday use.
3. **One model, one run, one judge.** Results are for `gpt-5.4-mini` at temperature 0, judged by the same model. A larger model will know more from memory. I spot-checked the judge's labels by hand and found them fair, but an LLM judge is still an approximation.
4. **One ground truth is debatable.** O16 asks which infrastructure-as-code languages `azd` uses. The grounded answer also named Pulumi and ARM, citing a Learn page on layered provisioning; the judge marked it wrong against the quoted page. Whether those count is arguable, and counting it correct would give 50/50.
5. **The judge never used "outdated".** Out-of-date answers were all labelled "wrong", so the report cannot separate stale facts from invented ones.
6. **Docs change.** The ground truth reflects Microsoft Learn on 26 December 2026. Some answers will drift; the quotes and URLs make that checkable.

## How the questions were checked

Each question was written from a fully fetched Learn page, with the supporting sentence copied verbatim. Where two Learn pages disagreed, the fact was dropped. A random sample of 12 quotes was then checked word for word against the live pages, and all 12 matched.

## Citation

If this work is useful to you, please cite the repository:

```bibtex
@misc{saikia2026_learn_grounding_eval,
  author       = {Bhaskar Saikia},
  title        = {Grounding an LLM in Microsoft Learn},
  year         = {2026},
  howpublished = {\url{https://github.com/th3jarvis/learn-grounding-eval}}
}
```

## Licence

Code: [MIT](LICENSE). The quotes in `data/questions.jsonl` are short excerpts from Microsoft Learn documentation, used with attribution; each row links to its source page.
