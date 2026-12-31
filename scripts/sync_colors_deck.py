#!/usr/bin/env python3
"""Sync the ColorTrilingual note type, German::Colors deck, and color notes via AnkiConnect."""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import string
import urllib.request
from typing import Any

ANKI_URL = "http://127.0.0.1:8765"
DECK_NAME = "German::Colors"
MODEL_NAME = "ColorTrilingual"
DEFAULT_DATA_PATH = pathlib.Path(__file__).resolve().parent.parent / "data" / "colors.json"

KEY_RE = re.compile(r"^[a-z0-9-]+$")
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

LANGS: tuple[tuple[str, str], ...] = (
    ("RU", "Russian"),
    ("EN", "English"),
    ("DE", "German"),
)

FIELDS = [
    "Key",
    "Hex",
    "RangeHexes",
    "HueFamily",
    "Tier",
    "RU",
    "RU_Alt",
    "EN",
    "EN_Alt",
    "EN_IPA",
    "DE",
    "DE_Alt",
    "DE_IPA",
    "Anchor",
    "Nuance",
    "NeighborsJSON",
]

CALIB_BAR_HTML = """\
    <div class="ct-calib" title="Neutral calibration bar (White / 50% Gray / Black)">
      <div class="ct-calib-w"></div><div class="ct-calib-g"></div><div class="ct-calib-b"></div>
    </div>"""

