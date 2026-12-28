# Tổng hợp So sánh Kết quả Tổng hợp & Tối ưu hóa (Yosys 0.33 `abc -g cmos2`)

| Chỉ số (Đo thực tế trên VM) | Baseline v0 | Tối ưu v1 (6 blocks, giữ phân cấp) | Tối ưu v1 (flatten) | Cải thiện (v1 flat vs v0) |
|---|---:|---:|---:|---:|
| Tổng số cell | 890 | 704 | 598 | **−292 cell (−32.8%)** |
| Số Flip-Flop (DFF) | 93 | 76 | 76 | **−17 DFF (−18.3%)** |
| Cổng tổ hợp (NAND+NOR+NOT) | 797 | 628 | 522 | **−275 cổng (−34.5%)** |
| Số wires / wire bits | 797 / 947 | 629 / 866 | 537 / 623 | **−324 wire bits (−34.2%)** |
| Đường tới hạn LTP (`cmos2`) | 25 levels | 18 levels | 18 levels | **−7 levels (−28.0%)** |
| Độ trễ khung 16 bit | 18 chu kỳ | 18 chu kỳ | 18 chu kỳ | Giữ nguyên (18T) |
| Cảnh báo tổng hợp Yosys | 1 | 0 | 0 | Sạch hoàn toàn |
| Số block phân cấp trong top | 1 | **6 blocks (≥ 5 yêu cầu)** | Flat | Đáp ứng layout top |

## Phân bổ chi tiết theo 6 block (bản giữ phân cấp)

| Block | Module | Tổng cell | DFF | NAND | NOR | NOT | LTP riêng (`cmos2`) | Diện tích cell ước lượng* |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Block 1: `u_ctrl` | `viterbi_fsm` | 41 | 6 | 16 | 10 | 9 | 7 levels | ~255 µm² |
| Block 2: `u_pmu` | `viterbi_pmu` | 103 | 28 | 62 | 2 | 11 | 4 levels | ~905 µm² |
| Block 3: `u_bmu` | `viterbi_bmu` | 13 | 0 | 5 | 3 | 5 | 3 levels | ~43 µm² |
| Block 4: `u_acs` | `viterbi_acs` | 312 | 0 | 144 | 120 | 48 | 14 levels | ~1,110 µm² |
| Block 5: `u_min` | `viterbi_min` | 75 | 0 | 28 | 34 | 13 | 14 levels | ~265 µm² |
| Block 6: `u_tb` | `viterbi_traceback` | 160 | 42 | 99 | 9 | 10 | 7 levels | ~1,375 µm² |
| **Tổng** | **`viterbi_top`** | **704** | **76** | **354** | **178** | **96** | **18 levels** | **~3,953 µm²** |

*\*Ước lượng phân tích dựa trên diện tích cell điển hình SkyWater 130nm HD (`DFF ≈ 22.5 µm²`, `NAND2/NOR2 ≈ 3.75 µm²`, `INV ≈ 2.5 µm²`). Số liệu chính thức sign-off cần chạy Cadence Genus/Innovus hoặc OpenROAD với bộ PDK Sky130 thật trong thư mục `lib/`, `lef/`, `qrc/`.*
