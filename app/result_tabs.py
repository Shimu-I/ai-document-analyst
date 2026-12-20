"""Open files of the Result page, kept as a list of tokens (a history id, or "sN" for a result not saved to history).
Pure functions, so the rules are easy to test."""
from __future__ import annotations


def add(tabs: list, tokens) -> list:
    """The tabs with the new tokens appended; one that is already open is not repeated."""
    out = list(tabs)
    for t in tokens:
        if t not in out:
            out.append(t)
    return out


def close(tabs: list, active) -> tuple[list, object]:
    """Close the active tab. The neighbour on the left (or the new first one) becomes active; None when nothing is left."""
    if active not in tabs:
        return list(tabs), (tabs[0] if tabs else None)
    i = tabs.index(active)
    rest = [t for t in tabs if t != active]
    if not rest:
        return [], None
    return rest, rest[max(0, i - 1)]


def short(name: str, limit: int = 26) -> str:
    """A file name that fits on a tab: the end of a long name is cut, the extension is kept."""
    if len(name) <= limit:
        return name
    stem, dot, ext = name.rpartition(".")
    if dot and len(ext) <= 5:
        return stem[: max(1, limit - len(ext) - 2)] + "…." + ext
    return name[: limit - 1] + "…"


def forget(state, key: str) -> None:
    """Remove the cached work of a closed file (page pictures, comparison, selections) from the session."""
    for k in list(state.keys()):
        if isinstance(k, str) and (k.endswith("_" + key) or ("_" + key + "_") in k):
            del state[k]
