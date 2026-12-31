#!/usr/bin/env python3
"""Annotate the top 5 London System Chess leech notes with concise comments, arrows, circles, and textField plans."""

import argparse
import json
import urllib.request

ANKI_URL = "http://127.0.0.1:8765"

UPDATES = {
    1791828402568: {
        "textField": "London vs c5/Nc6 → c4/b5: Build pyramid (Nbd2, c3, h3, Bd3), tuck Bc2, castle, strike e4!",
        "PGN": (
            '[FEN "r1bqkb1r/pp2pppp/2n2n2/2pp4/3P1B2/4PN2/PPP2PPP/RN1QKB1R w KQkq - 3 5"]\n'
            '<br>[SetUp "1"]\n'
            '<br>[Site "https://lichess.org/study/6NwyGIKC/LeGZf7JZ"]\n'
            '<br>[UTCDate "2026.10.12"]\n'
            '<br>[UTCTime "18:05:10"]\n'
            "<br>5. Nbd2 {control e4} {[%cal Gd2e4][%csl Ge4]} "
            "e6 {[%csl Be7][%cal Bf8e7]} "
            "6. c3 {solidify d4} {[%cal Gc3d4][%csl Gd4]} "
            "Be7 {[%csl Rf4]} "
            "7. h3 {give hiding ground} {[%cal Bf4h2][%csl Bh2]} "
            "O-O "
            "8. Bd3 {aim at h7} {[%cal Gd3h7][%csl Gh7]} "
            "c4 "
            "9. Bc2 {keep diagonal} {[%cal Gc2h7]} "
            "b5 "
            "10. O-O {king safety} {[%eval 0.21]} "
            "Bb7 {[%eval 0.21]} "
            "11. e4 {central break!} {[%cal Ge4d5][%csl Ge4]}"
        ),
    },
    1791999665972: {
        "textField": "London vs QID (b6/Bb7): Bd3, h3, O-O, c3, Nbd2 — stop b5 with a4, prep e4 with Qe2.",
        "PGN": (
            '[Site "https://lichess.org/study/6NwyGIKC/PrRG4atO"]\n'
            '<br>[UTCDate "2026.10.14"]\n'
            '<br>[UTCTime "17:40:17"]\n'
            "<br>1. d4 Nf6 2. Bf4 e6 3. e3 b6 4. Nf3 Bb7 "
            "5. Bd3 {eye e4} {[%cal Gd3e4]} "
            "Be7 {[%cal Bf6h5][%csl Rf4,Bh5][%cal Rh5f4]} "
            "6. h3 {hide Bf4} {[%cal Gf4h2][%csl Gh2]} "
            "c5 "
            "7. O-O {castle early} "
            "O-O {[%eval 0.18]} "
            "8. c3 {bolster d4} {[%csl Bd4][%eval 0.18]} "
            "d6 {[%cal Re6e5]} "
            "9. Nbd2 {fight for e4} {[%cal Gd2e4,Gd3e4][%csl Ge4]} "
            "Nbd7 "
            "10. a4 {stop b5} {[%cal Ga4a5,Ga4a6][%csl Rb5]} "
            "a6 "
            "11. Qe2 {prep e4} {[%cal Ge2e4,Be3e4,Bc3c4,Bb2b4]}"
        ),
    },
    1792250932835: {
        "textField": "150 Attack vs KID (g6): Nc3 → e4 → Qd2 → O-O-O → Bh6 (trade Bg7), then f3 (guard e4, prep h4-h5).",
        "PGN": (
            '[Site "https://lichess.org/study/6NwyGIKC/hBLypUbA"]\n'
            '<br>[UTCDate "2026.10.17"]\n'
            '<br>[UTCTime "15:28:02"]\n'
            "<br>1. d4 Nf6 2. Bf4 g6 {[%eval 0.11]} "
            "3. Nc3 {prep e4} {[%cal Gc3e4,Be2e4][%eval 0]} "
            "Bg7 {[%eval 0.48]} "
            "4. e4 {claim center} {[%csl Ge4,Gd4][%eval 0.41]} "
            "d6 {[%eval 0.47]} "
            "5. Qd2 {prep Bh6, O-O-O} {[%cal Gf4h6,Gd2h6][%csl Gh6][%eval 0.57]} "
            "O-O {[%eval 0.71]} "
            "6. O-O-O {opposite castles} {[%csl Gc1,Gg8][%eval 0.99]} "
            "c6 {[%eval 0.73]} "
            "7. Bh6 {trade Bg7} {[%cal Gh6g7][%csl Rg7][%eval 0.9]} "
            "b5 {[%eval 0.73]} "
            "8. f3 {guard e4, prep h4} {[%cal Rf6e4][%csl Re4][%cal Gf3e4,Bh2h4,Bh4h5][%eval 0.69]}"
        ),
    },
    1792087161921: {
        "textField": "London vs b6/Bb7 + d5/c5: h3 (save Bf4), O-O, Nbd2, c3, recapture exd4 for Re1 + Ne5.",
        "PGN": (
            '[FEN "rn1qkb1r/pbpp1ppp/1p2pn2/8/3P1B2/3BPN2/PPP2PPP/RN1QK2R b KQkq - 3 5"]\n'
            '<br>[SetUp "1"]\n'
            '<br>[Site "https://lichess.org/study/6NwyGIKC/PrRG4atO"]\n'
            '<br>[UTCDate "2026.10.15"]\n'
            '<br>[UTCTime "17:57:43"]\n'
            "<br>5... Be7 {[%cal Bf6h5][%csl Rf4,Bh5][%cal Rh5f4]} "
            "6. h3 {hide Bf4} {[%cal Gf4h2][%csl Gh2]} "
            "d5 {[%cal Bd5e4][%csl Be4]} "
            "7. O-O {king safety} "
            "O-O "
            "8. Nbd2 {prep Ne5 / e4} {[%cal Gd2e4,Gf3e5][%csl Ge5]} "
            "c5 "
            "9. c3 {solidify d4} {[%cal Gc3d4][%csl Gd4]} "
            "cxd4 "
            "10. exd4 {open e-file} {[%cal Gf1e1,Gf3e5][%csl Ge5]}"
        ),
    },
    1791911161188: {
        "textField": "London vs 6...Bd6 + b6: Bg3 (invite hxg3), Bd3, strike e4!, pin Bxe4 (a8), dxc5, Qa4 (hit Nc6), Rd1 (tempo on Qd8).",
        "PGN": (
            '[FEN "r1bqkb1r/pp3ppp/2n1pn2/2pp4/3P1B2/2P1PN2/PP1N1PPP/R2QKB1R b KQkq - 0 6"]'
            '<br>[SetUp "1"]\n'
            '<br>[Site "https://lichess.org/study/6NwyGIKC/LeGZf7JZ"]\n'
            '<br>[UTCDate "2026.10.13"]\n'
            '<br>[UTCTime "17:01:42"]\n'
            "<br>6... Bd6 {[%csl Rf4]} "
            "7. Bg3 {invite hxg3} {[%cal Bd6g3,Gh2g3,Gh1h8]} "
            "O-O "
            "8. Bd3 {prep e4} {[%cal Gd3e4,Ge3e4][%csl Ge4]} "
            "b6 "
            "9. e4 {strike center!} {[%cal Ge4d5,Ge4e5][%csl Ge4]} "
            "dxe4 "
            "10. Nxe4 {tempo on Bd6} {[%cal Ge4d6,Ge4f6][%csl Rd6]} "
            "Nxe4 "
            "11. Bxe4 {pin Nc6 to Ra8} {[%cal Ge4a8][%csl Rc6,Ra8]} "
            "Bb7 "
            "12. dxc5 {open d-file} {[%cal Gd1d8][%csl Gd5]} "
            "Bxc5 "
            "13. Qa4 {hit pinned Nc6} {[%cal Ga4c6,Ge4c6][%csl Rc6]} "
            "Rc8 "
            "14. Rd1 {tempo on Qd8} {[%cal Gd1d8][%csl Rd8][%cal Be1g1]}"
        ),
    },
}