CSS = """\
:root {
  color-scheme: light dark;
  --ct-bg: #f6f7f9;
  --ct-surface: #ffffff;
  --ct-text: #1c2026;
  --ct-muted: #5f6875;
  --ct-border: #dce1e8;
  --ct-pill-bg: #edf0f5;
  --ct-warn-bg: #fff8e6;
  --ct-warn-border: #e5b84b;
  --ct-warn-text: #594100;
  --ct-ok: #1f9d55;
  --ct-err: #d64545;
  --ct-accent: #2f6fed;
}

.nightMode, .night_mode {
  --ct-bg: #1e2024;
  --ct-surface: #272a30;
  --ct-text: #eceff4;
  --ct-muted: #a0a8b8;
  --ct-border: #3a3f4b;
  --ct-pill-bg: #323640;
  --ct-warn-bg: #332c1a;
  --ct-warn-border: #b38b2d;
  --ct-warn-text: #f3d58d;
}

.card {
  font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  font-size: 16px;
  line-height: 1.45;
  color: var(--ct-text);
  background-color: var(--ct-bg);
  margin: 0;
  padding: 16px;
  text-align: center;
}

.ct-wrap {
  max-width: 560px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.ct-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  color: var(--ct-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.ct-pill {
  background: var(--ct-pill-bg);
  color: var(--ct-text);
  padding: 3px 9px;
  border-radius: 999px;
  font-weight: 600;
  font-size: 12px;
}

.ct-lang-badge {
  background: var(--ct-accent);
  color: #ffffff;
  padding: 3px 10px;
  border-radius: 999px;
  font-weight: 700;
  font-size: 12px;
  letter-spacing: 0.08em;
}

/* Fixed perceptual neutral surround — immune to light/dark mode & WebView force-dark */
.ct-stage {
  color-scheme: light;
  forced-color-adjust: none;
  background-color: #808080 !important;
  border-radius: 14px;
  padding: 18px 18px 14px;
  box-shadow: inset 0 0 0 1px rgba(0, 0, 0, 0.18);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.ct-calib {
  display: flex;
  width: 100%;
  max-width: 240px;
  height: 6px;
  border-radius: 3px;
  overflow: hidden;
  opacity: 0.9;
}
.ct-calib-w { flex: 1; background: #ffffff !important; }
.ct-calib-g { flex: 1; background: #808080 !important; }
.ct-calib-b { flex: 1; background: #111111 !important; }

.ct-swatch-main {
  width: 220px;
  height: 150px;
  border-radius: 10px;
}

.ct-range {
  display: flex;
  gap: 0;
  border-radius: 8px;
  overflow: hidden;
  width: 168px;
  height: 24px;
}

.ct-range-chip {
  flex: 1;
  height: 100%;
}

.ct-range-marker {
  font-size: 9px;
  line-height: 1;
  color: #e6e8ec !important;
  margin-top: -8px;
}

.ct-prompt-word {
  font-size: 30px;
  font-weight: 750;
  letter-spacing: 0.01em;
  margin-top: 2px;
}

.ct-prompt-alt {
  font-size: 14px;
  color: var(--ct-muted);
  margin-top: -8px;
}

.ct-sub {
  font-size: 13px;
  color: var(--ct-muted);
}

/* Interactive 6-swatch picker */
.ct-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  width: 100%;
}

.ct-choice {
  background: transparent;
  border: none;
  padding: 0;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  color: #ffffff;
  font-family: inherit;
}

.ct-choice-box {
  width: 100%;
  aspect-ratio: 4 / 3;
  border-radius: 8px;
  border: 3px solid transparent;
  transition: transform 0.12s ease, border-color 0.12s ease;
}

.ct-choice:hover .ct-choice-box {
  transform: translateY(-2px);
}

.ct-choice.is-correct .ct-choice-box {
  border: 3px solid #38d977 !important;
}

.ct-choice.is-wrong .ct-choice-box {
  border: 3px solid #ff5c5c !important;
  opacity: 0.85;
}

.ct-choice-label {
  font-size: 12px;
  font-weight: 600;
  color: #f4f6f8 !important;
  background: rgba(17, 17, 17, 0.72) !important;
  padding: 2px 6px;
  border-radius: 5px;
  min-height: 18px;
  opacity: 0;
  transition: opacity 0.15s ease;
  word-break: break-word;
}

.ct-grid.is-revealed .ct-choice-label {
  opacity: 1;
}

.ct-feedback {
  font-size: 14px;
  font-weight: 700;
  min-height: 20px;
  color: #ffffff !important;
}
.ct-feedback.is-ok { color: #b8ffd2 !important; }
.ct-feedback.is-err { color: #ffd0d0 !important; }

/* Back card panels */
.ct-answer-box {
  background: var(--ct-surface);
  border: 1px solid var(--ct-border);
  border-radius: 12px;
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.ct-answer-primary {
  font-size: 28px;
  font-weight: 800;
}

.ct-answer-alt {
  font-size: 14px;
  color: var(--ct-muted);
  margin-top: -6px;
}

.ct-ipa {
  font-family: "DejaVu Sans", "Noto Sans", system-ui, sans-serif;
  font-size: 14px;
  font-weight: 500;
  color: var(--ct-accent);
  letter-spacing: 0.01em;
}

.ct-answer-ipa {
  margin-top: -6px;
  font-size: 16px;
}

.ct-lang-ipa {
  font-size: 12.5px;
  margin-top: 2px;
}

.ct-trilingual {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--ct-border);
  text-align: left;
}

.ct-lang-col {
  background: var(--ct-pill-bg);
  border-radius: 8px;
  padding: 8px 10px;
}

.ct-lang-col.is-target {
  outline: 2px solid var(--ct-accent);
}

.ct-lang-tag {
  font-size: 11px;
  font-weight: 700;
  color: var(--ct-muted);
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.ct-lang-val {
  font-size: 15px;
  font-weight: 700;
  margin-top: 2px;
}

.ct-lang-syn {
  font-size: 12px;
  color: var(--ct-muted);
  margin-top: 2px;
}

.ct-meta {
  background: var(--ct-surface);
  border: 1px solid var(--ct-border);
  border-radius: 12px;
  padding: 12px 14px;
  text-align: left;
  font-size: 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.ct-meta:empty {
  display: none;
}

.ct-nuance {
  background: var(--ct-warn-bg);
  border-left: 3px solid var(--ct-warn-border);
  color: var(--ct-warn-text);
  padding: 8px 10px;
  border-radius: 6px;
  font-size: 13.5px;
}

/* Contrastive neighbors strip on back — borderless + edge-to-edge abutment */
.ct-neighbors-title {
  font-size: 12px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #f4f6f8 !important;
  align-self: flex-start;
}

.ct-abut {
  display: flex;
  width: 100%;
  height: 40px;
  border-radius: 8px;
  overflow: hidden;
  gap: 0;
}

.ct-abut-seg {
  flex: 1;
  height: 100%;
}

.ct-abut-markers {
  display: flex;
  width: 100%;
  margin-top: -8px;
}

.ct-abut-mark {
  flex: 1;
  text-align: center;
  font-size: 10px;
  line-height: 1;
  color: #ffffff !important;
}

.ct-neighbors {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  width: 100%;
}

.ct-nb-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  text-align: left;
}

.ct-nb-chip {
  height: 44px;
  border-radius: 6px;
}

.ct-nb-text {
  background: rgba(17, 17, 17, 0.72) !important;
  color: #f4f6f8 !important;
  border-radius: 6px;
  padding: 4px 6px;
  font-size: 11px;
  line-height: 1.3;
}

.ct-nb-item.is-self .ct-nb-text {
  background: rgba(17, 17, 17, 0.92) !important;
  outline: 2px solid #ffffff;
}

.ct-nb-text b {
  color: #ffffff !important;
}

.ct-hex-code {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 12px;
  color: #f0f2f5 !important;
  background: rgba(17, 17, 17, 0.55) !important;
  padding: 2px 8px;
  border-radius: 999px;
}
"""

