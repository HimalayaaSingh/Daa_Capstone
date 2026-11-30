"""
Generate a concise 5-6 page college project report with screenshot placeholders.

Usage:  python generate_report.py
Output: output/Mini_Courier_Planner_Report.docx
"""

import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

BLUE = RGBColor(0x1A, 0x56, 0xDB)
DARK = RGBColor(0x0F, 0x17, 0x2A)
GRAY = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY = RGBColor(0x94, 0xA3, 0xB8)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "Mini_Courier_Planner_Report_v2.docx")


def shade(cell, color_hex):
    tc = cell._element.get_or_add_tcPr()
    tc.append(tc.makeelement(qn("w:shd"), {
        qn("w:val"): "clear", qn("w:color"): "auto", qn("w:fill"): color_hex}))


def styled_table(doc, headers, rows):
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        shade(c, "1A56DB")
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(9)
        r.font.color.rgb = WHITE
        r.font.name = "Calibri"
    for ri, row in enumerate(rows):
        bg = "F8FAFC" if ri % 2 else "FFFFFF"
        for ci, val in enumerate(row):
            c = t.rows[ri + 1].cells[ci]
            shade(c, bg)
            c.text = ""
            r = c.paragraphs[0].add_run(str(val))
            r.font.size = Pt(9)
            r.font.color.rgb = DARK
            r.font.name = "Calibri"
    return t


def screenshot_placeholder(doc, caption):
    """Insert a bordered box where the user can paste a screenshot."""
    doc.add_paragraph("")
    # Border box
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = t.rows[0].cells[0]
    shade(cell, "F1F5F9")
    cell.height = Cm(7)
    cell.width = Cm(14)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.space_before = Pt(60)
    r = p.add_run(f"[ Insert Screenshot: {caption} ]")
    r.font.size = Pt(11)
    r.font.color.rgb = LIGHT_GRAY
    r.font.name = "Calibri"
    r.italic = True
    # Caption below
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.space_after = Pt(4)
    r = cap.add_run(f"Figure: {caption}")
    r.font.size = Pt(9)
    r.font.color.rgb = GRAY
    r.italic = True


