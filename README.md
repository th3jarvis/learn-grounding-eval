<div align="center">

<h1>Grounding an LLM in Microsoft Learn</h1>

<p><b>50 Azure questions answered from memory and again with the Microsoft Learn MCP Server, each checked against a quote from the current Learn page.</b></p>

<p>
  <a href="results/gpt-6-luna/report.md"><img src="https://img.shields.io/badge/Report-results-257de0?style=for-the-badge" alt="Report: results"></a>
  <a href="https://learn.microsoft.com/training/support/mcp"><img src="https://img.shields.io/badge/Microsoft%20Learn-MCP%20Server-0078D4?style=for-the-badge" alt="Microsoft Learn: MCP Server"></a>
  <a href="data/questions.jsonl"><img src="https://img.shields.io/badge/Questions-50%20with%20quotes-f47230?style=for-the-badge" alt="Questions: 50 with quotes"></a>
</p>

<p>
  <a href="pyproject.toml"><img src="https://img.shields.io/badge/python-3.13%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="python: 3.13+"></a>
  <a href="#headline"><img src="https://img.shields.io/badge/model-gpt--6--luna-6e7781?style=flat-square" alt="model: gpt-6-luna"></a>
  <a href="#how-it-works"><img src="https://img.shields.io/badge/MCP-streamable%20HTTP-0078D4?style=flat-square" alt="MCP: streamable HTTP"></a>
  <a href="https://docs.astral.sh/uv/"><img src="https://img.shields.io/badge/deps-uv-DE5FE9?style=flat-square&logo=uv&logoColor=white" alt="deps: uv"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licence-MIT-yellow?style=flat-square" alt="licence: MIT"></a>
</p>

</div>

<p align="center"><img src="assets/banner.png" width="100%" alt="learn-grounding-eval banner"></p>