SWATCH_TO_LANG_FRONT_TPL = string.Template("""\
<div class="ct-wrap">
  <div class="ct-header">
    <span class="ct-pill">{{HueFamily}}</span>
    <span class="ct-lang-badge">Swatch → $lang_code</span>
  </div>
  <div class="ct-stage">
$calib_bar
    <div class="ct-swatch-main" style="background-color: {{Hex}};"></div>
  </div>
  <div class="ct-sub">Name this shade in <b>$lang_label</b></div>
</div>
""")

LANG_TO_SWATCH_FRONT_TPL = string.Template("""\
<div class="ct-wrap">
  <div class="ct-header">
    <span class="ct-pill">{{HueFamily}}</span>
    <span class="ct-lang-badge">$lang_code → Pick Swatch</span>
  </div>
  <div class="ct-prompt-word">{{$field_name}}</div>
  {{#$alt_field}}<div class="ct-prompt-alt">{{$alt_field}}</div>{{/$alt_field}}
  <div class="ct-stage">
$calib_bar
    <div id="ct-picker-grid" class="ct-grid"></div>
    <div id="ct-picker-feedback" class="ct-feedback">Tap the matching swatch</div>
  </div>
  <div id="ct-meta-data" hidden
       data-hex="{{Hex}}"
       data-ru="{{RU}}"
       data-en="{{EN}}"
       data-de="{{DE}}"
       data-lang="$lang_key"></div>
  <div id="ct-neighbors-data" hidden>{{NeighborsJSON}}</div>
</div>
<script>
(() => {
  const meta = document.getElementById("ct-meta-data");
  const grid = document.getElementById("ct-picker-grid");
  const fb = document.getElementById("ct-picker-feedback");
  const rawNb = document.getElementById("ct-neighbors-data");
  if (!meta || !grid || !rawNb) return;

  const lang = meta.dataset.lang || "en";
  let neighbors = [];
  try {
    const parsed = JSON.parse(rawNb.textContent || "[]");
    neighbors = Array.isArray(parsed) ? parsed : (parsed.picker || parsed.back || []);
  } catch (_) {
    neighbors = [];
  }

  const items = [
    {
      hex: meta.dataset.hex,
      label: meta.dataset[lang] || meta.dataset.en,
      isTarget: true,
    },
    ...neighbors.slice(0, 5).map((n) => ({
      hex: n.hex,
      label: n[lang] || n.en || n.hex,
      isTarget: false,
    })),
  ];

  for (let i = items.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [items[i], items[j]] = [items[j], items[i]];
  }

  let locked = false;
  grid.innerHTML = "";
  items.forEach((item) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "ct-choice";

    const box = document.createElement("div");
    box.className = "ct-choice-box";
    box.style.backgroundColor = item.hex;

    const lbl = document.createElement("div");
    lbl.className = "ct-choice-label";
    lbl.textContent = item.label;

    btn.appendChild(box);
    btn.appendChild(lbl);
    btn.addEventListener("click", () => {
      if (locked) return;
      locked = true;
      grid.classList.add("is-revealed");
      const allBtns = grid.querySelectorAll(".ct-choice");
      items.forEach((it, idx) => {
        if (it.isTarget) allBtns[idx].classList.add("is-correct");
      });
      if (item.isTarget) {
        fb.textContent = "✓ Correct!";
        fb.className = "ct-feedback is-ok";
      } else {
        btn.classList.add("is-wrong");
        fb.textContent = "✗ That was: " + item.label;
        fb.className = "ct-feedback is-err";
      }
    });
    grid.appendChild(btn);
  });
})();
</script>
""")

