#!/usr/bin/env python3
"""Inspect an Anki note (by noteId or cardId) with all sibling cards and review stats."""

import json
import sys
import urllib.request
from datetime import datetime

ANKI_URL = "http://127.0.0.1:8765"
QUEUE_MAP = {-3: "sched_buried", -2: "user_buried", -1: "suspended", 0: "new", 1: "learn", 2: "review", 3: "day_learn"}


def invoke(action: str, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode("utf-8")
    req = urllib.request.Request(ANKI_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("error"):
        raise RuntimeError(f"AnkiConnect error for {action}: {data['error']}")
    return data["result"]


def fmt_dur(ms: int) -> str:
    sec = ms / 1000.0
    if sec >= 60:
        m, s = divmod(int(round(sec)), 60)
        return f"{m}m {s:02d}s"
    return f"{sec:.0f}s"


def main():
    raw_id = int(sys.argv[1])
    notes = invoke("notesInfo", notes=[raw_id])
    if notes and notes[0].get("noteId"):
        note = notes[0]
    else:
        cards = invoke("cardsInfo", cards=[raw_id])
        if not cards:
            raise SystemExit(f"No note or card found for ID {raw_id}")
        note = invoke("notesInfo", notes=[cards[0]["note"]])[0]

    nid = note["noteId"]
    cids = note["cards"]
    cards = invoke("cardsInfo", cards=cids)
    revs = invoke("getReviewsOfCards", cards=cids)

    print(f"=== NOTE {nid} | model={note['modelName']} | tags={note['tags']} | total_cards={len(cards)} ===")
    print("\n--- FIELDS ---")
    for k, v in note["fields"].items():
        val = v.get("value", "")
        if val.strip():
            print(f"[{k}]\n{val}\n")

    print("--- CARDS ---")
    total_all_ms = 0
    for c in sorted(cards, key=lambda x: x["ord"]):
        cid = c["cardId"]
        rlist = revs.get(str(cid), [])
        t_ms = sum(r.get("time", 0) for r in rlist)
        total_all_ms += t_ms
        last5 = [
            f"{datetime.fromtimestamp(r['id']/1000).strftime('%Y-%m-%d')}:e{r['ease']}({r['time']//1000}s,ivl={r['ivl']})"
            for r in rlist[-5:]
        ]
        qname = QUEUE_MAP.get(c["queue"], str(c["queue"]))
        print(
            f"  ord={c['ord']:2d} cid={cid} queue={qname:10s} lapses={c['lapses']:2d} reps={c['reps']:3d} "
            f"ivl={c['interval']:4d}d time={fmt_dur(t_ms):>8s} deck={c['deckName']}"
        )
        if last5:
            print(f"         last 5: {', '.join(last5)}")
    print(f"\nTotal time across all {len(cards)} cards on note: {fmt_dur(total_all_ms)}")


if __name__ == "__main__":
    main()