def build_report():
    doc = Document()

    # Page setup
    s = doc.sections[0]
    s.top_margin = Cm(2)
    s.bottom_margin = Cm(2)
    s.left_margin = Cm(2.5)
    s.right_margin = Cm(2.5)

    # Default font
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)
    style.font.color.rgb = DARK
    style.paragraph_format.space_after = Pt(6)

    for lv, (sz, clr) in {1: (20, BLUE), 2: (14, BLUE), 3: (12, DARK)}.items():
        h = doc.styles[f"Heading {lv}"]
        h.font.name = "Calibri"
        h.font.size = Pt(sz)
        h.font.color.rgb = clr
        h.font.bold = True

    # ═══════════════════════════════════════════════════════ TITLE PAGE
    for _ in range(5):
        doc.add_paragraph("")

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Mini-Courier Planner")
    r.font.size = Pt(32)
    r.font.color.rgb = BLUE
    r.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Capstone Project — Design & Analysis of Algorithms (ETCCDA302)")
    r.font.size = Pt(13)
    r.font.color.rgb = GRAY

    for _ in range(2):
        doc.add_paragraph("")

    for line in ["Prepared by: Himalaya", "Programme: B.Tech Computer Science", "Academic Year: 2024–25"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(line)
        r.font.size = Pt(12)
        r.font.color.rgb = GRAY

    doc.add_page_break()

    # ═══════════════════════════════════════════════════════ 1. INTRODUCTION
    doc.add_heading("1. Introduction", level=1)
    doc.add_paragraph(
        "The Mini-Courier Planner optimizes parcel delivery for a single van trip. Given parcels with "
        "varying weights, priorities, and deadlines, along with a road network of real Gurgaon-area "
        "locations, it produces an optimal packing plan and efficient delivery route."
    )
    doc.add_paragraph(
        "The project integrates five algorithmic stages into a pipeline: merge sort for prioritization, "
        "0/1 knapsack DP for packing, Dijkstra's algorithm for shortest paths, nearest-neighbour TSP "
        "heuristic for route planning, and binary search for parcel lookup."
    )

    # ═══════════════════════════════════════════════════════ 2. ALGORITHM TABLE
    doc.add_heading("2. Algorithms Used", level=1)

    algo_data = [
        ["1. Sort", "Merge Sort (stable)", "O(n log n)", "O(n)", "core/sorting.py"],
        ["2. Pack", "0/1 Knapsack DP", "O(n·W)", "O(n·W)", "core/knapsack.py"],
        ["3. Paths", "Dijkstra (min-heap)", "O((V+E) log V)", "O(V)", "core/graph.py"],
        ["4. Route", "Nearest-Neighbour TSP", "O(S²)", "O(S)", "core/tsp.py"],
        ["5. Search", "Binary Search", "O(log n)", "O(n)", "core/search.py"],
    ]
    styled_table(doc, ["Stage", "Algorithm", "Time", "Space", "Module"], algo_data)

    doc.add_paragraph("")
    doc.add_paragraph(
        "Merge sort was chosen over bubble/insertion sort (O(n²)) for guaranteed O(n log n) performance "
        "and stability. DP knapsack guarantees optimal packing unlike greedy approaches. Dijkstra handles "
        "weighted edges where BFS cannot. The NN heuristic gives polynomial-time TSP solutions where "
        "brute force (O(S!)) is infeasible beyond 9 stops."
    )

    # ═══════════════════════════════════════════════════════ 3. PIPELINE
    doc.add_heading("3. System Pipeline", level=1)

    pipeline = (
        "Parcels + Road Graph\n"
        "       |\n"
        "  [1] Merge Sort (deadline asc, priority desc)\n"
        "       |\n"
        "  [2] 0/1 Knapsack DP (select parcels within capacity)\n"
        "       |\n"
        "  [3] Build Graph + Dijkstra (shortest paths)\n"
        "       |\n"
        "  [4] Nearest-Neighbour TSP (delivery tour)\n"
        "       |\n"
        "  Output: Packing Plan + Delivery Route"
    )
    p = doc.add_paragraph()
    r = p.add_run(pipeline)
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    r.font.color.rgb = GRAY

    doc.add_paragraph(
        "The pipeline is orchestrated by plan_trip() in core/planner.py, which calls each algorithm "
        "in sequence and returns a PlanResult dataclass containing all outputs."
    )

    # ═══════════════════════════════════════════════════════ 4. SCREENSHOTS
    doc.add_heading("4. Application Screenshots", level=1)

    screenshot_placeholder(doc, "Parcels Screen — All parcels with stat cards")
    screenshot_placeholder(doc, "Prioritization Screen — Before/after merge sort")
    screenshot_placeholder(doc, "Packing Plan Screen — Knapsack results with capacity bar")
    screenshot_placeholder(doc, "Shortest Paths Screen — Dijkstra distances and map")
    screenshot_placeholder(doc, "Route Screen — NN tour with leg distances and map")
    screenshot_placeholder(doc, "Performance Screen — Benchmark charts (sort + search)")
    screenshot_placeholder(doc, "Lookup Screen — Linear vs binary search comparison")

    # ═══════════════════════════════════════════════════════ 5. TESTING
    doc.add_heading("5. Testing & Results", level=1)

    doc.add_paragraph(
        "41 automated tests across 6 modules verify all algorithms. Run with: pytest tests/ -v"
    )

    test_data = [
        ["test_sorting.py", "8", "Correctness, stability, edge cases"],
        ["test_knapsack.py", "7", "DP vs brute-force, random fuzz, edge cases"],
        ["test_graph.py", "6", "Dijkstra correctness, backtrack paths, haversine"],
        ["test_tsp.py", "7", "Tour validity, NN ≥ optimal distance"],
        ["test_search.py", "10", "Found/not-found, operation counts, traces"],
        ["test_planner.py", "3", "End-to-end pipeline, boundary capacities"],
    ]
    styled_table(doc, ["Module", "Tests", "Coverage"], test_data)

    doc.add_paragraph("")

    screenshot_placeholder(doc, "Terminal — pytest output showing all 41 tests passing")

    # ═══════════════════════════════════════════════════════ 6. CONCLUSION
    doc.add_heading("6. Conclusion", level=1)
    doc.add_paragraph(
        "The Mini-Courier Planner demonstrates how fundamental algorithms — sorting, dynamic programming, "
        "graph search, and heuristic optimization — combine to solve a real logistics problem. "
        "Benchmarks confirm theoretical complexity predictions: merge sort scales to thousands of parcels "
        "while O(n²) alternatives fail beyond a few hundred, and binary search stays under 15 comparisons "
        "even for n=800."
    )
    doc.add_paragraph(
        "Future improvements include real road distances (via OSRM), 2-opt tour improvement, "
        "time-window constraints, and multi-vehicle support."
    )

    # ═══════════════════════════════════════════════════════ REFERENCES
    doc.add_heading("References", level=1)
    refs = [
        "Cormen et al. Introduction to Algorithms, 3rd ed. MIT Press, 2009.",
        "Dijkstra, E.W. \"A note on two problems in connexion with graphs.\" Numerische Mathematik, 1959.",
        "Bellman, R. Dynamic Programming. Princeton University Press, 1957.",
        "Python 3 Documentation — docs.python.org/3/",
        "CustomTkinter — customtkinter.tomschimansky.com",
    ]
    for i, ref in enumerate(refs, 1):
        p = doc.add_paragraph(f"[{i}] {ref}")
        p.paragraph_format.space_after = Pt(2)
        p.runs[0].font.size = Pt(9)
        p.runs[0].font.color.rgb = GRAY

    # Save
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    doc.save(OUTPUT_PATH)
    print(f"Report saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    build_report()
