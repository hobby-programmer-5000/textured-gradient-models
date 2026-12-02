import json, math, re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
BLUEPRINT = json.loads((BASE / "research" / "model_profiles_blueprint.json").read_text(encoding="utf-8"))
REPORT_KO = (BASE / "report.md").read_text(encoding="utf-8")
REPORT_EN = (BASE / "report.en.md").read_text(encoding="utf-8")

def hex_to_lab(h):
    r, g, b = int(h[1:3], 16)/255.0, int(h[3:5], 16)/255.0, int(h[5:7], 16)/255.0
    def lin(c): return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4
    rl, gl, bl = lin(r), lin(g), lin(b)
    x = rl*0.4124564 + gl*0.3575761 + bl*0.1804375
    y = rl*0.2126729 + gl*0.7151522 + bl*0.0721750
    z = rl*0.0193339 + gl*0.1191920 + bl*0.9503041
    xn, yn, zn = 0.95047, 1.00000, 1.08883
    def f(t): return t**(1/3) if t > (6/29)**3 else t/(3*(6/29)**2) + 4/29
    fx, fy, fz = f(x/xn), f(y/yn), f(z/zn)
    L = 116*fy - 16
    a = 500*(fx - fy)
    b_val = 200*(fy - fz)
    C = math.hypot(a, b_val)
    return {"L": round(L, 1), "a": round(a, 1), "b": round(b_val, 1), "C": round(C, 1)}

def parse_sections(text, is_en=False):
    sections = re.split(r"\n### (\d{2})/20\. ", text)
    out = {}
    for i in range(1, len(sections), 2):
        mid = sections[i]
        body = sections[i+1].split("\n---")[0].strip()
        lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
        mood, height_t, body_t, skin_t, face_t = "", "", "", "", ""
        for idx_ln, ln in enumerate(lines):
            if idx_ln == 0:
                continue  # heading remainder
            if is_en:
                if ln.startswith("- **Height and Division:**"):
                    height_t = ln.replace("- **Height and Division:**", "").strip()
                elif ln.startswith("- **Body and Silhouette:**"):
                    body_t = ln.replace("- **Body and Silhouette:**", "").strip()
                elif ln.startswith("- **Skin:**"):
                    skin_t = ln.replace("- **Skin:**", "").strip()
                elif ln.startswith("- **Face and Hair:**"):
                    face_t = ln.replace("- **Face and Hair:**", "").strip()
                elif not ln.startswith("- **"):
                    mood = (mood + " " + ln).strip()
            else:
                if ln.startswith("- **키 및 캐스팅 분과:**"):
                    height_t = ln.replace("- **키 및 캐스팅 분과:**", "").strip()
                elif ln.startswith("- **몸매:**"):
                    body_t = ln.replace("- **몸매:**", "").strip()
                elif ln.startswith("- **피부:**"):
                    skin_t = ln.replace("- **피부:**", "").strip()
                elif ln.startswith("- **얼굴 및 헤어:**"):
                    face_t = ln.replace("- **얼굴 및 헤어:**", "").strip()
                elif not ln.startswith("- **"):
                    mood = (mood + " " + ln).strip()
        assert mood and height_t and body_t and skin_t and face_t, f"Incomplete parse for {mid} (en={is_en})"
        out[mid] = {
            "mood": mood,
            "height": height_t,
            "body": body_t,
            "skin": skin_t,
            "face": face_t,
        }
    assert len(out) == 20
    return out

def parse_matrix(text):
    m_map = {}
    for m in re.finditer(r"^\|\s*(\d{2})\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|$", text, re.M):
        # Skip the Section 2.2 table (which has delta-L numbers in col 4 instead of cm)
        if "cm" not in m.group(4):
            continue
        m_map[m.group(1)] = {
            "division_short": m.group(3).strip(),
            "mst_short": m.group(5).strip(),
            "finish_short": m.group(6).strip(),
            "body_short": m.group(7).strip(),
            "material_short": m.group(8).strip(),
        }
    assert len(m_map) == 20, f"Expected 20 matrix rows, got {len(m_map)}"
    return m_map

ko_map = parse_sections(REPORT_KO, is_en=False)
en_map = parse_sections(REPORT_EN, is_en=True)
matrix_ko = parse_matrix(REPORT_KO)
matrix_en = parse_matrix(REPORT_EN)

ref_block = REPORT_EN.split("## References", 1)[1].strip()
refs = [ln.lstrip("- ").strip() for ln in ref_block.splitlines() if ln.strip().startswith("- ")]
assert len(refs) == 16, f"Expected 16 refs, got {len(refs)}"

CAT_GROUP = {
    "01": "runway", "02": "runway", "06": "runway", "10": "runway", "20": "runway",
    "04": "avant", "08": "avant", "13": "avant", "18": "avant", "19": "avant",
    "03": "beauty", "12": "beauty", "14": "beauty", "17": "beauty",
    "05": "resort", "07": "resort", "09": "resort", "11": "resort", "15": "resort", "16": "resort",
}
MST_BAND = {
    "01": "light", "03": "light", "05": "light", "06": "light", "08": "light", "11": "light", "12": "light", "13": "light", "19": "light",
    "04": "medium", "07": "medium", "09": "medium", "10": "medium", "14": "medium", "15": "medium", "16": "medium", "17": "medium", "18": "medium",
    "02": "deep", "20": "deep",
}

PROFILE_LABELS = {
    "03": {"en": "arched (50% peak)", "ko": "대칭 아치 (50% 정점)"},
    "04": {"en": "peak @ 75% → deep", "ko": "75% 정점 → 심화"},
    "08": {"en": "peak @ 25% → dark", "ko": "25% 정점 → 암부"},
    "09": {"en": "peak @ 75% → mid", "ko": "75% 정점 → 중명도"},
    "14": {"en": "mid-peak (50%)", "ko": "중앙 정점 (50%)"},
    "15": {"en": "mid-peak (50%)", "ko": "중앙 정점 (50%)"},
}

models_data = []
for m in BLUEPRINT["models"]:
    mid = m["id"]
    slug = m["slug"]
    portrait_rel = f"models/{mid}_{slug}.jpg"
    full_rel = f"models_fullbody/{mid}_{slug}_full.jpg"
    assert (BASE / portrait_rel).exists(), f"Missing {portrait_rel}"
    assert (BASE / full_rel).exists(), f"Missing {full_rel}"
    stop_labs = [hex_to_lab(h) for h in m["stops"]]
    prof = PROFILE_LABELS.get(mid, {
        "en": m["cielab"]["profile"].replace("->", " → "),
        "ko": m["cielab"]["profile"].replace("->", " → "),
    })
    models_data.append({
        "id": mid,
        "slug": slug,
        "title": m["title"],
        "effect": m["effect"],
        "stops": m["stops"],
        "stop_labs": stop_labs,
        "cielab": {**m["cielab"], "profile_en": prof["en"], "profile_ko": prof["ko"]},
        "height_cm": m["height_cm"],
        "casting_category": m["casting_category"],
        "cat_group": CAT_GROUP[mid],
        "mst_band": MST_BAND[mid],
        "portrait": portrait_rel,
        "fullbody": full_rel,
        "en": en_map[mid],
        "ko": ko_map[mid],
        "matrix_en": matrix_en[mid],
        "matrix_ko": matrix_ko[mid],
    })

