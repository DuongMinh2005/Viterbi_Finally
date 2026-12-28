#!/usr/bin/env python3
"""Generate clean black-and-white Excel Verification Plan matching PDF spec."""
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Vplan_Viterbi"

headers = [
    "No", "Big Item", "Medium Item", "Small Item",
    "Description", "Priority", "Test File", "Test Method",
    "Result", "Coverage Target", "Note"
]

rows = [
    [1, "Reset & Init", "Async Reset", "Power-on reset", "Kiem tra rstn=0 xoa output_done=0, output_data=0, FSM ve ST_IDLE", "High", "tb_viterbi_top.v", "Directed", "PASS", "100%", ""],
    [2, "Reset & Init", "Async Reset", "Mid-decode reset", "Kiem tra rstn=0 khi dang o ST_ACS, ST_MIN, ST_TB, pulse output_done", "High", "tb_viterbi_top.v", "Directed", "PASS", "100%", "TEST 4"],
    [3, "BMU", "Hamming Distance", "All 4 symbols", "Kiem tra bm_00..bm_11 voi sym_in = 00, 01, 10, 11", "High", "test_bmu.v", "Exhaustive", "PASS", "100%", "4/4 PASS"],
    [4, "ACS", "Add-Compare-Select", "4 states & tie-break", "Kiem tra cong 4-bit, so sanh <=, cat 3-bit, bit survivor", "High", "test_acs.v", "Directed+Sweep", "PASS", "100%", "4608/4608 PASS"],
    [5, "MIN Finder", "Binary Min Tree", "All valid tuples", "Kiem tra tat ca 7^4 = 2401 to hop pm0..pm3 trong [0..6]", "High", "test_min.v", "Exhaustive", "PASS", "100%", "2401/2401 PASS"],
    [6, "System Decode", "PDF Reference", "Example 011001", "Ma hoa 011001 -> 010111111011, giai ma khoi phuc dung 011001", "High", "tb_viterbi_top.v", "Directed", "PASS", "100%", "TEST 2"],
    [7, "System Decode", "File Regression", "output.txt vs input.txt", "Doc tu dong 256 mau 16-bit tu output.txt, so sanh voi input.txt", "High", "tb_viterbi_top.v", "Exhaustive", "PASS", "100%", "256/256 PASS"],
    [8, "Error Correction", "1-bit Error", "Bits 0..13", "Dao 1 bit tren tat ca 256 codeword x 14 vi tri (3584 cases)", "High", "tb_viterbi_top.v", "Exhaustive", "PASS", "100%", "3584/3584 PASS"],
    [9, "Error Correction", "1-bit Error", "Tail bits 14..15", "Thong ke tie-break cho symbol cuoi khong tail bit (512 cases)", "Medium", "tb_viterbi_top.v", "Exhaustive", "PASS", "Info", "256/512 tie match"],
    [10, "Error Correction", "Multi-bit Stress", "Worst-case patterns", "Thu cac mau FFFF, 0000, AAAA, 5555, F0F0, 0F0F, 3333, CCCC", "Medium", "tb_viterbi_top.v", "Directed", "PASS", "Toggle", "TEST 6"],
    [11, "Protocol", "Enable Handshake", "1-cycle pulse", "Kich hoat viterbi_enable 1 chu ky, kiem tra output_done dung 1T", "High", "tb_viterbi_top.v", "Directed", "PASS", "100%", "Latency 18T"],
    [12, "Protocol", "Enable Handshake", "Held-high enable", "Giu viterbi_enable=1 lien tuc, khong tu re-trigger trong pulse done", "High", "tb_viterbi_top.v", "Directed", "PASS", "100%", "TEST 3"],
    [13, "Protocol", "Disturbance", "Mid-decode input", "Thay doi input_data khi dang giai ma, ket qua khong bi sai", "High", "tb_viterbi_top.v", "Directed", "PASS", "100%", "TEST 3"],
    [14, "Code Coverage", "DUT Coverage", "Line/Branch/FSM", "Kiem tra Verilator coverage cho toan bo 7 file RTL", "High", "sim/run_sim.sh", "Coverage", "PASS", "100%", "Line & Branch 100%"],
    [15, "Equivalence", "Baseline vs Opt", "Regression match", "Doi chieu ket qua v0 Baseline va v1 Optimized (6 blocks)", "High", "sim/run_sim.sh", "Regression", "PASS", "100%", "0 sai khac"],
]

thin = Side(border_style="thin", color="000000")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
hdr_fill = PatternFill("solid", fgColor="E6E6E6")

ws.append(headers)
for col_i, cell in enumerate(ws[1], 1):
    cell.font = Font(name="Arial", size=10, bold=True)
    cell.fill = hdr_fill
    cell.border = border
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

for r_idx, r in enumerate(rows, 2):
    ws.append(r)
    for c_idx, cell in enumerate(ws[r_idx], 1):
        cell.font = Font(name="Arial", size=9.5)
        cell.border = border
        align_h = "center" if c_idx in (1, 6, 8, 9, 10) else "left"
        cell.alignment = Alignment(horizontal=align_h, vertical="center", wrap_text=True)

widths = [5, 16, 18, 19, 44, 9, 18, 14, 9, 14, 18]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
ws.row_dimensions[1].height = 24
for r_i in range(2, len(rows) + 2):
    ws.row_dimensions[r_i].height = 24

out_path = Path(__file__).resolve().parent.parent / "docs" / "Vplan_Viterbi.xlsx"
wb.save(out_path)
print("Saved Vplan:", out_path)