BACK_TPL = string.Template("""\
<div class="ct-wrap">
  <div class="ct-header">
    <span class="ct-pill">{{HueFamily}} · Tier {{Tier}}</span>
    <span class="ct-lang-badge">$lang_code</span>
  </div>

  <div class="ct-stage">
$calib_bar
    <div class="ct-swatch-main" style="background-color: {{Hex}};"></div>
    <div id="ct-range-strip" class="ct-range"></div>
    <div class="ct-range-marker" title="Center chip is canonical">▲</div>
    <span class="ct-hex-code">{{Hex}}</span>
  </div>

  <div class="ct-answer-box">
    <div class="ct-answer-primary">{{$field_name}}</div>
    $primary_ipa_html
    {{#$alt_field}}<div class="ct-answer-alt">{{$alt_field}}</div>{{/$alt_field}}
    <div class="ct-trilingual">
      <div class="ct-lang-col $ru_cls">
        <div class="ct-lang-tag">RU</div>
        <div class="ct-lang-val">{{RU}}</div>
        {{#RU_Alt}}<div class="ct-lang-syn">{{RU_Alt}}</div>{{/RU_Alt}}
      </div>
      <div class="ct-lang-col $en_cls">
        <div class="ct-lang-tag">EN</div>
        <div class="ct-lang-val">{{EN}}</div>
        {{#EN_IPA}}<div class="ct-ipa ct-lang-ipa">{{EN_IPA}}</div>{{/EN_IPA}}
        {{#EN_Alt}}<div class="ct-lang-syn">{{EN_Alt}}</div>{{/EN_Alt}}
      </div>
      <div class="ct-lang-col $de_cls">
        <div class="ct-lang-tag">DE</div>
        <div class="ct-lang-val">{{DE}}</div>
        {{#DE_IPA}}<div class="ct-ipa ct-lang-ipa">{{DE_IPA}}</div>{{/DE_IPA}}
        {{#DE_Alt}}<div class="ct-lang-syn">{{DE_Alt}}</div>{{/DE_Alt}}
      </div>
    </div>
  </div>

  <div class="ct-meta">{{#Anchor}}<div><b>Anchor:</b> {{Anchor}}</div>{{/Anchor}}{{#Nuance}}<div class="ct-nuance"><b>Nuance:</b> {{Nuance}}</div>{{/Nuance}}</div>

  <div class="ct-stage">
    <div class="ct-neighbors-title">Closest Neighbors (Edge-to-Edge &amp; Labeled)</div>
    <div id="ct-abut-strip" class="ct-abut"></div>
    <div id="ct-abut-markers" class="ct-abut-markers"></div>
    <div id="ct-neighbors-grid" class="ct-neighbors"></div>
  </div>

  <div id="ct-back-meta" hidden
       data-hex="{{Hex}}"
       data-range="{{RangeHexes}}"
       data-ru="{{RU}}"
       data-en="{{EN}}"
       data-de="{{DE}}"
       data-lang="$lang_key"></div>
  <div id="ct-back-neighbors" hidden>{{NeighborsJSON}}</div>
</div>
<script>
(() => {
  const meta = document.getElementById("ct-back-meta");
  const rangeEl = document.getElementById("ct-range-strip");
  const abutEl = document.getElementById("ct-abut-strip");
  const abutMarksEl = document.getElementById("ct-abut-markers");
  const nbGrid = document.getElementById("ct-neighbors-grid");
  const rawNb = document.getElementById("ct-back-neighbors");
  if (!meta) return;

  const primaryLang = meta.dataset.lang || "en";
  const otherLangs = ["ru", "en", "de"].filter((k) => k !== primaryLang);

  if (rangeEl) {
    const hexes = (meta.dataset.range || "")
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    rangeEl.innerHTML = "";
    hexes.forEach((h) => {
      const chip = document.createElement("div");
      chip.className = "ct-range-chip";
      chip.style.backgroundColor = h;
      chip.title = h;
      rangeEl.appendChild(chip);
    });
  }

  if (nbGrid && rawNb) {
    let neighbors = [];
    try {
      const parsed = JSON.parse(rawNb.textContent || "[]");
      neighbors = Array.isArray(parsed) ? parsed : (parsed.back || parsed.picker || []);
    } catch (_) {
      neighbors = [];
    }
    const all = [
      {
        hex: meta.dataset.hex,
        ru: meta.dataset.ru,
        en: meta.dataset.en,
        de: meta.dataset.de,
        isSelf: true,
      },
      ...neighbors.slice(0, 5).map((n) => ({ ...n, isSelf: false })),
    ];
    if (abutEl && abutMarksEl) {
      abutEl.innerHTML = "";
      abutMarksEl.innerHTML = "";
      all.forEach((item) => {
        const seg = document.createElement("div");
        seg.className = "ct-abut-seg";
        seg.style.backgroundColor = item.hex;
        seg.title = (item[primaryLang] || "") + " (" + item.hex + ")";
        abutEl.appendChild(seg);

        const mk = document.createElement("div");
        mk.className = "ct-abut-mark";
        mk.textContent = item.isSelf ? "▲" : "";
        abutMarksEl.appendChild(mk);
      });
    }
    nbGrid.innerHTML = "";
    all.forEach((item) => {
      const card = document.createElement("div");
      card.className = "ct-nb-item" + (item.isSelf ? " is-self" : "");

      const chip = document.createElement("div");
      chip.className = "ct-nb-chip";
      chip.style.backgroundColor = item.hex;

      const txt = document.createElement("div");
      txt.className = "ct-nb-text";
      const bold = document.createElement("b");
      bold.textContent = (item.isSelf ? "★ " : "") + (item[primaryLang] || "");
      txt.appendChild(bold);
      txt.appendChild(document.createElement("br"));
      const secondary = otherLangs.map((k) => item[k] || "").filter(Boolean).join(" · ");
      txt.appendChild(document.createTextNode(secondary));

      card.appendChild(chip);
      card.appendChild(txt);
      nbGrid.appendChild(card);
    });
  }
})();
</script>
""")