assert len(models_data) == 20

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>20 Textured Gradients × Editorial Casting Lookbook</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&family=Noto+Sans+KR:wght@300;400;500;600&family=Noto+Serif+KR:wght@400;600&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg: #0b0b0e;
      --bg-elev: #131318;
      --bg-card: #17171d;
      --bg-glass: rgba(11, 11, 14, 0.86);
      --border: rgba(255, 255, 255, 0.09);
      --border-strong: rgba(255, 255, 255, 0.19);
      --ink: #f3f0ea;
      --ink-muted: #a6a29a;
      --ink-dim: #73706a;
      --accent: #e5c69d;
      --accent-ink: #111114;
      --chip-bg: rgba(255, 255, 255, 0.06);
      --shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
      --radius: 14px;
      --font-serif: "Cormorant Garamond", "Noto Serif KR", Georgia, serif;
      --font-sans: "Inter", "Noto Sans KR", -apple-system, BlinkMacSystemFont, sans-serif;
      --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
    }

    [data-theme="light"] {
      --bg: #f5f2ec;
      --bg-elev: #ede9e0;
      --bg-card: #ffffff;
      --bg-glass: rgba(245, 242, 236, 0.9);
      --border: rgba(20, 20, 24, 0.1);
      --border-strong: rgba(20, 20, 24, 0.22);
      --ink: #16161a;
      --ink-muted: #56544f;
      --ink-dim: #84817a;
      --accent: #18181d;
      --accent-ink: #f6f4ef;
      --chip-bg: rgba(20, 20, 24, 0.055);
      --shadow: 0 20px 50px rgba(20, 18, 14, 0.12);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }
    body {
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
      min-height: 100vh;
      transition: background 0.25s ease, color 0.25s ease;
    }

    a { color: inherit; text-decoration: none; }
    button { font-family: inherit; cursor: pointer; border: none; background: none; color: inherit; }

    /* Hero Masthead */
    .masthead {
      max-width: 1480px;
      margin: 0 auto;
      padding: 38px 28px 28px;
      border-bottom: 1px solid var(--border);
    }
    .masthead-top {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;
      margin-bottom: 26px;
    }
    .kicker {
      font-family: var(--font-mono);
      font-size: 11px;
      letter-spacing: 0.16em;
      text-transform: uppercase;
      color: var(--ink-muted);
      display: flex;
      align-items: center;
      gap: 10px;
    }
    .kicker-dot {
      width: 6px; height: 6px; border-radius: 50%;
      background: var(--accent);
      display: inline-block;
    }
    .top-actions {
      display: flex;
      gap: 10px;
      align-items: center;
      flex-wrap: wrap;
    }
    .pill-btn {
      font-family: var(--font-mono);
      font-size: 11.5px;
      padding: 7px 13px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      background: var(--chip-bg);
      color: var(--ink);
      transition: all 0.18s ease;
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }
    .pill-btn:hover { border-color: var(--accent); transform: translateY(-1px); }

    .lang-switch {
      display: inline-flex;
      background: var(--bg-elev);
      border: 1px solid var(--border-strong);
      border-radius: 999px;
      padding: 2px;
      gap: 2px;
    }
    .lang-btn {
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 500;
      padding: 5px 11px;
      border-radius: 999px;
      color: var(--ink-muted);
      transition: all 0.16s ease;
    }
    .lang-btn.active {
      background: var(--accent);
      color: var(--accent-ink);
    }

    .hero-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.35fr) minmax(280px, 0.65fr);
      gap: 32px;
      align-items: end;
    }
    @media (max-width: 900px) {
      .hero-grid { grid-template-columns: 1fr; }
    }
    .hero-title {
      font-family: var(--font-serif);
      font-weight: 400;
      font-size: clamp(2.4rem, 5vw, 4.4rem);
      line-height: 1.04;
      letter-spacing: -0.02em;
      margin-bottom: 14px;
    }
    .hero-title em { font-style: italic; color: var(--accent); }
    .hero-sub {
      color: var(--ink-muted);
      font-size: 14.5px;
      max-width: 68ch;
      word-break: keep-all;
    }
    .kpi-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 10px;
    }
    .kpi-card {
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 13px 15px;
    }
    .kpi-val {
      font-family: var(--font-serif);
      font-size: 26px;
      line-height: 1.1;
      color: var(--ink);
    }
    .kpi-label {
      font-family: var(--font-mono);
      font-size: 10.5px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--ink-dim);
      margin-top: 4px;
    }

    /* Sticky Controls Toolbar */
    .toolbar-wrap {
      position: sticky;
      top: 0;
      z-index: 40;
      background: var(--bg-glass);
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      border-bottom: 1px solid var(--border);
    }
    .toolbar {
      max-width: 1480px;
      margin: 0 auto;
      padding: 14px 28px;
      display: flex;
      flex-direction: column;
      gap: 12px;
    }
    .toolbar-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }
    .seg-group {
      display: inline-flex;
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 3px;
      gap: 2px;
    }
    .seg-btn {
      font-size: 12.5px;
      font-weight: 500;
      padding: 6px 14px;
      border-radius: 999px;
      color: var(--ink-muted);
      transition: all 0.18s ease;
    }
    .seg-btn.active {
      background: var(--accent);
      color: var(--accent-ink);
    }
    .filter-chips {
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
      align-items: center;
    }
    .chip {
      font-size: 12px;
      padding: 6px 12px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: transparent;
      color: var(--ink-muted);
      transition: all 0.16s ease;
    }
    .chip:hover { border-color: var(--border-strong); color: var(--ink); }
    .chip.active {
      background: var(--ink);
      color: var(--bg);
      border-color: var(--ink);
      font-weight: 500;
    }
    .right-controls {
      display: flex;
      gap: 8px;
      align-items: center;
      flex-wrap: wrap;
    }
    .search-input, .select-input {
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 999px;
      color: var(--ink);
      padding: 7px 14px;
      font-size: 12.5px;
      font-family: inherit;
      outline: none;
    }
    .search-input { width: 230px; }
    .search-input:focus, .select-input:focus { border-color: var(--accent); }
    .count-badge {
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--ink-dim);
      padding-left: 4px;
    }

    /* Main Lookbook Grid */
    .main {
      max-width: 1480px;
      margin: 0 auto;
      padding: 28px 28px 64px;
    }
    .lookbook-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(310px, 1fr));
      gap: 24px;
    }
    .lookbook-grid.split-mode {
      grid-template-columns: repeat(auto-fill, minmax(520px, 1fr));
    }
    @media (max-width: 600px) {
      .lookbook-grid.split-mode { grid-template-columns: 1fr; }
    }

    .card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.25s cubic-bezier(0.2, 0.8, 0.2, 1), border-color 0.25s ease, box-shadow 0.25s ease;
    }
    .card:hover {
      transform: translateY(-4px);
      border-color: var(--border-strong);
      box-shadow: var(--shadow);
    }

    .media-stage {
      position: relative;
      background: #0d0d10;
      overflow: hidden;
      cursor: pointer;
    }
    .media-single {
      aspect-ratio: 3 / 4;
      width: 100%;
    }
    .media-split {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 2px;
      background: var(--bg);
    }
    .media-split .pane {
      position: relative;
      aspect-ratio: 3 / 4;
      overflow: hidden;
    }
    .media-stage img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: center top;
      display: block;
      transition: transform 0.55s cubic-bezier(0.2, 0.8, 0.2, 1);
    }
    .card:hover .media-stage img {
      transform: scale(1.03);
    }

    .badge-tl {
      position: absolute;
      top: 12px;
      left: 12px;
      display: flex;
      gap: 6px;
      align-items: center;
      z-index: 3;
    }
    .idx-pill {
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 500;
      padding: 4px 9px;
      border-radius: 999px;
      background: rgba(10, 10, 14, 0.72);
      color: #f5f3ee;
      backdrop-filter: blur(8px);
      border: 1px solid rgba(255, 255, 255, 0.14);
    }
    .flip-pill {
      position: absolute;
      top: 12px;
      right: 12px;
      z-index: 4;
      font-family: var(--font-mono);
      font-size: 10.5px;
      padding: 5px 10px;
      border-radius: 999px;
      background: rgba(10, 10, 14, 0.76);
      color: #f5f3ee;
      border: 1px solid rgba(255, 255, 255, 0.22);
      backdrop-filter: blur(8px);
      transition: background 0.15s ease, transform 0.15s ease;
    }
    .flip-pill:hover {
      background: var(--accent);
      color: var(--accent-ink);
      border-color: var(--accent);
    }
    .pane-tag {
      position: absolute;
      bottom: 8px;
      left: 8px;
      font-family: var(--font-mono);
      font-size: 10px;
      padding: 3px 7px;
      border-radius: 6px;
      background: rgba(10, 10, 14, 0.72);
      color: #f4f1ea;
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }

    /* Swatch Bar */
    .swatch-strip {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      height: 12px;
      width: 100%;
    }
    .swatch-cell {
      position: relative;
      cursor: pointer;
      transition: transform 0.15s ease;
    }
    .swatch-cell:hover { transform: scaleY(1.6); z-index: 2; }

    .card-body {
      padding: 16px 18px 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      flex: 1;
    }
    .card-head {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      gap: 10px;
    }
    .card-title {
      font-family: var(--font-serif);
      font-size: 25px;
      font-weight: 500;
      line-height: 1.1;
    }
    .card-effect {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--ink-muted);
      background: var(--chip-bg);
      padding: 3px 8px;
      border-radius: 6px;
      white-space: nowrap;
    }
    .card-specs {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      font-size: 11.5px;
      color: var(--ink-muted);
    }
    .spec-tag {
      padding: 2px 8px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--bg-elev);
    }
    .card-metrics {
      font-family: var(--font-mono);
      font-size: 11px;
      color: var(--ink-dim);
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
    }
    .card-excerpt {
      font-size: 13px;
      color: var(--ink-muted);
      line-height: 1.55;
      word-break: keep-all;
      display: -webkit-box;
      -webkit-line-clamp: 3;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    .card-foot {
      margin-top: auto;
      padding-top: 10px;
      border-top: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-size: 12px;
    }
    .detail-link {
      font-weight: 500;
      color: var(--accent);
      display: inline-flex;
      align-items: center;
      gap: 4px;
      white-space: nowrap;
    }
    .detail-link:hover { text-decoration: underline; }

    /* Roster Table Section */
    .section-block {
      margin-top: 64px;
      padding-top: 36px;
      border-top: 1px solid var(--border);
    }
    .section-head {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 18px;
    }
    .section-title {
      font-family: var(--font-serif);
      font-size: 32px;
      font-weight: 400;
    }
    .table-wrap {
      overflow-x: auto;
      border: 1px solid var(--border);
      border-radius: var(--radius);
      background: var(--bg-card);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
      min-width: 960px;
    }
    th, td {
      padding: 11px 14px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }
    th {
      font-family: var(--font-mono);
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--ink-dim);
      background: var(--bg-elev);
    }
    tbody tr { cursor: pointer; transition: background 0.14s ease; }
    tbody tr:hover { background: var(--chip-bg); }
    .mini-dots { display: inline-flex; gap: 3px; vertical-align: middle; margin-right: 8px; }
    .mini-dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; border: 1px solid rgba(255,255,255,0.2); }

    /* References & Ethics */
    .meta-grid {
      display: grid;
      grid-template-columns: 1fr 1.35fr;
      gap: 24px;
      margin-top: 40px;
    }
    @media (max-width: 920px) { .meta-grid { grid-template-columns: 1fr; } }
    .meta-box {
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px 24px;
    }
    .meta-box h3 {
      font-family: var(--font-serif);
      font-size: 22px;
      font-weight: 500;
      margin-bottom: 12px;
    }
    .meta-box p, .meta-box li {
      font-size: 12.5px;
      color: var(--ink-muted);
      line-height: 1.65;
      word-break: keep-all;
    }
    .ref-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 8px;
      max-height: 370px;
      overflow-y: auto;
      padding-right: 6px;
    }
    .ref-list li {
      padding-left: 16px;
      text-indent: -16px;
      font-size: 12px;
    }

    /* Detail Casting Sheet Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      z-index: 100;
      background: rgba(6, 6, 9, 0.82);
      backdrop-filter: blur(12px);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
    }
    .modal-backdrop.open { display: flex; }
    .modal-shell {
      background: var(--bg-card);
      border: 1px solid var(--border-strong);
      border-radius: 18px;
      width: min(1320px, 100%);
      height: min(88vh, 840px);
      max-height: 88vh;
      overflow: hidden;
      display: grid;
      grid-template-columns: minmax(340px, 1.15fr) minmax(320px, 0.85fr);
      box-shadow: 0 36px 90px rgba(0, 0, 0, 0.7);
    }
    @media (max-width: 960px) {
      .modal-shell { grid-template-columns: 1fr; height: auto; overflow-y: auto; }
    }
    .modal-visual {
      background: #09090c;
      padding: 18px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      min-height: 0;
      overflow-y: auto;
    }
    .modal-visual-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .modal-photos {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
      flex: 1;
      align-items: center;
    }
    .modal-photos.single-view { grid-template-columns: 1fr; }
    .modal-photo-box {
      position: relative;
      border-radius: 10px;
      overflow: hidden;
      background: #111115;
    }
    .modal-photo-box img {
      width: 100%;
      max-height: 70vh;
      object-fit: contain;
      display: block;
      margin: 0 auto;
    }
    .modal-info {
      padding: 22px 26px;
      min-height: 0;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 14px;
      border-left: 1px solid var(--border);
    }
    .modal-top-row {
      display: flex;
      justify-content: space-between;
      align-items: start;
      gap: 12px;
    }
    .modal-close {
      width: 34px; height: 34px;
      border-radius: 50%;
      border: 1px solid var(--border-strong);
      font-size: 18px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .modal-close:hover { background: var(--chip-bg); }
    .modal-title {
      font-family: var(--font-serif);
      font-size: 36px;
      font-weight: 500;
      line-height: 1.05;
    }
    .hex-chips {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 6px;
    }
    .hex-chip {
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
      background: var(--bg-elev);
      cursor: pointer;
      text-align: center;
    }
    .hex-chip-color { height: 28px; width: 100%; }
    .hex-chip-meta {
      padding: 5px 3px;
      font-family: var(--font-mono);
      font-size: 10px;
      line-height: 1.3;
      color: var(--ink-muted);
    }
    .spark-box {
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 10px 14px;
    }
    .spark-head {
      display: flex;
      flex-direction: column;
      gap: 2px;
      font-family: var(--font-mono);
      font-size: 10.5px;
      color: var(--ink-dim);
      margin-bottom: 6px;
    }
    .spark-head strong {
      color: var(--ink-muted);
      font-weight: 500;
    }
    .dossier-block {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .dossier-item {
      padding: 11px 13px;
      border-radius: 10px;
      background: var(--bg-elev);
      border: 1px solid var(--border);
    }
    .dossier-label {
      font-family: var(--font-mono);
      font-size: 10.5px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 4px;
    }
    .dossier-text {
      font-size: 13px;
      color: var(--ink);
      line-height: 1.62;
      word-break: keep-all;
    }
    .modal-nav {
      display: flex;
      justify-content: space-between;
      padding-top: 12px;
      border-top: 1px solid var(--border);
      margin-top: auto;
      gap: 10px;
    }

    /* Toast */
    .toast {
      position: fixed;
      bottom: 24px;
      left: 50%;
      transform: translateX(-50%) translateY(20px);
      background: var(--ink);
      color: var(--bg);
      font-family: var(--font-mono);
      font-size: 12px;
      padding: 9px 18px;
      border-radius: 999px;
      opacity: 0;
      pointer-events: none;
      transition: all 0.22s ease;
      z-index: 200;
    }
    .toast.show { opacity: 1; transform: translateX(-50%) translateY(0); }

    footer {
      max-width: 1480px;
      margin: 0 auto;
      padding: 24px 28px 54px;
      border-top: 1px solid var(--border);
      font-size: 12px;
      color: var(--ink-dim);
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
    }
  </style>
