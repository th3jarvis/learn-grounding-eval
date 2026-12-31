"""Settings, the OpenAI client and token accounting shared by run and score."""
from __future__ import annotations

import json
import os
from pathlib import Path

import yaml
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
SETTINGS = yaml.safe_load((ROOT / "config" / "eval.yaml").read_text())
RESULTS = ROOT / SETTINGS["results_dir"]

if not os.environ.get("OPENAI_API_KEY"):
    raise SystemExit("OPENAI_API_KEY is not set.")

client = OpenAI()

# Reasoning models reject an explicit temperature; null in the config leaves it out.
TEMPERATURE = {} if SETTINGS["temperature"] is None else {"temperature": SETTINGS["temperature"]}


def load_questions() -> list[dict]:
    return [json.loads(l) for l in (ROOT / SETTINGS["questions"]).open() if l.strip()]


def add_usage(total: dict, usage) -> None:
    total["prompt_tokens"] = total.get("prompt_tokens", 0) + usage.prompt_tokens
    total["completion_tokens"] = total.get("completion_tokens", 0) + usage.completion_tokens