def build_card_templates() -> list[dict[str, str]]:
    """Return the 6 card templates (Swatch->Lang and Lang->Pick Swatch for RU, EN, DE)."""
    templates: list[dict[str, str]] = []
    for code, label in LANGS:
        alt_field = f"{code}_Alt"
        ipa_field = f"{code}_IPA" if code in ("EN", "DE") else ""
        primary_ipa_html = (
            f"{{{{#{ipa_field}}}}}<div class=\"ct-ipa ct-answer-ipa\">{{{{{ipa_field}}}}}</div>{{{{/{ipa_field}}}}}"
            if ipa_field
            else ""
        )
        back = BACK_TPL.substitute(
            calib_bar=CALIB_BAR_HTML,
            lang_code=code,
            lang_key=code.lower(),
            field_name=code,
            alt_field=alt_field,
            primary_ipa_html=primary_ipa_html,
            ru_cls="is-target" if code == "RU" else "",
            en_cls="is-target" if code == "EN" else "",
            de_cls="is-target" if code == "DE" else "",
        )
        templates.append(
            {
                "Name": f"Swatch -> {code}",
                "Front": SWATCH_TO_LANG_FRONT_TPL.substitute(
                    calib_bar=CALIB_BAR_HTML,
                    lang_code=code,
                    lang_label=label,
                ),
                "Back": back,
            }
        )
        templates.append(
            {
                "Name": f"{code} -> Pick Swatch",
                "Front": LANG_TO_SWATCH_FRONT_TPL.substitute(
                    calib_bar=CALIB_BAR_HTML,
                    lang_code=code,
                    lang_key=code.lower(),
                    field_name=code,
                    alt_field=alt_field,
                ),
                "Back": back,
            }
        )
    return templates


