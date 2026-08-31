from __future__ import annotations

from typing import Any


def extract_final_message_text(result: dict[str, Any]) -> str:
    messages = result.get("messages") or []
    if not messages:
        return ""

    message = messages[-1]
    content_blocks = getattr(message, "content_blocks", None)
    if content_blocks:
        return _content_blocks_to_text(content_blocks)

    content = getattr(message, "content", message)
    return _content_to_text(content)


def _content_blocks_to_text(blocks: list[Any]) -> str:
    parts: list[str] = []
    for block in blocks:
        if isinstance(block, dict):
            text = block.get("text") or block.get("content")
            if text:
                parts.append(str(text))
        elif isinstance(block, str):
            parts.append(block)
    return "\n".join(parts).strip()


def _content_to_text(content: Any) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return _content_blocks_to_text(content)

    if content is None:
        return ""

    return str(content)
