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


def build_score_table_rows(num_turns: int = 18) -> str:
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
                  <div class="score-top"></div>
                  <div class="score-bottom"></div>
                </div>
              </td>
              <td class="col-num">{turn}</td>
              <td class="col-score">
                <div class="score-cell">
                  <div class="score-top"></div>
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

    # Arrange the 11 power tiles in two centered rows: SSSS?? on top and JKQXZ on the bottom.
    power_row_1 = ["S", "S", "S", "S", "?", "?"]
    power_row_2 = ["J", "K", "Q", "X", "Z"]

    # Arrange the 47 consonants in two rows: 15 columns of 1-2 point tiles (L, N, R, T, D, G) on the left and 3-4 point tiles on the right.
    cons_1_2 = [
        ["L", "L", "N", "N", "N", "R", "R", "R", "T", "T", "T", "D", "D", "G", "G"],
        ["L", "L", "N", "N", "N", "R", "R", "R", "T", "T", "T", "D", "D", "G", ""],
    ]
    cons_3 = [
        ["B", "C", "M", "P"],
        ["B", "C", "M", "P"],
    ]
    cons_4 = [
        ["F", "H", "V", "W", "Y"],
        ["F", "H", "V", "W", "Y"],
    ]

    # Verify that the tile grids contain all 100 standard English Scrabble tiles.
    all_grids = [vowels_grid, [power_row_1, power_row_2], cons_1_2, cons_3, cons_4]
    tile_count = sum(1 for g in all_grids for r in g for ch in r if ch)
    assert tile_count == 100, f"Expected 100 tiles, got {tile_count}"

    board_html = build_board_html()
    score_rows_html = build_score_table_rows(18)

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
    flex-direction: column;
  }}

  /* ---------------- FULL-WIDTH HEADER ---------------- */
  .header {{
    display: flex;
    align-items: center;
    gap: 0.16in;
    height: 0.56in;
    margin-bottom: 0.13in;
    flex-shrink: 0;
  }}

  .blank-boxes {{
    display: flex;
    align-items: center;
    gap: 0.09in;
    flex-shrink: 0;
  }}

  .blank-box {{
    width: 0.44in;
    height: 0.44in;
    border: 1.1pt solid #111111;
    background: #ffffff;
    box-shadow: 2.3pt 2.3pt 0 #9a9a9a;
  }}

  .header-fields {{
    flex: 1;
    min-width: 0;
    display: grid;
    grid-template-columns: 1fr 2.10in;
    column-gap: 0.14in;
    row-gap: 0.08in;
    align-items: baseline;
  }}

  .header-cell {{
    display: flex;
    align-items: baseline;
    gap: 0.12in;
    min-width: 0;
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
  .f-no       {{ flex: 0 0 0.52in; }}
  .f-rating   {{ flex: 1; }}

  .f-event    {{ flex: 2.05; }}
  .f-lexicon  {{ flex: 1.30; }}
  .f-round    {{ flex: 0.95; }}
  .f-date     {{ flex: 1; }}

  .order-choice {{
    display: flex;
    align-items: baseline;
    gap: 0.14in;
    font-size: 12.5pt;
    padding-left: 0.06in;
    flex-shrink: 0;
  }}

  .order-choice sup {{
    font-size: 8pt;
  }}

  /* ---------------- MAIN TWO-COLUMN BODY ---------------- */
  .main-body {{
    flex: 1;
    min-height: 0;
    display: flex;
    gap: 0.15in;
  }}

  /* ---------------- LEFT COLUMN (BOARD + NOTES) ---------------- */
  .left-col {{
    width: 2.91in;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
  }}

  .board-table {{
    border-collapse: collapse;
    table-layout: fixed;
    width: 2.91in;
    border: 1pt solid #222222;
  }}

  .board-table td.sq {{
    width: 0.194in;
    height: 0.194in;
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

  /* ---------------- RIGHT COLUMN (TILE TRACKER + SCORE TABLE) ---------------- */
  .right-col {{
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}

  /* ---------------- TILE TRACKING (2x2 ALIGNED GRID) ---------------- */
  .tile-tracker {{
    border: 1pt solid #222222;
    display: grid;
    grid-template-columns: 15fr 9fr;
    background: #ffffff;
    font-family: Courier, "Courier New", monospace;
    flex-shrink: 0;
  }}

  .tile-section-vowels {{
    padding: 0.04in 0.045in;
    border-bottom: 0.85pt solid #666666;
    display: flex;
    align-items: center;
  }}

  .tile-section-power {{
    border-left: 0.85pt solid #666666;
    border-bottom: 0.85pt solid #666666;
    background: #f8f8f8;
    padding: 0.03in 0.045in;
    display: flex;
    flex-direction: column;
    justify-content: space-evenly;
    align-items: center;
  }}

  .power-row {{
    display: flex;
    justify-content: center;
    align-items: center;
    width: 100%;
    font-size: 17.5pt;
    font-weight: 400;
    line-height: 1.06;
  }}

  .power-row .tile {{
    width: 0.255in;
  }}

  .tile-cons-left {{
    padding: 0.045in 0.045in;
    display: flex;
    align-items: stretch;
  }}

  .tile-cons-right {{
    border-left: 0.5pt dashed #bbbbbb;
    padding: 0.045in 0.045in;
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
    font-size: 12.5pt;
    line-height: 1.24;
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
    padding-left: 0.025in;
    margin-left: 0.025in;
  }}

  .cons-grid {{
    display: grid;
    grid-template-rows: repeat(2, 1fr);
    align-items: center;
    justify-items: center;
    font-size: 12.5pt;
    line-height: 1.26;
    flex: 1;
  }}

  .cg-15 {{ flex: 15; }}
  .cg-15 .cons-grid {{ grid-template-columns: repeat(15, 1fr); }}

  .cg-5  {{ flex: 5; }}
  .cg-5  .cons-grid {{ grid-template-columns: repeat(5, 1fr); }}

  .cg-4  {{ flex: 4; }}
  .cg-4  .cons-grid {{ grid-template-columns: repeat(4, 1fr); }}

  .tile {{
    display: block;
    text-align: center;
    user-select: none;
  }}

  /* ---------------- SCORE TABLE ---------------- */
  .score-table-wrap {{
    height: 6.71in;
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

  .col-rack  {{ width: 22%; }}
  .col-play  {{ width: 23%; }}
  .col-score {{ width: 10.5%; }}
  .col-num   {{ width: 11%; }}

  .turn-row td {{
    height: 0.31in;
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
    border-bottom: 0.5pt solid #888888;
    margin: 0 3pt;
  }}

  .score-bottom {{
    flex: 1;
  }}

  .summary-row td {{
    height: 0.295in;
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

  <!-- FULL-WIDTH HEADER -->
  <div class="header">
    <div class="header-fields">
      <div class="header-cell">
        <div class="field f-opponent">
          <span class="field-label">Opponent:</span>
          <span class="field-line"></span>
        </div>
        <div class="field f-no">
          <span class="field-label">#</span>
          <span class="field-line"></span>
        </div>
      </div>
      <div class="header-cell">
        <div class="field f-rating">
          <span class="field-label">Rating:</span>
          <span class="field-line"></span>
        </div>
        <div class="order-choice">
          <span>1<sup>st</sup></span>
          <span>2<sup>nd</sup></span>
        </div>
      </div>
      <div class="header-cell">
        <div class="field f-event">
          <span class="field-label">Event:</span>
          <span class="field-line"></span>
        </div>
        <div class="field f-lexicon">
          <span class="field-label">Lexicon:</span>
          <span class="field-line"></span>
        </div>
        <div class="field f-round">
          <span class="field-label">Round:</span>
          <span class="field-line"></span>
        </div>
      </div>
      <div class="header-cell">
        <div class="field f-date">
          <span class="field-label">Date:</span>
          <span class="field-line"></span>
        </div>
      </div>
    </div>
    <div class="blank-boxes">
      <div class="blank-box"></div>
      <div class="blank-box"></div>
    </div>
  </div>

  <!-- MAIN BODY: BOARD (TOP ALIGNED WITH TILE TRACKER) + RIGHT COLUMN -->
  <div class="main-body">
    <div class="left-col">
      <table class="board-table">
        {board_html}
      </table>
      <div class="notes-area"></div>
    </div>

    <div class="right-col">
      <!-- TILE TRACKING (2x2 ALIGNED GRID) -->
      <div class="tile-tracker">
        <div class="tile-section-vowels">
          <div class="tile-grid vowels-grid">
            {build_tile_rows(vowels_grid)}
          </div>
        </div>
        <div class="tile-section-power">
          <div class="power-row">
            {build_tile_rows([power_row_1])}
          </div>
          <div class="power-row">
            {build_tile_rows([power_row_2])}
          </div>
        </div>

        <div class="tile-cons-left">
          <div class="consonant-groups">
            <div class="cons-group cg-15">
              <div class="cons-grid">{build_tile_rows(cons_1_2)}</div>
            </div>
          </div>
        </div>
        <div class="tile-cons-right">
          <div class="consonant-groups">
            <div class="cons-group cg-4">
              <div class="cons-grid">{build_tile_rows(cons_3)}</div>
            </div>
            <div class="cons-group cg-5">
              <div class="cons-grid">{build_tile_rows(cons_4)}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- SCORE TABLE (18 PLAYS) -->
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