def validate_colors(colors: list[dict[str, Any]]) -> None:
    """Validate color records before mutating Anki."""
    seen_keys: set[str] = set()
    for idx, color in enumerate(colors):
        key = color.get("key")
        if not isinstance(key, str) or not KEY_RE.match(key):
            msg = f"colors[{idx}]: invalid key {key!r} (must match ^[a-z0-9-]+$)"
            raise ValueError(msg)
        if key in seen_keys:
            msg = f"Duplicate color key: {key!r}"
            raise ValueError(msg)
        seen_keys.add(key)

        main_hex = color.get("hex")
        if not isinstance(main_hex, str) or not HEX_RE.match(main_hex):
            msg = f"{key}: invalid hex {main_hex!r}"
            raise ValueError(msg)

        for req in ("hue_family", "tier", "ru", "en", "de"):
            if not color.get(req):
                msg = f"{key}: missing required field {req!r}"
                raise ValueError(msg)

        range_hexes = color.get("range_hexes") or [main_hex]
        for rh in range_hexes:
            if not isinstance(rh, str) or not HEX_RE.match(rh):
                msg = f"{key}: invalid range hex {rh!r}"
                raise ValueError(msg)

        for list_name in ("neighbors", "picker_neighbors"):
            seen_hexes = {main_hex.upper()}
            for nb in color.get(list_name) or []:
                nb_hex = nb.get("hex")
                if not isinstance(nb_hex, str) or not HEX_RE.match(nb_hex):
                    msg = f"{key}: invalid {list_name} hex {nb_hex!r}"
                    raise ValueError(msg)
                if nb_hex.upper() in seen_hexes:
                    msg = f"{key}: duplicate or self-overlapping {list_name} hex {nb_hex!r}"
                    raise ValueError(msg)
                seen_hexes.add(nb_hex.upper())


