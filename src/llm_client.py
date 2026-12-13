"""Talks to Claude, the AI model, through Anthropic's official Python SDK."""

from collections.abc import Iterator

import anthropic

from .prompts import SYSTEM_PROMPT, build_user_prompt

# If Claude's safety checks decline a request, this lets the API retry it on
# a suitable backup model automatically ("server-side fallback").
FALLBACK_BETA = "server-side-fallback-2026-07-01"
FALLBACK_MODELS = ("claude-opus-5-5", "claude-sonnet-5-5", "claude-fable-5-2")

MAX_OUTPUT_TOKENS = 16000  # the longest answer we allow, in "tokens" (word pieces)


def make_client(api_key: str | None = None) -> anthropic.Anthropic:
    """Create the connection to Claude.

    With no key, the SDK looks for ANTHROPIC_API_KEY or an `ant auth login` sign-in.
    """
    return anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()


def stream_answer(
    client: anthropic.Anthropic,
    model: str,
    task: str,
    document: str,
    question: str | None = None,
) -> Iterator[str]:
    """Ask Claude to do the task and yield the answer piece by piece.

    Streaming means the words appear on screen as they are written,
    instead of after a long wait.
    """
    extra = {}
    if model in FALLBACK_MODELS:
        extra = {"betas": [FALLBACK_BETA], "fallbacks": "default"}

    with client.beta.messages.stream(
        model=model,
        max_tokens=MAX_OUTPUT_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": build_user_prompt(task, document, question)}
        ],
        # "effort" controls how hard the model thinks: low, medium, high...
        output_config={"effort": "medium"},
        **extra,
    ) as stream:
        for text in stream.text_stream:
            yield text
        final = stream.get_final_message()

    # Tell the user if the answer ended for an unusual reason.
    if final.stop_reason == "refusal":
        yield "\n\n*The model declined to answer this request.*"
    elif final.stop_reason == "max_tokens":
        yield "\n\n*The answer was cut short because it hit the length limit.*"


def friendly_error(error: Exception) -> str:
    """Turn a technical error into a message a non-programmer can act on."""
    if isinstance(error, anthropic.AuthenticationError):
        return "Your API key wasn't accepted. Check ANTHROPIC_API_KEY in your .env file."
    if isinstance(error, anthropic.PermissionDeniedError):
        return "Your API key doesn't have permission for this model."
    if isinstance(error, anthropic.NotFoundError):
        return "That model name wasn't found. Check CLAUDE_MODEL in your .env file."
    if isinstance(error, anthropic.RateLimitError):
        return "Too many requests right now. Wait a minute and try again."
    if isinstance(error, anthropic.APIStatusError):
        return f"The AI service returned an error ({error.status_code}). Try again shortly."
    if isinstance(error, anthropic.APIConnectionError):
        return "Couldn't reach the AI service. Check your internet connection."
    if isinstance(error, TypeError) and "authentication" in str(error).lower():
        return (
            "No API key found. Add ANTHROPIC_API_KEY to your .env file, "
            "or sign in with `ant auth login`."
        )
    return f"Something went wrong: {error}"