BATCH2_UPDATES = {
    1792863703712: {
        "textField": "Jobava London vs Grünfeld (d5+g6): Bh6 → Bxg7 → O-O-O → e3 → dxc5 → Bb5 (pin Nc6, then Nge2).",
        "PGN": (
            '[FEN "rnbqk2r/ppp1ppbp/5np1/3p4/3P1B2/2N5/PPPQPPPP/R3KBNR w KQkq - 2 5"]\n'
            '<br>[SetUp "1"]\n'
            '<br>[Site "https://lichess.org/study/6NwyGIKC/hBLypUbA"]\n'
            '<br>[UTCDate "2026.10.24"]\n'
            '<br>[UTCTime "17:40:49"]\n'
            "<br>5. Bh6 {trade Bg7} {[%cal Gh6g7][%csl Rg7][%eval 0.02]} "
            "O-O {[%eval 0.02]} "
            "6. Bxg7 {weaken dark sqs} {[%csl Rg7,Rf6,Rh6]} "
            "Kxg7 "
            "7. O-O-O {castle long} {[%csl Gc1]} "
            "c5 "
            "8. e3 {solidify d4} {[%cal Ge3d4][%csl Gd4]} "
            "Nc6 "
            "9. dxc5 {win c5 pawn} {[%csl Gc5]} "
            "Qa5 "
            "10. Bb5 {pin Nc6, prep Nge2} {[%cal Gb5c6,Bg1e2][%csl Rc6,Gg1][%eval 0]}"
        ),
    },
    1793564469636: {
        "textField": "Jobava London 5. h4 vs d5+g6: h4 → Nb5 (fork c7) → c3 (guard d4) → Be2 (prep h5) → a4 (clamp queenside, then Nf3-e5).",
        "PGN": (
            '[FEN "rnbqk2r/ppp1ppbp/5np1/3p4/3P1B2/2N1P3/PPP2PPP/R2QKBNR w KQkq - 2 5"]\n'
            '<br>[SetUp "1"]\n'
            '<br>[Site "https://lichess.org/study/6NwyGIKC/G7GTzuLC"]\n'
            '<br>[UTCDate "2026.11.01"]\n'
            '<br>[UTCTime "20:18:42"]\n'
            "<br>5. h4 {launch h-pawn} {[%cal Gh4h5][%csl Gh5]} "
            "c5 "
            "6. Nb5 {threaten Nc7+} {[%cal Rb5c7,Rc7a8,Rc7e8]} "
            "Na6 "
            "7. c3 {guard d4, blunt Bg7} {[%cal Gc3b4,Gc3d4][%csl Gb4,Gd4]} "
            "O-O "
            "8. Be2 {prep h5} {[%cal Ge2h5][%csl Gh5]} "
            "h6 "
            "9. a4 {clamp queenside} {[%cal Ga4b5,Bg1f3,Bf3e5][%csl Gb5]}"
        ),
    },
    1776018992498: {
        "textField": "London vs Mirroring (Bf5): Trade with Bd3, recapture Qxd3, develop Nd2 + Ngf3, then O-O + c4/e4.",
        "PGN": (
            '[Event "London: opponent mirroring"]<br>[Date "2026.04.12"]<br>[Result "*"]'
            '<br>[Variant "Standard"]<br>[ECO "D00"]<br>[Opening "Queen\'s Pawn Game: Accelerated London System"]'
            '<br>[StudyName "London"]<br>[ChapterName "opponent mirroring"]'
            '<br>[ChapterURL "https://lichess.org/study/6NwyGIKC/sTdU1IM2"]'
            '<br>[Annotator "https://lichess.org/@/ConnorMcLaud"]'
            '<br>[UTCDate "2026.04.12"]<br>[UTCTime "18:26:17"]<br><br>'
            "1. d4 d5 2. Bf4 Bf5 3. e3 e6 "
            "4. Bd3 {trade to stop mirroring} {[%cal Gd3f5][%csl Rf5]} "
            "4... Bxd3 "
            "5. Qxd3 {activate queen} {[%cal Gd3b5,Gd3e4]} "
            "c6 "
            "6. Nd2 {control e4} {[%cal Gd2e4][%csl Ge4]} "
            "Nf6 "
            "7. Ngf3 {prep O-O & Ne5} {[%cal Gf3e5][%csl Ge5]} "
            "Be7 {[%cal Ge1h1,Gc2c4,Ge3e4]} *<br><br>"
        ),
    },
}


def invoke(action: str, **params):
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode("utf-8")
    req = urllib.request.Request(ANKI_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("error"):
        raise RuntimeError(f"AnkiConnect error for {action}: {data['error']}")
    return data["result"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="Actually write updates to Anki via AnkiConnect")
    parser.add_argument("--batch", type=int, choices=[1, 2], default=1, help="Which batch of notes to update")
    parser.add_argument("--untag", action="store_true", help="Also remove the leech tag after applying")
    args = parser.parse_args()

    batch = UPDATES if args.batch == 1 else BATCH2_UPDATES
    for nid, fields in batch.items():
        if args.apply:
            invoke("updateNoteFields", note={"id": nid, "fields": fields})
            print(f"Updated note {nid}")
        else:
            print(f"[DRY RUN] Would update note {nid}: {fields['textField']}")

    if args.apply and args.untag:
        invoke("removeTags", notes=list(batch.keys()), tags="leech")
        print(f"Removed leech tag from {len(batch)} notes.")


if __name__ == "__main__":
    main()
