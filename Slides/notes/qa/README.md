# Bộ ngân hàng câu hỏi phản biện theo từng thành viên (`Slides/notes/qa/`)

Thư mục này tổng hợp **53 câu hỏi giả định đóng vai giảng viên môn Tính toán song song** (TS. Nguyễn Hải Vinh / TS. Mạc Đăng Trường), chia riêng theo đúng slide, hình vẽ, bảng số liệu và đoạn mã mà từng thành viên phụ trách.

Mỗi câu hỏi đều có đầy đủ: **mức độ (`Cơ bản` / `Hiểu sâu` / `Hỏi xoáy`)**, **số slide liên quan**, **ý đồ của thầy**, **câu trả lời mẫu gọn 20–40 giây** và **bẫy cần tránh**.

---

## 1. File câu hỏi của từng thành viên

| Thành viên (MSSV) | Phần trình bày & Slide | File ngân hàng câu hỏi | Số câu | Trọng tâm thầy hay hỏi xoáy |
|---|---|---|---:|---|
| **Trần Lý Dũng** (`24001658`) | **Phần 1 • Giới thiệu bài toán** *(Slide 1–5)* | [`01-qa-tran-ly-dung-phan-1.md`](01-qa-tran-ly-dung-phan-1.md) | 12 | Chia sẻ vs phân tán, ngưỡng $|z|>2$, mất cân bằng tải Mandelbrot, lý do chọn bài toán "dễ", đóng góp riêng của nhóm |
| **Nguyễn Quang Anh** (`24001649`) | **Phần 2 • 5 mô hình & Thực nghiệm** *(Slide 6–10)* + **Demo cuối bài** *(Slide 22)* | [`02-qa-nguyen-quang-anh-phan-2.md`](02-qa-nguyen-quang-anh-phan-2.md) | 14 | `std::async` vs `thread`, `par` vs `par_unseq`, coroutine không phải thread, hybrid MPI+OpenMP, `static/dynamic/guided`, bẫy `--ignore-t`, SMT/lõi vật lý trong Demo |
| **Đồng Đức Dương** (`24001659`) | **Phần 3 • Phân tích lỗi thực tế** *(Slide 11–16)* | [`03-qa-dong-duc-duong-phan-3.md`](03-qa-dong-duc-duong-phan-3.md) | 14 | Hỏi thẳng vào **code gốc Slide 12–13** (`OPENMP_NUM_THREADS`/TBB, `suspend_never` treo vs double-free, P4/P5, tràn heap `rank>=1`, `Gather` vs `Gatherv`, timer MPI), lệch `40%/60%`, hạn chế COCOMO |
| **Nguyễn Như Bảo** (`24001655`) | **Phần 4 • Hiệu năng, Gemini 4 & Tổng kết** *(Slide 17–21)* | [`04-qa-nguyen-nhu-bao-phan-4.md`](04-qa-nguyen-nhu-bao-phan-4.md) | 13 | 2 kiểu đường phẳng Hình 5, giải thích toán học chững `2→4` nút (và bật lại ở `4→8`), diện tích miền phức Gemini 4, cắt tỉa cardioid của TBB, mở rộng sang Stencil/FFT/Agentic |

> **Tóm tắt nhanh 12 câu tủ chung cho cả nhóm:** vẫn giữ tại [`../05-qa-phan-bien-va-luu-y-chung.md`](../05-qa-phan-bien-va-luu-y-chung.md).

---

## 2. Nguyên tắc ứng xử khi trả lời câu hỏi trước giảng viên

1. **Trả lời thẳng kết luận trước (1 câu), rồi mới giải thích (2–3 ý):** tránh kể lể dài dòng từ đầu bài.
2. **Chỉ thẳng vào hình / dòng code trên slide** khi giải thích (đặc biệt Slide 13–14 của Dương và Slide 18–21 của Bảo) — thao tác này tạo cảm giác làm chủ bài tuyệt đối.
3. **Biết cách "chuyền bóng" đúng người khi gặp câu hỏi chéo phần:**
   - Ví dụ thầy hỏi Dũng sâu về lỗi code coroutine → Dũng chốt 1 câu nguyên lý chung rồi nói: *"Chi tiết dòng mã `final_suspend` em xin mời bạn Đức Dương (phụ trách Phần 3) bổ sung thêm ạ."*
4. **Không bịa số liệu hay cơ chế khi không chắc:** nếu thầy hỏi vượt phạm vi thực nghiệm (ví dụ cụm GPU hay bài toán FEM cụ thể), hãy thừa nhận thẳng đó là phạm vi chưa chạy thực nghiệm và liên hệ về phần *Hạn chế & Hướng phát triển* ở Slide 22.