</head>
<body>
  <header class="masthead">
    <div class="masthead-top">
      <div class="kicker">
        <span class="kicker-dot"></span>
        <span data-i18n="kicker">ARCHIVE 01–20 · FASHION CASTING &amp; COLORIMETRY LOOKBOOK</span>
      </div>
      <div class="top-actions">
        <a class="pill-btn" href="https://hobby-programmer-5000.github.io/casting-atelier/" target="_blank" rel="noopener noreferrer" data-i18n="navAtelier" style="border-color:var(--accent);color:var(--accent);">Open Casting Atelier ↗</a>
        <a class="pill-btn" href="#roster" data-i18n="navRoster">20-Model Roster ↓</a>
        <a class="pill-btn" href="#research" data-i18n="navResearch">References &amp; IP ↓</a>
        <button class="pill-btn" id="themeToggle" type="button" data-i18n="themeBtn">◐ Theme (Dark / Paper)</button>
        <div class="lang-switch" role="group" aria-label="Language switch">
          <button class="lang-btn active" data-lang="en" type="button">EN</button>
          <button class="lang-btn" data-lang="ko" type="button">한국어</button>
        </div>
      </div>
    </div>

    <div class="hero-grid">
      <div>
        <h1 class="hero-title">20 Textured Gradients<br /><em>Editorial Casting Archive</em></h1>
        <p class="hero-sub" data-i18n="heroSub"></p>
      </div>
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-val">20 / 40</div>
          <div class="kpi-label" data-i18n="kpi1">Original Models · Portrait + Full Cuts</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-val">MST 1–9</div>
          <div class="kpi-label" data-i18n="kpi2">168–181 cm · 6 Casting Divisions</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-val">15 DOIs</div>
          <div class="kpi-label" data-i18n="kpi3">Crossref Tier-1 Verified Citations</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-val">0 Slop</div>
          <div class="kpi-label" data-i18n="kpi4">EN &amp; KO Audit Pass · Copyright Safe</div>
        </div>
      </div>
    </div>
  </header>

  <div class="toolbar-wrap">
    <div class="toolbar">
      <div class="toolbar-row">
        <div class="seg-group" role="tablist" aria-label="View mode">
          <button class="seg-btn active" data-view="fullbody" type="button" data-i18n="viewFull">Full-Body Lookbook</button>
          <button class="seg-btn" data-view="portrait" type="button" data-i18n="viewPortrait">Portrait Cut</button>
          <button class="seg-btn" data-view="split" type="button" data-i18n="viewSplit">Split Pair</button>
        </div>

        <div class="right-controls">
          <input id="searchInput" class="search-input" type="search" placeholder="Search name, texture, textile, height..." />
          <select id="sortSelect" class="select-input" aria-label="Sort order">
            <option value="id" data-i18n="sortId">Order: 01 → 20</option>
            <option value="dL" data-i18n="sortDL">Contrast (ΔL* ↓)</option>
            <option value="Cmax" data-i18n="sortCmax">Peak Chroma (Cmax ↓)</option>
            <option value="bspan" data-i18n="sortBspan">Thermal Swing (Δb* ↓)</option>
            <option value="height" data-i18n="sortHeight">Height (cm ↓)</option>
          </select>
          <span class="count-badge" id="resultCount">20 / 20</span>
        </div>
      </div>

      <div class="toolbar-row">
        <div class="filter-chips" id="catFilters">
          <button class="chip active" data-cat="all" type="button" data-i18n="catAll">All Divisions</button>
          <button class="chip" data-cat="runway" type="button" data-i18n="catRunway">Runway &amp; Couture (5)</button>
          <button class="chip" data-cat="avant" type="button" data-i18n="catAvant">Avant-Garde &amp; Tech (5)</button>
          <button class="chip" data-cat="beauty" type="button" data-i18n="catBeauty">Beauty &amp; Petite (4)</button>
          <button class="chip" data-cat="resort" type="button" data-i18n="catResort">Resort, Curve &amp; Lookbook (6)</button>
        </div>
        <div class="filter-chips" id="mstFilters">
          <button class="chip active" data-mst="all" type="button" data-i18n="mstAll">All Skin Tones</button>
          <button class="chip" data-mst="light" type="button" data-i18n="mstLight">Light · MST 1–3 (9)</button>
          <button class="chip" data-mst="medium" type="button" data-i18n="mstMedium">Medium · MST 4–6 (9)</button>
          <button class="chip" data-mst="deep" type="button" data-i18n="mstDeep">Deep · MST 7–9 (2)</button>
        </div>
      </div>
    </div>
  </div>

  <main class="main">
    <section class="lookbook-grid" id="lookbookGrid" aria-live="polite"></section>

    <section class="section-block" id="roster">
      <div class="section-head">
        <h2 class="section-title" data-i18n="rosterTitle">20-Model Original Casting Matrix</h2>
        <span class="count-badge" data-i18n="rosterHint">Click any row to open the full casting dossier</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>No</th>
              <th data-i18n="thGrad">Gradient &amp; Stops</th>
              <th data-i18n="thEffect">Texture Effect</th>
              <th data-i18n="thDiv">Casting Division</th>
              <th data-i18n="thHeight">Height</th>
              <th data-i18n="thMst">MST &amp; Undertone</th>
              <th data-i18n="thFinish">Skin Finish</th>
              <th>ΔL* / Cmax / Δb*</th>
              <th data-i18n="thMat">Material &amp; Lighting</th>
            </tr>
          </thead>
          <tbody id="rosterBody"></tbody>
        </table>
      </div>
    </section>

    <section class="section-block" id="research">
      <div class="meta-grid">
        <div class="meta-box" id="ethicsBox"></div>
        <div class="meta-box">
          <h3 data-i18n="refTitle">Verified References (APA 7th · 16 Items)</h3>
          <ul class="ref-list" id="refList"></ul>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <span data-i18n="footLeft">20 Textured Gradients × Editorial Casting Lookbook · Local Self-Contained Archive</span>
    <span data-i18n="footRight">Tip: Flip Portrait/Full-Body on any card · Click color stops to copy HEX · Use ←/→ keys inside modal</span>
  </footer>

  <!-- Detail Casting Sheet Modal -->
  <div class="modal-backdrop" id="detailModal" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
    <div class="modal-shell">
      <div class="modal-visual">
        <div class="modal-visual-bar">
          <div class="seg-group" id="modalViewSeg">
            <button class="seg-btn active" data-mview="both" type="button" data-i18n="mViewBoth">Split Portrait + Full</button>
            <button class="seg-btn" data-mview="fullbody" type="button" data-i18n="mViewFull">Full-Body</button>
            <button class="seg-btn" data-mview="portrait" type="button" data-i18n="mViewPortrait">Portrait</button>
          </div>
          <span class="idx-pill" id="modalIdxPill">01 / 20</span>
        </div>
        <div class="modal-photos" id="modalPhotos"></div>
      </div>

      <div class="modal-info">
        <div class="modal-top-row">
          <div>
            <div class="kicker" id="modalKicker">HIGH-FASHION PRINT EDITORIAL · 177 CM</div>
            <h2 class="modal-title" id="modalTitle">Indigo hour</h2>
          </div>
          <button class="modal-close" id="modalClose" type="button" aria-label="Close">×</button>
        </div>

        <div class="hex-chips" id="modalHexChips"></div>

        <div class="spark-box">
          <div class="spark-head">
            <strong data-i18n="sparkTitle">CIELAB Lightness Curve (L* 0% → 100%)</strong>
            <span id="modalMetricsText">ΔL* 67.6 · Cmax 30.1 · Δb* 54.3</span>
          </div>
          <div id="modalSpark"></div>
        </div>

        <div class="dossier-block" id="modalDossier"></div>

        <div class="modal-nav">
          <button class="pill-btn" id="prevModelBtn" type="button">← Prev</button>
          <button class="pill-btn" id="nextModelBtn" type="button">Next →</button>
        </div>
      </div>
    </div>
  </div>

  <div class="toast" id="toast"></div>

  <script>
    const MODELS = __MODELS_JSON__;
    const REFS = __REFS_JSON__;

    const I18N = {
      en: {
        pageTitle: "20 Textured Gradients × Editorial Casting Lookbook",
        kicker: "ARCHIVE 01–20 · FASHION CASTING & COLORIMETRY LOOKBOOK",
        navAtelier: "Open Casting Atelier ↗",
        navRoster: "20-Model Roster ↓",
        navResearch: "References & IP ↓",
        themeBtn: "◐ Theme (Dark / Paper)",
        heroSub: "Twenty original fictional female editorial models (20 portraits + 20 full-body lookbook cuts) derived from CIELAB colorimetry, Monk Skin Tone (MST 1–9), facial contrast, and visual texture perception analysis of Damir Sokolovsky's (@heydamir) 20 textured gradients.",
        kpi1: "Original Models · Portrait + Full Cuts",
        kpi2: "168–181 cm · 6 Casting Divisions",
        kpi3: "Crossref Tier-1 Verified Citations",
        kpi4: "EN & KO Audit Pass · Copyright Safe",
        viewFull: "Full-Body Lookbook",
        viewPortrait: "Portrait Cut",
        viewSplit: "Split Pair",
        searchPlaceholder: "Search name, texture, textile, height...",
        sortId: "Order: 01 → 20",
        sortDL: "Contrast (ΔL* ↓)",
        sortCmax: "Peak Chroma (Cmax ↓)",
        sortBspan: "Thermal Swing (Δb* ↓)",
        sortHeight: "Height (cm ↓)",
        catAll: "All Divisions",
        catRunway: "Runway & Couture (5)",
        catAvant: "Avant-Garde & Tech (5)",
        catBeauty: "Beauty & Petite (4)",
        catResort: "Resort, Curve & Lookbook (6)",
        mstAll: "All Skin Tones",
        mstLight: "Light · MST 1–3 (9)",
        mstMedium: "Medium · MST 4–6 (9)",
        mstDeep: "Deep · MST 7–9 (2)",
        rosterTitle: "20-Model Original Casting Matrix",
        rosterHint: "Click any row to open the full casting dossier",
        thGrad: "Gradient & Stops",
        thEffect: "Texture Effect",
        thDiv: "Casting Division",
        thHeight: "Height",
        thMst: "MST & Undertone",
        thFinish: "Skin Finish",
        thMat: "Material & Lighting",
        refTitle: "Verified References (APA 7th · 16 Items)",
        footLeft: "Inspired by @heydamir (Damir Sokolovsky) · Co-authored by hobby-programmer-5000 & Gemini 4 Neon (Antigravity)",
        footRight: "Tip: Flip Portrait/Full-Body on any card · Click color stops to copy HEX · Use ←/→ keys inside modal",
        mViewBoth: "Split Portrait + Full",
        mViewFull: "Full-Body",
        mViewPortrait: "Portrait",
        sparkTitle: "CIELAB Lightness Curve (L* 0% → 100%)",
        flipToPortrait: "Portrait ⇄",
        flipToFull: "Full-Body ⇄",
        castingSheet: "Casting Sheet →",
        emptyState: "No models match the active filter or search query.",
        copiedHex: h => `Copied HEX: ${h}`,
        hexTitle: (pct, hex) => `${pct}% ${hex} (click to copy)`,
        dMood: "Visual & Tactile Mood Analysis",
        dHeight: "Height & Casting Division",
        dBody: "Body Silhouette & Textile Translation",
        dSkin: "Skin Tone (MST), Undertone & Finish",
        dFace: "Facial Structure, Hair & Makeup",
        ethicsHtml: `
          <h3>Copyright, Publicity Rights &amp; Audit Protocol</h3>
          <p style="margin-bottom: 10px;">
            Warm thanks to <strong>Damir Sokolovsky</strong> (<a href="https://x.com/heydamir" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;">@heydamir</a>) for his inspiring X post <a href="https://x.com/heydamir/status/2127852614994075657" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;">20 textured gradients for your next project</a> (Sokolovsky, 2026). Under U.S. 37 C.F.R. § 202.1(a) and the idea-expression dichotomy, none of his original card artwork, layouts, or CSS blocks are reproduced here; only factual color-stop metadata (HEX codes and surface effect names) is cited for independent study.
          </p>
          <p style="margin-bottom: 10px;">
            In compliance with U.S. right-of-publicity doctrine and Article 2(1)(ta) of South Korea's Unfair Competition Prevention Act, all 20 models are wholly fictional adult personas wearing unbranded garments with zero celebrity likenesses, logos, or trademarks.
          </p>
          <p>
            Both English (<code>report.en.md</code>) and Korean (<code>report.md</code>) dossiers passed <code>/reference-fact-check</code> Tier 1 (15 Crossref DOIs + 1 primary post + 88 local file links: <code>PASS</code>) and <code>/anti-slop-editor</code> (Slop Score <code>0</code> in both EN and KO).
          </p>
        `
      },
      ko: {
        pageTitle: "20 Textured Gradients × 에디토리얼 캐스팅 룩북",
        kicker: "ARCHIVE 01–20 · 패션 캐스팅 & 색도학 룩북",
        navAtelier: "캐스팅 아틀리에 열기 ↗",
        navRoster: "20인 로스터 매트릭스 ↓",
        navResearch: "참고문헌·저작권 원칙 ↓",
        themeBtn: "◐ 테마 전환 (Dark / Paper)",
        heroSub: "Damir Sokolovsky(@heydamir)의 20개 텍스처 그라데이션 색채·질감 파라미터를 CIELAB 색도학, Monk Skin Tone(MST 1–9), 안면 대비, 시각 텍스처 지각 이론으로 분석해 제작한 오리지널 여성 모델 20인(초상 20컷 + 전신 룩북 20컷) 아카이브.",
        kpi1: "오리지널 모델 · 초상 + 전신 40컷",
        kpi2: "168–181 cm · 6개 캐스팅 분과",
        kpi3: "Crossref Tier-1 검증 학술 DOI",
        kpi4: "영·한 Anti-Slop 통과 · 저작권 안전",
        viewFull: "전신 룩북 (Full-Body)",
        viewPortrait: "초상 컷 (Portrait)",
        viewSplit: "나란히 비교 (Split Pair)",
        searchPlaceholder: "이름, 텍스처, 원단, 신장 검색...",
        sortId: "정렬: 번호순 (01 → 20)",
        sortDL: "명도 대비순 (ΔL* ↓)",
        sortCmax: "최대 채도순 (Cmax ↓)",
        sortBspan: "한난 충돌순 (Δb* ↓)",
        sortHeight: "신장 큰순 (cm ↓)",
        catAll: "전체 분과",
        catRunway: "런웨이·꾸뛰르 (5)",
        catAvant: "아방가르드·테크 (5)",
        catBeauty: "뷰티·쁘띠 (4)",
        catResort: "리조트·커브·룩북 (6)",
        mstAll: "전체 피부톤",
        mstLight: "Light · MST 1–3 (9)",
        mstMedium: "Medium · MST 4–6 (9)",
        mstDeep: "Deep · MST 7–9 (2)",
        rosterTitle: "20인 오리지널 모델 로스터 매트릭스",
        rosterHint: "행을 클릭하면 해당 모델의 상세 캐스팅 시트가 열립니다",
        thGrad: "그라데이션 & 스톱",
        thEffect: "텍스처 효과",
        thDiv: "캐스팅 분과",
        thHeight: "신장",
        thMst: "MST & 언더톤",
        thFinish: "피부 피니시",
        thMat: "물성 & 조명 번역",
        refTitle: "검증된 참고문헌 (APA 7판 · 16건)",
        footLeft: "원작 영감 감사: @heydamir (Damir Sokolovsky) · 공동 제작: hobby-programmer-5000 & Gemini 4 Neon (Antigravity)",
        footRight: "Tip: 카드 상단 버튼으로 초상↔전신 전환 · 팔레트 클릭 시 HEX 복사 · 모달 내 ←/→ 키 탐색",
        mViewBoth: "초상 + 전신 나란히",
        mViewFull: "전신 단독",
        mViewPortrait: "초상 단독",
        sparkTitle: "CIELAB 명도 곡선 (L* 0% → 100%)",
        flipToPortrait: "초상 보기 ⇄",
        flipToFull: "전신 보기 ⇄",
        castingSheet: "캐스팅 시트 →",
        emptyState: "조건에 맞는 모델이 없습니다. 필터나 검색어를 초기화해 보세요.",
        copiedHex: h => `HEX 복사됨: ${h}`,
        hexTitle: (pct, hex) => `${pct}% ${hex} (클릭 복사)`,
        dMood: "시각·촉각 감성 분석",
        dHeight: "키 및 캐스팅 분과",
        dBody: "몸매·실루엣 및 물성 번역",
        dSkin: "피부 톤(MST)·언더톤·표면 피니시",
        dFace: "얼굴 골격·이목구비·헤어·메이크업",
        ethicsHtml: `
          <h3>저작권·퍼블리시티권 및 검증 원칙</h3>
          <p style="margin-bottom: 10px;">
            이 연구의 영감을 준 <a href="https://x.com/heydamir/status/2127852614994075657" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;">20 textured gradients for your next project</a> 게시물과 디자이너 <strong>Damir Sokolovsky</strong>(<a href="https://x.com/heydamir" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;">@heydamir</a>)에게 감사드립니다. 미국 37 C.F.R. § 202.1(a) 및 아이디어-표현 이분법에 따라 원게시물(Sokolovsky, 2026)의 그래픽 카드 이미지·레이아웃·CSS는 복제하지 않고 사실 메타데이터(5단계 HEX 값과 효과명)만 학술·비평 분석에 인용했습니다.
          </p>
          <p style="margin-bottom: 10px;">
            대한민국 「부정경쟁방지 및 영업비밀보호에 관한 법률」 제2조 제1호 타목과 퍼블리시티권 법리를 준수해 20명 모두 실존 모델·연예인의 초상이나 상표·로고가 배제된 100% 가상 성인 여성 오리지널 모델로 제작했습니다.
          </p>
          <p>
            영문(<code>report.en.md</code>) 및 국문(<code>report.md</code>) 분석 텍스트와 학술 인용은 <code>/reference-fact-check</code> Tier 1(Crossref DOI 15편 + 원게시물 1편 + 로컬 경로 88건 <code>PASS</code>)과 <code>/anti-slop-editor</code>(영·한 모두 Slop Score <code>0</code>) 검증을 통과했습니다.
          </p>
        `
      }
    };

    function detectInitialLang() {
      const params = new URLSearchParams(window.location.search);
      const qLang = params.get("lang");
      if (qLang === "ko" || qLang === "en") return qLang;
      try {
        const saved = localStorage.getItem("lookbook_lang");
        if (saved === "ko" || saved === "en") return saved;
      } catch (_) {}
      return "en";
    }

    const state = {
      lang: detectInitialLang(),
      view: "fullbody",
      cat: "all",
      mst: "all",
      sort: "id",
      query: "",
      cardOverrides: {},
      activeModalIndex: null,
      modalView: "both"
    };

    const gridEl = document.getElementById("lookbookGrid");
    const rosterEl = document.getElementById("rosterBody");
    const refListEl = document.getElementById("refList");
    const countEl = document.getElementById("resultCount");
    const toastEl = document.getElementById("toast");

    let toastTimer = null;
    function showToast(msg) {
      toastEl.textContent = msg;
      toastEl.classList.add("show");
      clearTimeout(toastTimer);
      toastTimer = setTimeout(() => toastEl.classList.remove("show"), 1800);
    }

    function copyHex(hex, e) {
      if (e) e.stopPropagation();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(hex).catch(() => {});
      }
      showToast(I18N[state.lang].copiedHex(hex));
    }

    function escapeHtml(s) {
      return String(s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function formatInlineMd(s) {
      let out = escapeHtml(s);
      out = out.replace(/\$([^$]+)\$/g, (_, expr) => {
        return expr
          .replace(/\\Delta\s*L\^\*/g, "ΔL*")
          .replace(/\\Delta\s*b\^\*/g, "Δb*")
          .replace(/L\^\*/g, "L*")
          .replace(/b\^\*/g, "b*")
          .replace(/C\^\*/g, "C*")
          .replace(/([LCb])_\\text\{([^}]+)\}/g, "$1<sub>$2</sub>")
          .replace(/([LCb])_\{\\text\{([^}]+)\}\}/g, "$1<sub>$2</sub>")
          .replace(/([LCb])_\{\\max\}/g, "$1<sub>max</sub>")
          .replace(/([LCb])_\{\\min\}/g, "$1<sub>min</sub>")
          .replace(/([LCb])_\\max/g, "$1<sub>max</sub>")
          .replace(/\\ge/g, "≥")
          .replace(/\\le/g, "≤")
          .replace(/\\times/g, "×");
      });
      return out
        .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
        .replace(/`([^`]+)`/g, "<code>$1</code>");
    }

    function applyStaticI18n() {
      const t = I18N[state.lang];
      document.documentElement.lang = state.lang;
      document.title = t.pageTitle;
      document.querySelectorAll("[data-i18n]").forEach(el => {
        const key = el.dataset.i18n;
        if (t[key] !== undefined) el.textContent = t[key];
      });
      document.getElementById("searchInput").placeholder = t.searchPlaceholder;
      document.getElementById("ethicsBox").innerHTML = t.ethicsHtml;
      document.querySelectorAll(".lang-btn").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.lang === state.lang);
      });
    }

    function getFilteredModels() {
      const q = state.query.trim().toLowerCase();
      let list = MODELS.filter(m => {
        if (state.cat !== "all" && m.cat_group !== state.cat) return false;
        if (state.mst !== "all" && m.mst_band !== state.mst) return false;
        if (q) {
          const hay = [
            m.id, m.title, m.effect, m.casting_category, String(m.height_cm),
            m.matrix_en.mst_short, m.matrix_en.finish_short, m.matrix_en.body_short, m.matrix_en.material_short,
            m.matrix_ko.mst_short, m.matrix_ko.finish_short, m.matrix_ko.body_short, m.matrix_ko.material_short,
            m.en.mood, m.en.body, m.en.skin, m.en.face,
            m.ko.mood, m.ko.body, m.ko.skin, m.ko.face
          ].join(" ").toLowerCase();
          if (!hay.includes(q)) return false;
        }
        return true;
      });

      list = [...list];
      if (state.sort === "dL") list.sort((a, b) => b.cielab.dL - a.cielab.dL);
      else if (state.sort === "Cmax") list.sort((a, b) => b.cielab.C_max - a.cielab.C_max);
      else if (state.sort === "bspan") list.sort((a, b) => b.cielab.b_span - a.cielab.b_span);
      else if (state.sort === "height") list.sort((a, b) => b.height_cm - a.height_cm);
      else list.sort((a, b) => Number(a.id) - Number(b.id));
      return list;
    }

    function renderCards() {
      const t = I18N[state.lang];
      const langKey = state.lang;
      const matKey = langKey === "en" ? "matrix_en" : "matrix_ko";
      const profKey = langKey === "en" ? "profile_en" : "profile_ko";

      const list = getFilteredModels();
      countEl.textContent = `${list.length} / ${MODELS.length}`;
      gridEl.classList.toggle("split-mode", state.view === "split");

      if (!list.length) {
        gridEl.innerHTML = `<div style="grid-column:1/-1;padding:64px 20px;text-align:center;color:var(--ink-muted);">${escapeHtml(t.emptyState)}</div>`;
        return;
      }

      gridEl.innerHTML = list.map(m => {
        const currentSingle = state.cardOverrides[m.id] || (state.view === "portrait" ? "portrait" : "fullbody");
        const isSplit = state.view === "split";
        const mediaHtml = isSplit
          ? `<div class="media-split">
               <div class="pane">
                 <img src="${m.portrait}" alt="${escapeHtml(m.title)} Portrait" loading="lazy" />
                 <span class="pane-tag">Portrait</span>
               </div>
               <div class="pane">
                 <img src="${m.fullbody}" alt="${escapeHtml(m.title)} Full-Body" loading="lazy" />
                 <span class="pane-tag">Full-Body</span>
               </div>
             </div>`
          : `<div class="media-single">
               <img src="${currentSingle === "fullbody" ? m.fullbody : m.portrait}" alt="${escapeHtml(m.title)} (${currentSingle})" loading="lazy" />
             </div>`;

        const flipBtn = isSplit ? "" : `<button class="flip-pill" data-flip="${m.id}" type="button">${currentSingle === "fullbody" ? t.flipToPortrait : t.flipToFull}</button>`;
        const swatches = m.stops.map((hex, idx) =>
          `<div class="swatch-cell" style="background:${hex}" title="${escapeHtml(t.hexTitle(idx * 25, hex))}" data-hex="${hex}"></div>`
        ).join("");
        const mat = m[matKey];

        return `
          <article class="card" data-id="${m.id}">
            <div class="media-stage" data-open="${m.id}">
              <div class="badge-tl">
                <span class="idx-pill">${m.id}/20</span>
                <span class="idx-pill">${m.height_cm} cm</span>
              </div>
              ${flipBtn}
              ${mediaHtml}
            </div>
            <div class="swatch-strip">${swatches}</div>
            <div class="card-body">
              <div class="card-head">
                <h3 class="card-title">${escapeHtml(m.title)}</h3>
                <span class="card-effect">${escapeHtml(m.effect.split("(")[0].trim())}</span>
              </div>
              <div class="card-specs">
                <span class="spec-tag">${escapeHtml(mat.division_short)}</span>
                <span class="spec-tag">${escapeHtml(mat.mst_short)}</span>
                <span class="spec-tag">${escapeHtml(mat.finish_short)}</span>
              </div>
              <div class="card-metrics">
                <span>ΔL* ${m.cielab.dL}</span>
                <span>Cmax ${m.cielab.C_max}</span>
                <span>Δb* ${m.cielab.b_span}</span>
                <span>${escapeHtml(m.cielab[profKey])}</span>
              </div>
              <p class="card-excerpt">${formatInlineMd(m[langKey].mood)}</p>
              <div class="card-foot">
                <span style="color:var(--ink-dim);font-size:11.5px;">${escapeHtml(mat.material_short)}</span>
                <button class="detail-link" data-open="${m.id}" type="button">${escapeHtml(t.castingSheet)}</button>
              </div>
            </div>
          </article>
        `;
      }).join("");
    }

    function renderRoster() {
      const matKey = state.lang === "en" ? "matrix_en" : "matrix_ko";
      rosterEl.innerHTML = MODELS.map(m => {
        const mat = m[matKey];
        const dots = m.stops.map(h => `<span class="mini-dot" style="background:${h}"></span>`).join("");
        return `
          <tr data-open="${m.id}">
            <td style="font-family:var(--font-mono);color:var(--ink-dim);">${m.id}</td>
            <td><span class="mini-dots">${dots}</span><strong>${escapeHtml(m.title)}</strong></td>
            <td style="font-family:var(--font-mono);font-size:11.5px;">${escapeHtml(m.effect)}</td>
            <td>${escapeHtml(mat.division_short)}</td>
            <td style="font-family:var(--font-mono);">${m.height_cm} cm</td>
            <td>${escapeHtml(mat.mst_short)}</td>
            <td>${escapeHtml(mat.finish_short)}</td>
            <td style="font-family:var(--font-mono);font-size:11.5px;">${m.cielab.dL} / ${m.cielab.C_max} / ${m.cielab.b_span}</td>
            <td>${escapeHtml(mat.material_short)}</td>
          </tr>
        `;
      }).join("");
    }

    function renderRefs() {
      refListEl.innerHTML = REFS.map(r => {
        const html = escapeHtml(r)
          .replace(/\*([^*]+)\*/g, "<em>$1</em>")
          .replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="noopener noreferrer" style="color:var(--accent);text-decoration:underline;">$1</a>');
        return `<li>${html}</li>`;
      }).join("");
    }

    function buildSparkline(m) {
      const W = 420, H = 74, padX = 24, padY = 12;
      const pts = m.stop_labs.map((lab, i) => {
        const x = padX + (i / 4) * (W - padX * 2);
        const y = H - padY - (lab.L / 100) * (H - padY * 2);
        return { x, y, L: lab.L, hex: m.stops[i] };
      });
      const poly = pts.map(p => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
      const gradStops = m.stops.map((h, i) => `<stop offset="${i * 25}%" stop-color="${h}" />`).join("");
      const circles = pts.map(p =>
        `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="4.8" fill="${p.hex}" stroke="var(--ink)" stroke-width="1.4" />
         <text x="${p.x.toFixed(1)}" y="${Math.max(10, p.y - 8).toFixed(1)}" text-anchor="middle" fill="var(--ink-muted)" font-size="9.5" font-family="JetBrains Mono, monospace">${p.L}</text>`
      ).join("");
      return `
        <svg viewBox="0 0 ${W} ${H}" width="100%" height="74" role="img" aria-label="CIELAB Lightness Profile">
          <defs>
            <linearGradient id="lg_${m.id}" x1="0%" y1="0%" x2="100%" y2="0%">${gradStops}</linearGradient>
          </defs>
          <line x1="${padX}" y1="${H - padY}" x2="${W - padX}" y2="${H - padY}" stroke="var(--border)" stroke-dasharray="3 3" />
          <line x1="${padX}" y1="${padY}" x2="${W - padX}" y2="${padY}" stroke="var(--border)" stroke-dasharray="3 3" />
          <polyline fill="none" stroke="url(#lg_${m.id})" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${poly}" />
          ${circles}
        </svg>
      `;
    }

    function openModalById(id) {
      const idx = MODELS.findIndex(x => x.id === id);
      if (idx < 0) return;
      state.activeModalIndex = idx;
      renderModal();
      document.getElementById("detailModal").classList.add("open");
      document.body.style.overflow = "hidden";
    }

    function closeModal() {
      document.getElementById("detailModal").classList.remove("open");
      document.body.style.overflow = "";
      state.activeModalIndex = null;
    }

    function renderModal() {
      if (state.activeModalIndex === null) return;
      const t = I18N[state.lang];
      const langKey = state.lang;
      const m = MODELS[state.activeModalIndex];
      const loc = m[langKey];

      document.getElementById("modalIdxPill").textContent = `${m.id} / 20 · ${m.effect}`;
      document.getElementById("modalKicker").textContent = `${m.casting_category.toUpperCase()} · ${m.height_cm} CM`;
      document.getElementById("modalTitle").textContent = m.title;
      document.getElementById("modalMetricsText").textContent =
        `ΔL* ${m.cielab.dL} · L* ${m.cielab.L_min}–${m.cielab.L_max} · Cmax ${m.cielab.C_max} · Δb* ${m.cielab.b_span}`;

      const photosEl = document.getElementById("modalPhotos");
      photosEl.classList.toggle("single-view", state.modalView !== "both");
      if (state.modalView === "both") {
        photosEl.innerHTML = `
          <div class="modal-photo-box">
            <img src="${m.portrait}" alt="${escapeHtml(m.title)} Portrait" />
            <span class="pane-tag">Portrait Cut</span>
          </div>
          <div class="modal-photo-box">
            <img src="${m.fullbody}" alt="${escapeHtml(m.title)} Full-Body" />
            <span class="pane-tag">Full-Body Lookbook</span>
          </div>
        `;
      } else if (state.modalView === "fullbody") {
        photosEl.innerHTML = `
          <div class="modal-photo-box">
            <img src="${m.fullbody}" alt="${escapeHtml(m.title)} Full-Body" />
            <span class="pane-tag">Full-Body Lookbook (${m.height_cm} cm)</span>
          </div>
        `;
      } else {
        photosEl.innerHTML = `
          <div class="modal-photo-box">
            <img src="${m.portrait}" alt="${escapeHtml(m.title)} Portrait" />
            <span class="pane-tag">Editorial Portrait</span>
          </div>
        `;
      }

      document.getElementById("modalHexChips").innerHTML = m.stops.map((h, i) => `
        <div class="hex-chip" data-hex="${h}" title="${escapeHtml(t.hexTitle(i * 25, h))}">
          <div class="hex-chip-color" style="background:${h}"></div>
          <div class="hex-chip-meta">${i * 25}%<br />${h}<br />L* ${m.stop_labs[i].L}</div>
        </div>
      `).join("");

      document.getElementById("modalSpark").innerHTML = buildSparkline(m);

      document.getElementById("modalDossier").innerHTML = `
        <div class="dossier-item">
          <div class="dossier-label">${escapeHtml(t.dMood)}</div>
          <div class="dossier-text">${formatInlineMd(loc.mood)}</div>
        </div>
        <div class="dossier-item">
          <div class="dossier-label">${escapeHtml(t.dHeight)}</div>
          <div class="dossier-text">${formatInlineMd(loc.height)}</div>
        </div>
        <div class="dossier-item">
          <div class="dossier-label">${escapeHtml(t.dBody)}</div>
          <div class="dossier-text">${formatInlineMd(loc.body)}</div>
        </div>
        <div class="dossier-item">
          <div class="dossier-label">${escapeHtml(t.dSkin)}</div>
          <div class="dossier-text">${formatInlineMd(loc.skin)}</div>
        </div>
        <div class="dossier-item">
          <div class="dossier-label">${escapeHtml(t.dFace)}</div>
          <div class="dossier-text">${formatInlineMd(loc.face)}</div>
        </div>
      `;

      const prev = MODELS[(state.activeModalIndex - 1 + MODELS.length) % MODELS.length];
      const next = MODELS[(state.activeModalIndex + 1) % MODELS.length];
      document.getElementById("prevModelBtn").textContent = `← ${prev.id} ${prev.title}`;
      document.getElementById("nextModelBtn").textContent = `${next.id} ${next.title} →`;
    }

    function setLanguage(lang) {
      if (lang !== "en" && lang !== "ko") return;
      state.lang = lang;
      try { localStorage.setItem("lookbook_lang", lang); } catch (_) {}
      applyStaticI18n();
      renderCards();
      renderRoster();
      if (state.activeModalIndex !== null) renderModal();
    }

    document.querySelectorAll(".lang-btn").forEach(btn => {
      btn.addEventListener("click", () => setLanguage(btn.dataset.lang));
    });

    document.querySelectorAll("[data-view]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-view]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        state.view = btn.dataset.view;
        state.cardOverrides = {};
        renderCards();
      });
    });

    document.querySelectorAll("#catFilters .chip").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#catFilters .chip").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        state.cat = btn.dataset.cat;
        renderCards();
      });
    });

    document.querySelectorAll("#mstFilters .chip").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#mstFilters .chip").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        state.mst = btn.dataset.mst;
        renderCards();
      });
    });

    document.getElementById("sortSelect").addEventListener("change", e => {
      state.sort = e.target.value;
      renderCards();
    });

    document.getElementById("searchInput").addEventListener("input", e => {
      state.query = e.target.value;
      renderCards();
    });

    document.getElementById("themeToggle").addEventListener("click", () => {
      const root = document.documentElement;
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    });

    gridEl.addEventListener("click", e => {
      const hexTarget = e.target.closest("[data-hex]");
      if (hexTarget) { copyHex(hexTarget.dataset.hex, e); return; }
      const flipTarget = e.target.closest("[data-flip]");
      if (flipTarget) {
        e.stopPropagation();
        const id = flipTarget.dataset.flip;
        const curr = state.cardOverrides[id] || (state.view === "portrait" ? "portrait" : "fullbody");
        state.cardOverrides[id] = curr === "fullbody" ? "portrait" : "fullbody";
        renderCards();
        return;
      }
      const openTarget = e.target.closest("[data-open]");
      if (openTarget) openModalById(openTarget.dataset.open);
    });

    rosterEl.addEventListener("click", e => {
      const row = e.target.closest("tr[data-open]");
      if (row) openModalById(row.dataset.open);
    });

    document.getElementById("detailModal").addEventListener("click", e => {
      if (e.target.id === "detailModal") closeModal();
      const hexChip = e.target.closest(".hex-chip[data-hex]");
      if (hexChip) copyHex(hexChip.dataset.hex, e);
    });
    document.getElementById("modalClose").addEventListener("click", closeModal);
    document.getElementById("prevModelBtn").addEventListener("click", () => {
      state.activeModalIndex = (state.activeModalIndex - 1 + MODELS.length) % MODELS.length;
      renderModal();
    });
    document.getElementById("nextModelBtn").addEventListener("click", () => {
      state.activeModalIndex = (state.activeModalIndex + 1) % MODELS.length;
      renderModal();
    });
    document.querySelectorAll("#modalViewSeg .seg-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("#modalViewSeg .seg-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        state.modalView = btn.dataset.mview;
        renderModal();
      });
    });

    document.addEventListener("keydown", e => {
      if (state.activeModalIndex === null) return;
      if (e.key === "Escape") closeModal();
      else if (e.key === "ArrowLeft") {
        state.activeModalIndex = (state.activeModalIndex - 1 + MODELS.length) % MODELS.length;
        renderModal();
      } else if (e.key === "ArrowRight") {
        state.activeModalIndex = (state.activeModalIndex + 1) % MODELS.length;
        renderModal();
      }
    });

    applyStaticI18n();
    renderCards();
    renderRoster();
    renderRefs();
  </script>
</body>
</html>
"""

html_out = (
    HTML_TEMPLATE
    .replace("__MODELS_JSON__", json.dumps(models_data, ensure_ascii=False))
    .replace("__REFS_JSON__", json.dumps(refs, ensure_ascii=False))
)
for name in ("lookbook.html", "index.html"):
    out_path = BASE / name
    out_path.write_text(html_out, encoding="utf-8")
print(f"Wrote bilingual lookbook.html & index.html ({len(html_out):,} chars, {len(models_data)} models, {len(refs)} refs)")
