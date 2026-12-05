#!/usr/bin/env python3
"""Generate the tournament Scrabble scoresheet HTML and render it to a print-ready US Letter PDF."""

from pathlib import Path
import subprocess
import sys

# Define the standard 15x15 Scrabble board premium square coordinates (1-indexed row, col).
TRIPLE_WORD = {
    (1, 1), (1, 8), (1, 15),
    (8, 1), (8, 15),
    (15, 1), (15, 8), (15, 15),
}

DOUBLE_WORD = {
    (2, 2), (3, 3), (4, 4), (5, 5),
    (8, 8),
    (11, 11), (12, 12), (13, 13), (14, 14),
    (2, 14), (3, 13), (4, 12), (5, 11),
    (11, 5), (12, 4), (13, 3), (14, 2),
}

TRIPLE_LETTER = {
    (2, 6), (2, 10),
    (6, 2), (6, 6), (6, 10), (6, 14),
    (10, 2), (10, 6), (10, 10), (10, 14),
    (14, 6), (14, 10),
}

DOUBLE_LETTER = {
    (1, 4), (1, 12),
    (3, 7), (3, 9),
    (4, 1), (4, 8), (4, 15),
    (7, 3), (7, 7), (7, 9), (7, 13),
    (8, 4), (8, 12),
    (9, 3), (9, 7), (9, 9), (9, 13),
    (12, 1), (12, 8), (12, 15),
    (13, 7), (13, 9),
    (15, 4), (15, 12),
}


def build_board_html() -> str:
    """Build the 15x15 Scrabble board table without edge coordinates or center star."""
    rows_html = []
    for r in range(1, 16):
        cells = []
        for c in range(1, 16):
            pos = (r, c)
            cls = "sq"
            if pos in TRIPLE_WORD:
                cls += " tw"
            elif pos in DOUBLE_WORD:
                cls += " dw"
            elif pos in TRIPLE_LETTER:
                cls += " tl"
            elif pos in DOUBLE_LETTER:
                cls += " dl"
            cells.append(f'<td class="{cls}"></td>')
        rows_html.append("<tr>" + "".join(cells) + "</tr>")
    return "\n".join(rows_html)


def build_tile_rows(grid: list[list[str]]) -> str:
    """Render a 2D list of tile letters into HTML grid cells."""
    cells = []
    for row in grid:
        for ch in row:
            cells.append(f'<span class="tile">{ch}</span>')
    return "".join(cells)


def build_score_table_rows(num_turns: int = 20) -> str:
    """Build the turn rows and bottom summary rows for the right-side score table."""
    rows = []
    for turn in range(1, num_turns + 1):
        rows.append(
            f"""
            <tr class="turn-row">
              <td class="col-rack"></td>
              <td class="col-play"></td>
              <td class="col-score">
                <div class="score-cell">
                  <div class="score-top"><span class="plus5">+5</span></div>
                  <div class="score-bottom"></div>
                </div>
              </td>
              <td class="col-num">{turn}</td>
              <td class="col-score">
                <div class="score-cell">
                  <div class="score-top"><span class="plus5">+5</span></div>
                  <div class="score-bottom"></div>
                </div>
              </td>
              <td class="col-play"></td>
            </tr>
            """
        )

    for label, extra_cls in [
        ("Overtime", "summary-row"),
        ("Unplayed", "summary-row"),
        ("Total Score", "summary-row total-row"),
    ]:
        rows.append(
            f"""
            <tr class="{extra_cls}">
              <td colspan="2" class="summary-label">{label}</td>
              <td class="col-score"></td>
              <td class="col-num"></td>
              <td class="col-score"></td>
              <td class="col-play"></td>
            </tr>
            """
        )
    return "\n".join(rows)


