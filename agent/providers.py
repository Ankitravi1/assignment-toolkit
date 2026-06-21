# -*- coding: utf-8 -*-
"""
providers.py — one tiny interface over several LLM providers.

complete(system, prompt) -> str

Provider + key are read from the environment (see .env.example):
  LLM_PROVIDER = anthropic | openai | gemini | openrouter
  LLM_MODEL    = optional model override
  ANTHROPIC_API_KEY / OPENAI_API_KEY / GEMINI_API_KEY / OPENROUTER_API_KEY

Each provider SDK is imported lazily, so you only install the one you use.
"""

import os

# Sensible defaults. Override any of them with LLM_MODEL in your .env.
# Only the Anthropic default is guaranteed current here; for the others,
# set LLM_MODEL to a model your account can access.
DEFAULT_MODELS = {
    "anthropic": "claude-opus-4-8",
    "openai": "gpt-4o",
    "gemini": "gemini-1.5-pro",
    "openrouter": "anthropic/claude-opus-4-8",
}

MAX_TOKENS = 8000


def _provider():
    return os.environ.get("LLM_PROVIDER", "anthropic").strip().lower()


def _model(provider):
    return os.environ.get("LLM_MODEL", "").strip() or DEFAULT_MODELS[provider]


def _require_key(name):
    key = os.environ.get(name, "").strip()
    if not key:
        raise RuntimeError(
            name + " is not set. Copy .env.example to .env and fill in your key."
        )
    return key


def complete(system, prompt):
    """Send one system+user turn and return the text response."""
    provider = _provider()
    if provider not in DEFAULT_MODELS:
        raise RuntimeError("Unknown LLM_PROVIDER: " + provider)
    model = _model(provider)

    if provider == "anthropic":
        return _anthropic(system, prompt, model)
    if provider == "gemini":
        return _gemini(system, prompt, model)
    # openai + openrouter share the OpenAI SDK
    return _openai_compatible(system, prompt, model, provider)


def _anthropic(system, prompt, model):
    import anthropic
    client = anthropic.Anthropic(api_key=_require_key("ANTHROPIC_API_KEY"))
    resp = client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return "".join(b.text for b in resp.content if b.type == "text").strip()


def _openai_compatible(system, prompt, model, provider):
    from openai import OpenAI
    if provider == "openrouter":
        client = OpenAI(
            api_key=_require_key("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )
    else:
        client = OpenAI(api_key=_require_key("OPENAI_API_KEY"))
    resp = client.chat.completions.create(
        model=model,
        max_tokens=MAX_TOKENS,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    return (resp.choices[0].message.content or "").strip()


def _gemini(system, prompt, model):
    import google.generativeai as genai
    genai.configure(api_key=_require_key("GEMINI_API_KEY"))
    gm = genai.GenerativeModel(model_name=model, system_instruction=system)
    resp = gm.generate_content(prompt)
    return (resp.text or "").strip()


def describe():
    p = _provider()
    return p + " / " + _model(p)
