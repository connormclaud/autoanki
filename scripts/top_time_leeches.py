#!/usr/bin/env python3
"""Find active (non-suspended) tag:leech notes that take the most review time."""

import html
import json
import re
import time
import urllib.request
from collections import defaultdict
from datetime import datetime

ANKI_URL = "http://127.0.0.1:8765"
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def invoke(action: str, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode("utf-8")
    req = urllib.request.Request(ANKI_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("error"):
        raise RuntimeError(f"AnkiConnect error for {action}: {data['error']}")
    return data["result"]


def clean(text: str, max_len: int = 50) -> str:
    if not text:
        return ""
    text = re.sub(r"<br\s*/?>", " / ", text, flags=re.I)
    text = TAG_RE.sub("", text)
    text = html.unescape(text)
    text = WS_RE.sub(" ", text).strip()
    return text[: max_len - 1] + "…" if len(text) > max_len else text


def note_summary(note: dict) -> tuple[str, str]:
    f = note.get("fields", {})
    m = note.get("modelName", "")
    if m == "Basic (and reversed card)-7c609":
        return clean(f.get("full_d", {}).get("value", ""), 42), clean(f.get("base_e", {}).get("value", ""), 42)
    if m == "My German decks":
        return clean(f.get("base_e", {}).get("value", ""), 42), clean(f.get("base_d", {}).get("value", ""), 42)
    if m == "Goethe Vocab List":
        return clean(f.get("de_word", {}).get("value", ""), 42), clean(f.get("en_word", {}).get("value", ""), 42)
    if m in ("AnkiChess", "AnkiChess flipped"):
        pgn = f.get("PGN", {}).get("value", "")
        txt = clean(f.get("textField", {}).get("value", ""), 42)
        ev = re.search(r'\[Event\s+"([^"]+)"\]', pgn)
        site = re.search(r'\[Site\s+"([^"]+)"\]', pgn)
        label = ev.group(1) if ev else (site.group(1).replace("https://", "") if site else clean(pgn, 42))
        return clean(label, 42), txt or ("flipped" if "flipped" in m else "white/std")
    if m == "My Image Occlusion":
        return clean(f.get("Header", {}).get("value", "") or "Image Occlusion", 42), clean(
            f.get("Back Extra", {}).get("value", ""), 42
        )
    if m == "Zettelkasten":
        return clean(f.get("Front", {}).get("value", ""), 42), clean(f.get("Back", {}).get("value", ""), 42)
    if m == "poetry::page":
        return clean(f.get("Number", {}).get("value", ""), 16), clean(f.get("Text", {}).get("value", ""), 46)
    vals = [clean(v.get("value", ""), 42) for v in f.values() if v.get("value", "").strip()]
    return (vals[0] if vals else ""), (vals[1] if len(vals) > 1 else "")


def fmt_dur(ms: int) -> str:
    sec = ms / 1000.0
    if sec >= 60:
        m, s = divmod(int(round(sec)), 60)
        return f"{m}m {s:02d}s"
    return f"{sec:.0f}s"


def main():
    active_cids = invoke("findCards", query="tag:leech -is:suspended")
    cards = invoke("cardsInfo", cards=active_cids)
    note_ids = sorted({c["note"] for c in cards})
    notes = {n["noteId"]: n for n in invoke("notesInfo", notes=note_ids)}
    reviews_by_cid = invoke("getReviewsOfCards", cards=active_cids)

    now_ms = int(time.time() * 1000)
    cutoff_90d_ms = now_ms - 90 * 86400 * 1000

    by_note = defaultdict(list)
    for c in cards:
        by_note[c["note"]].append(c)

    records = []
    for nid, ncards in by_note.items():
        note = notes[nid]
        front, back = note_summary(note)
        total_ms = 0
        recent_90d_ms = 0
        total_revs = 0
        recent_90d_revs = 0
        recent_90d_lapses = 0
        last_rev_ms = 0
        for c in ncards:
            revs = reviews_by_cid.get(str(c["cardId"]), [])
            for r in revs:
                t = r.get("time", 0)
                rid = r.get("id", 0)
                total_ms += t
                total_revs += 1
                if rid > last_rev_ms:
                    last_rev_ms = rid
                if rid >= cutoff_90d_ms:
                    recent_90d_ms += t
                    recent_90d_revs += 1
                    if r.get("ease") == 1:
                        recent_90d_lapses += 1

        records.append(
            {
                "noteId": nid,
                "cardIds": [c["cardId"] for c in ncards],
                "deck": ncards[0]["deckName"],
                "model": note["modelName"],
                "front": front,
                "back": back,
                "active_cards": len(ncards),
                "lapses": sum(c.get("lapses", 0) for c in ncards),
                "reps": sum(c.get("reps", 0) for c in ncards),
                "min_ivl": min(c.get("interval", 0) for c in ncards),
                "total_ms": total_ms,
                "total_str": fmt_dur(total_ms),
                "avg_sec": round((total_ms / 1000.0) / total_revs, 1) if total_revs else 0.0,
                "recent_90d_ms": recent_90d_ms,
                "recent_90d_str": fmt_dur(recent_90d_ms),
                "recent_90d_revs": recent_90d_revs,
                "recent_90d_lapses": recent_90d_lapses,
                "last_rev": datetime.fromtimestamp(last_rev_ms / 1000).strftime("%Y-%m-%d") if last_rev_ms else "-",
            }
        )

    top_all = sorted(records, key=lambda r: -r["total_ms"])[:10]
    top_90d = sorted(records, key=lambda r: -r["recent_90d_ms"])[:10]

    print(json.dumps({"top_all_time": top_all, "top_recent_90d": top_90d}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