def generate_html() -> str:
    """Assemble the complete standalone HTML document for the US Letter scoresheet."""
    # Arrange the 42 vowels (A=9, E=12, I=9, O=8, U=4) across three rows.
    vowels_grid = [
        ["A", "A", "A", "E", "E", "E", "E", "I", "I", "I", "O", "O", "", "", ""],
        ["A", "A", "A", "E", "E", "E", "E", "I", "I", "I", "O", "O", "O", "U", "U"],
        ["A", "A", "A", "E", "E", "E", "E", "I", "I", "I", "O", "O", "O", "U", "U"],
    ]

    # Arrange the 11 power tiles with blanks on the left, S and JQXZ in the middle, and K on the right.
    power_blanks = [
        ["?"],
        ["?"],
    ]
    power_letters = [
        ["S", "S", "S", "S"],
        ["J", "Q", "X", "Z"],
    ]
    power_k = [
        ["K"],
    ]

    # Arrange the 47 consonants in two rows, grouped by tile value (1 to 4 points).
    cons_4 = [
        ["F", "H", "V", "W", "Y"],
        ["F", "H", "V", "W", "Y"],
    ]
    cons_3 = [
        ["B", "C", "M", "P"],
        ["B", "C", "M", "P"],
    ]
    cons_2 = [
        ["D", "D", "G", "G"],
        ["D", "D", "G", ""],
    ]
    cons_1 = [
        ["L", "L", "N", "N", "N", "R", "R", "R", "T", "T", "T"],
        ["L", "L", "N", "N", "N", "R", "R", "R", "T", "T", "T"],
    ]

    # Verify that the tile grids contain all 100 standard English Scrabble tiles.
    all_grids = [vowels_grid, power_blanks, power_letters, power_k, cons_4, cons_3, cons_2, cons_1]
    tile_count = sum(1 for g in all_grids for r in g for ch in r if ch)
    assert tile_count == 100, f"Expected 100 tiles, got {tile_count}"

    board_html = build_board_html()
    score_rows_html = build_score_table_rows(20)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Tournament Scrabble Scoresheet</title>