Does grounding an LLM in the [Microsoft Learn MCP Server](https://learn.microsoft.com/training/support/mcp) fix its answers about Azure? A measured comparison on 50 factual questions about Microsoft Foundry, Azure AI Search, Azure OpenAI and the Azure Developer CLI, each with ground truth quoted from the current Microsoft Learn page.

- **50 questions with ground truth quoted from Microsoft Learn,** on Microsoft Foundry, Azure AI Search, Azure OpenAI and the Azure Developer CLI.
- **gpt-6-luna: 54% correct from memory, 100% grounded.** The earlier gpt-5.4-mini run gave 30% against 98%, so the newer model knows more but grounding still closes the gap.
- **Recent facts are where memory fails:** luna gets 33% of them from memory against 100% grounded (gpt-5.4-mini: 17% against 100%) on renames, new limits and new commands from 2025-2026.
- **Memory is still confidently wrong.** Allowed to say "I am not sure", luna abstained 4 times and gave a specific wrong answer 17 times (gpt-5.4-mini: once and 34 times).
- **Grounding is cheap:** about 1.2 tool calls per question, and with luna no slower than answering from memory (median 3.5 s against 3.9 s), and the Learn MCP Server is free with no sign-in.

## Architecture

```mermaid
flowchart LR
    A["questions.jsonl<br>answer, URL, quote"]:::data --> B["From memory<br>gpt-6-luna"]:::train
    A --> C["Grounded<br>gpt-6-luna + tools"]:::train
    C <--> D["Microsoft Learn MCP Server<br>docs search, docs fetch"]:::azure
    B --> E["LLM judge<br>correct, outdated, wrong, abstained"]:::score
    C --> E
    E --> F["results/gpt-6-luna/report.md"]:::score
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

The same model, system prompt and stated date answered every question twice: once from memory, once with the Learn MCP Server's search and fetch tools. The current run uses `gpt-6-luna` (default reasoning, judged by `gpt-6-luna`); the first run, on 26 December 2026, used `gpt-5.4-mini` at temperature 0, judged by itself. Both runs used the same 50 questions.

| Model | Setup | Correct | Wrong | Outdated | Abstained | Median latency | Tool calls per question |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **gpt-6-luna** | Memory | 27/50 (54%) | 17/50 (34%) | 2/50 | 4/50 | 3.9 s | 0 |
| **gpt-6-luna** | **Grounded in Microsoft Learn** | **50/50 (100%)** | 0/50 | 0/50 | 0/50 | 3.5 s | 1.2 |
| gpt-5.4-mini | Memory | 15/50 (30%) | 34/50 (68%) | 0/50 | 1/50 | 0.9 s | 0 |
| gpt-5.4-mini | Grounded in Microsoft Learn | 49/50 (98%) | 1/50 (2%) | 0/50 | 0/50 | 2.4 s | 1.2 |

Split by the kind of fact:

| Facts | luna memory | luna grounded | gpt-5.4-mini memory | gpt-5.4-mini grounded |
| --- | --- | --- | --- | --- |
| Recent (renames, new limits, new commands, 2025-2026) | 10/30 (33%) | 30/30 (100%) | 5/30 (17%) | 30/30 (100%) |
| Stable (long-standing behaviour) | 17/20 (85%) | 20/20 (100%) | 10/20 (50%) | 19/20 (95%) |

The newer model knows much more of the stable material from memory (85% against 50%), but two thirds of the recent facts are still beyond it, and it still prefers a confident wrong answer to "I am not sure": 17 wrong answers against 4 abstentions. Grounding fixes both models, and luna answered all 50 grounded questions correctly, including O16, the debatable question the first run lost.

Because luna reasons before answering, its memory answers are no faster than grounded ones; grounding added about 1.2 tool calls per question.

## How it works

- `data/questions.jsonl`: 50 questions. Each has the ground-truth answer, the Learn URL, a verbatim supporting quote, an area, and a `kind` of `recent` or `stable`.
- `src/learn_grounding/run.py`: answers each question from memory and grounded. It calls the model through the OpenAI Responses API, which lets reasoning models keep reasoning across tool turns. The grounded setup exposes `microsoft_docs_search` and `microsoft_docs_fetch` as function tools and forwards the calls to `https://learn.microsoft.com/api/mcp` over streamable HTTP. Fetched pages are cut to 15,000 characters. At most six tool calls per question.
- `src/learn_grounding/score.py`: an LLM judge labels each answer `correct`, `outdated`, `wrong` or `abstained` against the ground truth and quote, and writes the report.
- `config/eval.yaml`: models, date, limits and paths.
- `results/gpt-6-luna/` and `results/gpt-5.4-mini/`: raw answers with tool calls (`runs.jsonl`), judged answers (`runs_scored.jsonl`), the report and the run log, one folder per model. `results_dir` in the config picks the folder.

```bash
uv sync
export OPENAI_API_KEY=...   # or inject it with your secrets manager
uv run python -m learn_grounding.run
uv run python -m learn_grounding.score
```

The gpt-6-luna run used about 409,000 input and 34,000 output tokens to answer (most of the input is fetched Learn pages in the grounded setup; most of the output is reasoning in the memory setup) and 27,000 input and 6,000 output tokens to judge. The gpt-5.4-mini run used about 344,000 input and 7,000 output tokens to answer and 28,000 input and 3,500 output tokens to judge. The Learn MCP Server is free and needs no sign-in.

## Limitations

Read these before quoting the numbers.

1. **Question selection favours retrieval.** The questions were drafted by reading Learn pages found through the same search the grounded setup uses, so every answer is known to be findable. On questions whose answers are buried, spread across pages or absent from Learn, grounding will do worse than 98-100%.
2. **Recent facts are over-represented.** 30 of 50 questions are about things that changed in 2025-2026, which is where memory is weakest. The stable-fact split (luna 85% against 100%, gpt-5.4-mini 50% against 95%) is the fairer comparison of everyday use.
3. **Two models, one run each, each judging itself.** gpt-6-luna ran at its default reasoning settings, which do not accept a temperature, so its answers are not deterministic; gpt-5.4-mini ran at temperature 0. A rerun of luna may move a few memory answers. I spot-checked the judge's labels by hand and found them fair, but an LLM judge is still an approximation.
4. **One ground truth is debatable.** O16 asks which infrastructure-as-code languages `azd` uses. The grounded answer also named Pulumi and ARM, citing a Learn page on layered provisioning; the judge marked it wrong against the quoted page. Whether those count is arguable, and counting it correct would give 50/50. In the luna run the grounded answer stayed within the quoted page and was marked correct.
5. **"Outdated" is rarely used.** The gpt-5.4-mini judge never used it and the luna judge used it twice, so most stale facts are counted as "wrong" and the report cannot cleanly separate stale facts from invented ones.
6. **Stray citation markers.** 14 of luna's answers contain leftover citation tokens (for example `citeturn0search0`) from the Responses API; they do not change the facts and the judge ignored them, but they would need stripping before showing answers to users.
7. **Docs change.** The ground truth reflects Microsoft Learn on 26 December 2026. Some answers will drift; the quotes and URLs make that checkable.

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
