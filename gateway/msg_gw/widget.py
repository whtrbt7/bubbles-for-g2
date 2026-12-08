"""Even G2 Dashboard Widget: a read-only recent-texts summary served by the gateway.

The phone App polls GET /widget?k=<widget key>. Widgets can't send an Authorization header, so
the key is a query parameter. It is derived from the app token (HMAC), so it needs no extra
setup, only unlocks this summary, and changes whenever the app token is rotated.
"""
import base64
import hashlib
import hmac
import time
import unicodedata
from typing import Any, Iterable

MAX_BYTES = 512                    # Even widget limit for refreshed text, per container
CARD_COLS, WIDE_COLS = 30, 50
CARD_LINES, RECENT_LINES, STATUS_LINES = 10, 6, 4
_LABEL = b"bubbles-widget-v1"


def widget_key(api_token: str) -> str:
    digest = hmac.new(api_token.encode(), _LABEL, hashlib.sha256).digest()
    return base64.urlsafe_b64encode(digest).decode().rstrip("=")[:32]


def valid_key(key: str, api_token: str) -> bool:
    return bool(key) and hmac.compare_digest(key, widget_key(api_token))


def _plain(text: str) -> str:
    """Drop emoji/symbols (the G2 font renders them blank) and collapse whitespace."""
    kept = "".join(ch for ch in text if unicodedata.category(ch) not in ("So", "Sk", "Cs", "Cf"))
    return " ".join(kept.split())


def _clip(text: str, cols: int) -> str:
    return text if len(text) <= cols else text[: cols - 1] + "…"


def _fit(lines: Iterable[str], max_lines: int) -> str:
    out: list[str] = []
    for line in list(lines)[:max_lines]:
        if len("\n".join(out + [line]).encode()) > MAX_BYTES:
            break
        out.append(line)
    return "\n".join(out)


def _line(chat: dict[str, Any], cols: int) -> str:
    mark = "*" if chat.get("unread") else " "
    name = _plain(chat.get("name", "")) or "?"
    text = _plain(chat.get("lastText", "")) or "(attachment)"
    you = "You: " if chat.get("fromMe") else ""
    return _clip(f"{mark}{name}: {you}{text}", cols)


def build_text(chats: list[dict[str, Any]], now: float | None = None) -> dict[str, str]:
    """Card + Expanded strings from shaped chats (newest first)."""
    unread = sum(1 for c in chats if c.get("unread"))
    head = f"TEXTS · {unread} unread" if unread else "TEXTS · all read"
    when = time.strftime("%-I:%M %p", time.localtime(now or time.time()))
    if not chats:
        return {"card": f"{head}\nNo conversations yet", "recent": head, "status": f"Updated {when}"}
    return {
        "card": _fit([head] + [_line(c, CARD_COLS) for c in chats], CARD_LINES),
        "recent": _fit([head] + [_line(c, WIDE_COLS) for c in chats], RECENT_LINES),
        "status": _fit([f"* = unread · Updated {when}"], STATUS_LINES),
    }