<style>
  @page {{
    size: 8.5in 11in;
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}

  html, body {{
    width: 8.5in;
    height: 11in;
    font-family: Georgia, "Times New Roman", serif;
    color: #111111;
    background: #ffffff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  .page {{
    width: 8.5in;
    height: 11in;
    padding: 0.34in 0.36in 0.34in 0.36in;
    display: flex;
    gap: 0.15in;
  }}

  /* ---------------- LEFT COLUMN (BOARD + NOTES) ---------------- */
  .left-col {{
    width: 3.15in;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
  }}

  .board-table {{
    border-collapse: collapse;
    table-layout: fixed;
    width: 3.15in;
    border: 1pt solid #222222;
  }}

  .board-table td.sq {{
    width: 0.21in;
    height: 0.21in;
    border: 0.6pt solid #333333;
  }}

  .board-table td.tw {{ background-color: #f26c6c; }}
  .board-table td.dw {{ background-color: #f6ba86; }}
  .board-table td.tl {{ background-color: #7cbaf5; }}
  .board-table td.dl {{ background-color: #c8eff4; }}

  .notes-area {{
    flex: 1;
    margin-top: 0.16in;
  }}

  /* ---------------- RIGHT COLUMN (TOP BLOCK + SCORE TABLE) ---------------- */
  .right-col {{
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
  }}

  /* Top block matches the 3.15in height of the board on the left so the score table aligns with its bottom edge. */
  .right-top {{
    height: 3.15in;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
  }}

  /* ---------------- HEADER ---------------- */
  .header {{
    display: flex;
    flex-direction: column;
    gap: 0.08in;
    margin-bottom: 0.12in;
  }}

  .field-row {{
    display: flex;
    align-items: baseline;
    gap: 0.12in;
    width: 100%;
  }}

  .field {{
    display: flex;
    align-items: baseline;
    gap: 0.04in;
    min-width: 0;
  }}

  .field-label {{
    font-weight: 700;
    font-size: 10pt;
    white-space: nowrap;
  }}

  .field-line {{
    border-bottom: 0.9pt solid #222222;
    height: 0.15in;
    flex: 1;
    min-width: 0.25in;
  }}

  .f-opponent {{ flex: 1; }}
  .f-event    {{ flex: 1.85; }}
  .f-round    {{ flex: 0.85; }}
  .f-date     {{ flex: 1.25; }}

  .order-choice {{
    display: flex;
    align-items: baseline;
    gap: 0.12in;
    font-size: 10.5pt;
    padding-left: 0.04in;
    flex-shrink: 0;
  }}

  .order-choice sup {{
    font-size: 6.8pt;
  }}

  /* ---------------- TILE TRACKING (2-TIER) ---------------- */
  .tile-tracker {{
    border: 1pt solid #222222;
    display: flex;
    flex-direction: column;
    background: #ffffff;
  }}

  .tile-tier-top {{
    display: flex;
    align-items: stretch;
    border-bottom: 0.85pt solid #666666;
  }}

  .tile-section-vowels {{
    flex: 14.2;
    padding: 0.04in 0.05in;
    display: flex;
    align-items: center;
  }}

  .tile-section-power {{
    flex: 9.0;
    border-left: 0.85pt solid #666666;
    background: #f8f8f8;
    padding: 0.03in 0.06in;
    display: flex;
    flex-direction: row;
    align-items: stretch;
    gap: 0.05in;
  }}

  .tile-tier-bottom {{
    padding: 0.045in 0.05in;
    display: flex;
    align-items: stretch;
  }}

  .tile-grid {{
    display: grid;
    grid-template-rows: repeat(3, 1fr);
    align-items: center;
    justify-items: center;
    width: 100%;
  }}

  .vowels-grid {{
    grid-template-columns: repeat(15, 1fr);
    font-size: 9.8pt;
    line-height: 1.28;
  }}

  .power-blanks-grid {{
    display: grid;
    grid-template-columns: 1fr;
    grid-template-rows: repeat(2, 1fr);
    align-items: center;
    justify-items: center;
    font-size: 15pt;
    font-weight: 400;
    line-height: 1.06;
    flex: 1;
  }}

  .power-letters-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    grid-template-rows: repeat(2, 1fr);
    align-items: center;
    justify-items: center;
    font-size: 15pt;
    font-weight: 400;
    line-height: 1.06;
    flex: 4.3;
  }}

  .power-k-grid {{
    display: grid;
    grid-template-columns: 1fr;
    grid-template-rows: 1fr;
    align-items: center;
    justify-items: center;
    font-size: 15pt;
    font-weight: 400;
    line-height: 1.06;
    flex: 1.1;
  }}

  .consonant-groups {{
    display: flex;
    align-items: stretch;
    width: 100%;
  }}

  .cons-group {{
    display: flex;
    flex-direction: column;
  }}

  .cons-group + .cons-group {{
    border-left: 0.5pt dashed #bbbbbb;
    padding-left: 0.035in;
    margin-left: 0.035in;
  }}

  .cons-grid {{
    display: grid;
    grid-template-rows: repeat(2, 1fr);
    align-items: center;
    justify-items: center;
    font-size: 9.6pt;
    line-height: 1.32;
    flex: 1;
  }}

  .cg-5  {{ flex: 5; }}
  .cg-5  .cons-grid {{ grid-template-columns: repeat(5, 1fr); }}

  .cg-4  {{ flex: 4; }}
  .cg-4  .cons-grid {{ grid-template-columns: repeat(4, 1fr); }}

  .cg-11 {{ flex: 11; }}
  .cg-11 .cons-grid {{ grid-template-columns: repeat(11, 1fr); }}

  .tile {{
    display: block;
    text-align: center;
    user-select: none;
  }}

  /* ---------------- BLANKS BAND ---------------- */
  .blanks-band {{
    flex: 1;
    display: flex;
    align-items: flex-start;
    padding-top: 0.12in;
    padding-left: 0.02in;
  }}

  .blank-boxes {{
    display: flex;
    align-items: center;
    gap: 0.10in;
  }}

  .blank-box {{
    width: 0.46in;
    height: 0.46in;
    border: 1.1pt solid #111111;
    background: #ffffff;
    box-shadow: 2.4pt 2.4pt 0 #9a9a9a;
  }}

  /* ---------------- SCORE TABLE ---------------- */
  .score-table-wrap {{
    flex: 1;
    min-height: 0;
    display: flex;
  }}

  .score-table {{
    width: 100%;
    height: 100%;
    border-collapse: collapse;
    table-layout: fixed;
    border: 1pt solid #222222;
  }}

  .score-table th {{
    height: 0.24in;
    border: 0.7pt solid #333333;
    border-bottom: 1pt solid #222222;
    font-size: 9.5pt;
    font-style: italic;
    font-weight: 700;
    text-align: center;
    vertical-align: middle;
    background: #fafafa;
  }}

  .score-table th.bag-start {{
    font-style: normal;
    font-weight: 700;
    font-size: 10pt;
  }}

  .score-table td {{
    border: 0.65pt solid #333333;
    vertical-align: middle;
    padding: 0;
  }}

  .col-rack  {{ width: 16%; }}
  .col-play  {{ width: 22%; }}
  .col-score {{ width: 13%; }}
  .col-num   {{ width: 14%; }}

  .turn-row td {{
    height: 0.303in;
  }}

  .turn-row td.col-num {{
    text-align: center;
    font-weight: 700;
    font-size: 8.5pt;
    color: #333333;
  }}

  .score-cell {{
    display: flex;
    flex-direction: column;
    height: 100%;
    width: 100%;
  }}

  .score-top {{
    flex: 1;
    position: relative;
    border-bottom: 0.5pt solid #888888;
    margin: 0 3pt;
  }}

  .score-bottom {{
    flex: 1;
  }}

  .plus5 {{
    position: absolute;
    top: 1pt;
    right: -0.5pt;
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
    font-size: 5pt;
    font-weight: 500;
    color: #bcbcbc;
    line-height: 1;
    letter-spacing: -0.02em;
  }}

  .summary-row td {{
    height: 0.29in;
  }}

  .summary-label {{
    text-align: center;
    font-size: 9.8pt;
    color: #111111;
  }}

  .total-row td {{
    border-top: 1.1pt solid #222222;
  }}

  .total-row .summary-label {{
    font-weight: 700;
  }}
</style>
</head>
<body>
<div class="page">

  <!-- LEFT COLUMN: BOARD AT TOP + OPEN SPACE BELOW -->
  <div class="left-col">
    <table class="board-table">
      {board_html}
    </table>
    <div class="notes-area"></div>
  </div>

  <!-- RIGHT COLUMN: HEADER + TILE TRACKER + BLANKS BAND + SCORE TABLE -->
  <div class="right-col">

    <div class="right-top">
      <!-- HEADER -->
      <div class="header">
        <div class="field-row">
          <div class="field f-opponent">
            <span class="field-label">Opponent:</span>
            <span class="field-line"></span>
          </div>
          <div class="order-choice">
            <span>1<sup>st</sup></span>
            <span>2<sup>nd</sup></span>
          </div>
        </div>
        <div class="field-row">
          <div class="field f-event">
            <span class="field-label">Event:</span>
            <span class="field-line"></span>
          </div>
          <div class="field f-round">
            <span class="field-label">Round:</span>
            <span class="field-line"></span>
          </div>
          <div class="field f-date">
            <span class="field-label">Date:</span>
            <span class="field-line"></span>
          </div>
        </div>
      </div>

      <!-- TILE TRACKING (2-TIER) -->
      <div class="tile-tracker">
        <div class="tile-tier-top">
          <div class="tile-section-vowels">
            <div class="tile-grid vowels-grid">
              {build_tile_rows(vowels_grid)}
            </div>
          </div>
          <div class="tile-section-power">
            <div class="power-blanks-grid">
              {build_tile_rows(power_blanks)}
            </div>
            <div class="power-letters-grid">
              {build_tile_rows(power_letters)}
            </div>
            <div class="power-k-grid">
              {build_tile_rows(power_k)}
            </div>
          </div>
        </div>

        <div class="tile-tier-bottom">
          <div class="consonant-groups">
            <div class="cons-group cg-11">
              <div class="cons-grid">{build_tile_rows(cons_1)}</div>
            </div>
            <div class="cons-group cg-4">
              <div class="cons-grid">{build_tile_rows(cons_2)}</div>
            </div>
            <div class="cons-group cg-4">
              <div class="cons-grid">{build_tile_rows(cons_3)}</div>
            </div>
            <div class="cons-group cg-5">
              <div class="cons-grid">{build_tile_rows(cons_4)}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- OPEN SPACE BELOW TILE TRACKER -->
      <div class="blanks-band"></div>
    </div>

    <!-- SCORE TABLE (20 PLAYS, TOP ALIGNED WITH BOTTOM OF BOARD) -->
    <div class="score-table-wrap">
      <table class="score-table">
        <thead>
          <tr>
            <th class="col-rack">Rack</th>
            <th class="col-play">Play</th>
            <th class="col-score">Score</th>
            <th class="col-num bag-start">86</th>
            <th class="col-score">Score</th>
            <th class="col-play">Play</th>
          </tr>
        </thead>
        <tbody>
          {score_rows_html}
        </tbody>
      </table>
    </div>

  </div>

</div>
</body>
</html>
"""


def main() -> None:
    """Write the HTML file and render it to a US Letter PDF using headless Chrome."""
    out_dir = Path(__file__).resolve().parent
    html_path = out_dir / "scoresheet.html"
    pdf_path = out_dir / "scrabble-scoresheet.pdf"

    html_path.write_text(generate_html(), encoding="utf-8")

    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome-pdf-profile",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        sys.exit(result.returncode)
    print(f"Generated {pdf_path}")


if __name__ == "__main__":
    main()