def invoke(action: str, **params: Any) -> Any:
    """Send a JSON-RPC request to AnkiConnect."""
    payload = json.dumps({"action": action, "version": 6, "params": params}).encode("utf-8")
    req = urllib.request.Request(
        ANKI_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("error"):
        msg = f"AnkiConnect error for {action}: {data['error']}"
        raise RuntimeError(msg)
    return data["result"]


def ensure_deck(deck_name: str) -> None:
    """Create the target deck if it does not exist."""
    invoke("createDeck", deck=deck_name)


def ensure_model() -> str:
    """Create or update the ColorTrilingual note type and return status ('created' or 'updated')."""
    models: list[str] = invoke("modelNames")
    templates = build_card_templates()

    if MODEL_NAME not in models:
        invoke(
            "createModel",
            modelName=MODEL_NAME,
            inOrderFields=FIELDS,
            css=CSS,
            isCloze=False,
            cardTemplates=templates,
        )
        return "created"

    existing_fields: list[str] = invoke("modelFieldNames", modelName=MODEL_NAME)
    for idx, field_name in enumerate(FIELDS):
        if field_name not in existing_fields:
            invoke("modelFieldAdd", modelName=MODEL_NAME, fieldName=field_name, index=idx)
            existing_fields.insert(idx, field_name)

    invoke("updateModelStyling", model={"name": MODEL_NAME, "css": CSS})
    tpl_map = {t["Name"]: {"Front": t["Front"], "Back": t["Back"]} for t in templates}
    invoke("updateModelTemplates", model={"name": MODEL_NAME, "templates": tpl_map})
    return "updated"


def _esc(val: Any) -> str:
    """Escape text for safe storage inside Anki HTML fields."""
    return html.escape("" if val is None else str(val), quote=True)


def color_to_fields(color: dict[str, Any]) -> dict[str, str]:
    """Convert a validated color JSON record into HTML-safe Anki note fields."""
    range_hexes = color.get("range_hexes") or [color["hex"]]
    back_neighbors = color.get("neighbors") or []
    picker_neighbors = color.get("picker_neighbors") or back_neighbors
    neighbors_payload = {"back": back_neighbors, "picker": picker_neighbors}
    return {
        "Key": str(color["key"]),
        "Hex": str(color["hex"]),
        "RangeHexes": ",".join(range_hexes),
        "HueFamily": _esc(color["hue_family"]),
        "Tier": _esc(color["tier"]),
        "RU": _esc(color["ru"]),
        "RU_Alt": _esc(color.get("ru_alt")),
        "EN": _esc(color["en"]),
        "EN_Alt": _esc(color.get("en_alt")),
        "EN_IPA": _esc(color.get("en_ipa")),
        "DE": _esc(color["de"]),
        "DE_Alt": _esc(color.get("de_alt")),
        "DE_IPA": _esc(color.get("de_ipa")),
        "Anchor": _esc(color.get("anchor")),
        "Nuance": _esc(color.get("nuance")),
        "NeighborsJSON": _esc(json.dumps(neighbors_payload, ensure_ascii=False)),
    }


def upsert_color(deck_name: str, color: dict[str, Any]) -> tuple[str, int]:
    """Create or update a single color note by its Key field."""
    key = color["key"]
    fields = color_to_fields(color)
    hue_tag = color["hue_family"].lower().replace(" ", "-")
    tags = [
        "colors",
        f"colors::tier{color['tier']}",
        f"colors::hue::{hue_tag}",
    ]

    existing: list[int] = invoke(
        "findNotes",
        query=f'note:"{MODEL_NAME}" "Key:{key}"',
    )
    if len(existing) > 1:
        msg = f"Multiple existing notes found for Key={key!r}: {existing}"
        raise RuntimeError(msg)

    if existing:
        note_id = existing[0]
        invoke("updateNote", note={"id": note_id, "fields": fields, "tags": tags})
        return ("updated", note_id)

    note_id = invoke(
        "addNote",
        note={
            "deckName": deck_name,
            "modelName": MODEL_NAME,
            "fields": fields,
            "tags": tags,
        },
    )
    return ("created", note_id)


def main() -> None:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Sync ColorTrilingual deck to Anki via AnkiConnect.")
    parser.add_argument("--data", type=pathlib.Path, default=DEFAULT_DATA_PATH, help="Path to colors JSON.")
    parser.add_argument("--deck", default=DECK_NAME, help="Target Anki deck name.")
    parser.add_argument("--limit", type=int, default=None, help="Optional limit on number of notes to sync.")
    args = parser.parse_args()

    if args.limit is not None and args.limit < 0:
        parser.error("--limit must be >= 0")

    colors: list[dict[str, Any]] = json.loads(args.data.read_text(encoding="utf-8"))
    validate_colors(colors)
    if args.limit is not None:
        colors = colors[: args.limit]

    ensure_deck(args.deck)
    model_status = ensure_model()
    print(f"Deck:  {args.deck} (ready)")
    print(f"Model: {MODEL_NAME} ({model_status}, {len(FIELDS)} fields, 6 card templates)")

    for color in colors:
        action, note_id = upsert_color(args.deck, color)
        print(f"  - {color['key']:14s} [{color['hex']}] -> {action} (noteId={note_id})")


if __name__ == "__main__":
    main()
