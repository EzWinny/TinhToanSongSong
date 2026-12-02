# Dàn ý chia báo cáo thành 4 phần thuyết trình (23 Slide)

Tài liệu này chia toàn bộ nội dung báo cáo (`Report/Bao-cao-LLM-HPC-Mandelbrot*.pdf`, 50–53 trang) thành **4 phần thuyết trình cân đối (23 slide, tổng ~22–25 phút + Q&A)**, bám sát phân công 4 thành viên và liên kết thẳng tới các file chú thích chi tiết trong `Slides/notes/`.

---

## Tổng quan phân chia thời lượng & phạm vi báo cáo

| Phần thuyết trình | Slide | Thời lượng | Người trình bày (MSSV) | Phạm vi tương ứng trong báo cáo | File chú thích chi tiết |
|---|---|---|---|---|---|
| **Mở đầu chung** | 1 – 2 | ~0,5 phút | Trần Lý Dũng (`24001658`) | Trang bìa & Bảng 1 (Phân công) | — |
| **Phần 1 • Giới thiệu bài toán** | 3 – 5 | ~4 phút | Trần Lý Dũng (`24001658`) | Phần 1 (*1.1–1.4*) + Mục 2.1 (*Tập Mandelbrot*) | [`notes/01-phan-1-gioi-thieu-bai-toan.md`](notes/01-phan-1-gioi-thieu-bai-toan.md) |
| **Phần 2 • 5 mô hình & Thực nghiệm** | 6 – 10 | ~4,5 phút | Nguyễn Quang Anh (`24001649`) | Mục 2.2–2.7 (*C++ & 5 mô hình*) + Phần 3 (*3.1–3.7*) | [`notes/02-phan-2-kien-truc-thuc-nghiem-va-demo.md`](notes/02-phan-2-kien-truc-thuc-nghiem-va-demo.md) |
| **Phần 3 • Phân tích lỗi thực tế** | 11 – 16 | ~5,5 phút | Đồng Đức Dương (`24001659`) | Phần 4 (*4.1–4.5*) + Phần 5 (*5.1–5.5*) + mã gốc `distributed-cpp-ai-main/` | [`notes/03-phan-3-phan-tich-loi-thuc-te.md`](notes/03-phan-3-phan-tich-loi-thuc-te.md) |
| **Phần 4 • Hiệu năng, Gemini 4 & Kết luận** | 17 – 21 | ~6,5 phút | Nguyễn Như Bảo (`24001655`) | Phần 4 (*4.6–4.9*) + Phần 5 (*5.6–5.7*) + Phần 6 (*6.1–6.4*) | [`notes/04-phan-4-hieu-nang-va-tong-ket.md`](notes/04-phan-4-hieu-nang-va-tong-ket.md) |
| **Demo trực tiếp chốt bài** | 22 | ~3 phút | Nguyễn Quang Anh (`24001649`) | `Demo/interactive.py` *(Menu 1, 5, 3, 4)* | [`notes/02-phan-2-kien-truc-thuc-nghiem-va-demo.md`](notes/02-phan-2-kien-truc-thuc-nghiem-va-demo.md) |
| **Hỏi – Đáp (Q&A)** | 23 | ~5–10 phút | **Cả 4 thành viên** | Phụ lục C + toàn bộ báo cáo | [`notes/05-qa-phan-bien-va-luu-y-chung.md`](notes/05-qa-phan-bien-va-luu-y-chung.md) |

*(Nếu nhóm chỉ trình bày bản báo cáo gốc 50 trang chưa gồm Gemini 4, có thể lược Slide 20–21, còn lại 21 slide.)*

---

## Mở đầu chung *(Slide 1 – 2)*

- **Slide 1 — Trang bìa:** Tên đề tài (tiếng Việt + tiếng Anh), Trường ĐHKHTN – Khoa Toán-Cơ-Tin học, danh sách 4 thành viên kèm MSSV, GVHD (TS. Nguyễn Hải Vinh, TS. Mạc Đăng Trường).
- **Slide 2 — Bố cục 4 phần thuyết trình:** Hiển thị rõ 4 phần và người phụ trách trình bày từng phần.

---

## Phần 1 • Giới thiệu bài toán *(Slide 3 – 5 | Trần Lý Dũng)*

> Xem giải thích chi tiết từng hình & lời dẫn tại [`notes/01-phan-1-gioi-thieu-bai-toan.md`](notes/01-phan-1-gioi-thieu-bai-toan.md).

| Slide | Tiêu đề slide | Nội dung chính cô đọng | Hình / Bảng đưa lên slide |
|---|---|---|---|
| **Slide 3** | Bối cảnh & Vấn đề nghiên cứu *(Mục 1.1–1.2)* | Hai trụ cột HPC (chia sẻ vs phân tán), không gian lỗi C++/OpenMP/MPI, thách thức với LLM; 3 khoảng trống nghiên cứu (đơn mô hình, thiếu đo scaling, bỏ ngỏ hệ sinh thái) & vai trò benchmark tối thiểu của Mandelbrot. | Khung 1.1 – 1.2 |
| **Slide 4** | Mục tiêu, 3 Câu hỏi RQ & Đóng góp *(Mục 1.3–1.4)* | Đánh giá 4 LLM × 5 biến thể (ảnh chụp thời điểm); 3 câu hỏi RQ1 (biên dịch), RQ2 (lỗi thực thi/ngữ nghĩa), RQ3 (mở rộng & so sánh mã con người); 4 đóng góp bài gốc + 3 đóng góp mở rộng của báo cáo nhóm. | Khung 1.3 – 1.4 |
| **Slide 5** | Bài toán tập Mandelbrot & đặc trưng tính toán | Công thức lặp $z_{k+1}=z_k^2+c$; 3 đặc trưng HPC: *độc lập dữ liệu*, **tải phân bố không đều theo vị trí $c$** (xa tập thoát sớm, sát biên tăng vọt, trong tập chạm $I_{\max}$), *compute-bound*; định dạng Netpbm không cần thư viện ngoài. | **Hình 1** (`Report/figures/mandelbrot_coroutine.png`, `mandelbrot_mpi.jpg`) |

---

## Phần 2 • 5 mô hình & Kiến trúc thực nghiệm *(Slide 6 – 10 | Nguyễn Quang Anh)*

> Xem giải thích chi tiết tại [`notes/02-phan-2-kien-truc-thuc-nghiem-va-demo.md`](notes/02-phan-2-kien-truc-thuc-nghiem-va-demo.md) và [`notes/02b-kich-ban-noi-quang-anh.md`](notes/02b-kich-ban-noi-quang-anh.md).

| Slide | Tiêu đề slide | Nội dung chính cô đọng | Hình / Bảng đưa lên slide |
|---|---|---|---|
| **Slide 6** | Song song hóa trong C++ hiện đại | Sự tiến hóa chuẩn C++11 (`std::async`) → C++17 (`std::execution::par`) → C++20 (`coroutines`, `latch`/`barrier`); tính năng càng mới dữ liệu huấn luyện càng ít. | **Hình 2** (`Report/figures/fig_timeline.png`) |
| **Slide 7** | 5 mô hình song song được đánh giá | Tóm tắt cơ chế, cách chỉnh số luồng/phân vùng và điểm dễ sai của 4 biến thể bộ nhớ chia sẻ (C++11, C++17, C++20, OpenMP) + 1 biến thể phân tán (MPI+OpenMP). | **Bảng 2** (tách rõ chia sẻ / phân tán) |
| **Slide 8** | Ma trận thực nghiệm & Hạ tầng đo | 4 LLM (ChatGPT-5, ChatGPT-4, Claude, LLaMA) × 5 biến thể = **20 chương trình** (zero-shot 1 lần sinh); cụm `rostam` (Xeon Gold 6148, 20 lõi/nút, GCC 11.5, Intel TBB 2022.2, OpenMPI 5.0.7). | **Bảng 4** & **Bảng 5** (lưới 2×2) |
| **Slide 9** | Thiết kế bộ prompt P1, P2, P3 | Trích ngắn gọn P1 (C++11/17/20), P2 (OpenMP), P3 (MPI+OpenMP); nhấn **2 chi tiết sống còn**: P3 bắt buộc có cờ `-p` (tránh mọi rank tính lặp cả ảnh) và prompt **không cố định tọa độ/độ phân giải**. | Khung 3 prompt P1–P3 |
| **Slide 10** | Quy trình kiểm định & Độ đo | 4 cổng kiểm định (Build → Run → Kiểm tra ảnh → LOC/COCOMO/Scaling); công thức thông lượng `pixel updates per second` = $(W\cdot H)/T_{\text{compute}}$ **loại trừ I/O**; giới hạn so sánh với máy local (12 luồng, không có TBB/MPI). | Sơ đồ 4 bước + công thức Throughput |

---

## Phần 3 • Phân tích lỗi thực tế *(Slide 11 – 16 | Đồng Đức Dương)*

> Xem giải thích chi tiết các lỗi & cách đọc Hình 3–4 tại [`notes/03-phan-3-phan-tich-loi-thuc-te.md`](notes/03-phan-3-phan-tich-loi-thuc-te.md).

| Slide | Tiêu đề slide | Nội dung chính cô đọng | Hình / Bảng đưa lên slide |
|---|---|---|---|
| **Slide 11** | Tỉ lệ thành công: Hố ngăn cách Build vs Run | 3/4 mô hình biên dịch 100% nhưng thực thi tụt mạnh: ChatGPT-4 còn 20% (1/5), Claude 40%/60%, LLaMA 0%; chỉ ChatGPT-5 đạt 100% cả 3 tiêu chí. *(Ghi chú ngắn việc đối chiếu phát hiện lệch nội tại Bảng III vs I–II.)* | **Bảng 6** |
| **Slide 12** | Lỗi thực tế ở ChatGPT-4, Claude & Đối chiếu ChatGPT-5 *(Mã gốc)* | Trích mã gốc từ `distributed-cpp-ai-main/`: ChatGPT-4 lỗi chỉ số CLI (`openmp.cpp`) & đặt nhầm `OMP_NUM_THREADS` cho TBB (`parallel_algorithm.cpp`); Claude treo `final_suspend = suspend_never` (`coroutines.cpp`) & quên gọi API luồng; đối chiếu ChatGPT-5 (0 lỗi). | 3 trích đoạn mã gốc Zenodo |
| **Slide 13** | Chuỗi lỗi chồng chất ở LLaMA: Chia sẻ & MPI *(Mã gốc)* | Chia sẻ (`shared/Llama/`): API ảo `concurrency_hint`, lỗi `std::distance(iterator, Pixel*)`, *double-free* coroutine & ảnh đen `P4/P5`; MPI (`llama.cpp` $\to$ `llama_corrected.cpp`): ghi tràn heap vì `pixels[row * width + col]` ở `rank >= 1`, lệch đệm `MPI_Gather` $\to$ `Gatherv`, đặt timer trước gather. | 2 trích đoạn mã gốc Zenodo |
| **Slide 14** | Phân loại lỗi & Hai lớp kiến thức | Phân tầng lỗi (cú pháp / giao diện / hệ sinh thái / vòng đời tài nguyên / định dạng / đo đạc); giải thích vì sao LLM mạnh ở *Lớp 1 (cú pháp)* nhưng yếu ở *Lớp 2 (ngữ cảnh thực thi)*. | **Bảng 8** |
| **Slide 15** | Kích thước mã (LOC) & Bảng 9 (MPI+OpenMP) | LLaMA coroutine phải vá thêm 37–39 dòng (MPI vá từ 71→82); GPT-5 dài nhất (143) nhưng sạch nhất; Claude viết dài ở bộ nhớ chia sẻ nhưng vẫn treo coroutine. | **Hình 3** (`Report/figures/fig_loc.png`) + **Bảng 9** |
| **Slide 16** | Đánh giá chất lượng – công sức (COCOMO) | Đọc biểu đồ COCOMO toàn cỡ: cụm đen ChatGPT-5 ở góc trên `Good`, 2 outlier xám LLaMA rơi xuống đáy; **chất lượng không tỉ lệ với LOC**. | **Hình 4** (`Report/figures/fig_cocomo.png`) |

---

## Phần 4 • Hiệu năng, Gemini 4, Kết luận & Demo chốt bài *(Slide 17 – 23 | Nguyễn Như Bảo + Demo: Quang Anh)*

> Xem giải thích chi tiết Hình 5–8 & kết luận tại [`notes/04-phan-4-hieu-nang-va-tong-ket.md`](notes/04-phan-4-hieu-nang-va-tong-ket.md).

| Slide | Tiêu đề slide | Nội dung chính cô đọng | Hình / Bảng đưa lên slide |
|---|---|---|---|
| **Slide 17** | Mở rộng trên 1 nút (1–20 lõi) | 4 đồ thị toàn cỡ `(a) Async`, `(b) Par_algo`, `(c) Coroutine`, `(d) OpenMP` theo `pixel updates/s`; nhấn mạnh **2 kiểu đường phẳng trái ngược** (phẳng trên cao = bỏ qua `-t` vs phẳng sát trục `0` = bị nén trên thang `×10⁹`); lưu ý nhãn Hình 5d. | **Hình 5** (`Report/figures/fig_scaling_shared.png`) |
| **Slide 18** | Mở rộng phân tán (1–12 nút) & So sánh mã con người | Thang log₂ trên ảnh `12000×80000`: cả 4 LLM mở rộng được sau khi sửa nhưng **đều chững ở bước `2→4` nút** (do chia tĩnh hàng gặp mất cân bằng đối xứng Mandelbrot); tổng kết so với `Human [5]` (sách *Parallel C++*): LLM ngang/vượt ở mẫu đơn giản, thua ở coroutine & MPI. | **Hình 6** (`Report/figures/fig_scaling_dist.png`) + **Bảng 10** |
| **Slide 19** *(Bản mở rộng)* | Kiểm chứng bổ sung trên **Gemini 4 Hydrogen** | Gửi nguyên văn P1–P3 trên máy cục bộ (12 luồng, GCC 13.2): **0 lỗi, 0 cảnh báo, 0 dòng phải sửa** ở các biến thể chạy được; ảnh P4 đúng ngay lần đầu; khắc phục triệt để lỗi coroutine (`std::jthread` + `std::latch`), TBB (`__has_include` + cảnh báo) và MPI (`block-cyclic` + `MPI_Gatherv`). | **Hình 7** (`Report/figures/fig_gemini4_mandelbrot.png`) + **Bảng 11** |
| **Slide 20** *(Bản mở rộng)* | Thông lượng `×10⁷ px/s` & Speedup của Gemini 4 | Đưa về cùng hệ quy chiếu `pixel updates/s`: OpenMP (`3,23×10⁷`, `11,23×`) dẫn đầu nhóm Gemini 4 do xử lý `2048×2048`, kế tiếp coroutine (`1,85×10⁷`, `10,50×`) và async (`1,75×10⁷`, `10,56×`); giải thích độ cao chênh với `mandel_omp` (`5,36×10⁷`) do diện tích miền phức mặc định khác nhau. | **Hình 8** (`Report/figures/fig_gemini4_scaling.png`) |
| **Slide 21** | Kết luận, 5 Khuyến nghị & Hướng phát triển | LLM là trợ lý sinh bản nháp HPC tốt nhưng chưa thay thế kỹ sư; **5 khuyến nghị thực dụng** + danh mục kiểm duyệt (Bảng 12); hạn chế nghiên cứu (sinh 1 lần, bài toán đơn giản) và 4 hướng mở rộng (stencil/FFT, lặp thống kê, agentic 2026 `[9]–[11]`). | 5 gạch đầu dòng khuyến nghị + tóm tắt **Bảng 12** |
| **Slide 22** | **Demo trực tiếp chốt bài (`Demo/`)** *(Quang Anh)* | Chạy `python interactive.py` (sau `deactivate` `.venv`): **Menu 1** (tuần tự vs OpenMP) → **Menu 5** (mở ảnh) → **Menu 3** (`static` vs `dynamic`) → **Menu 4** (`--ignore-t` tạo đường phẳng tái hiện lỗi ChatGPT-4). | Live terminal + `Demo/speedup.png` / `mandel_view.png` |
| **Slide 23** | Cảm ơn & Hỏi – Đáp (Q&A) | Chốt bài và mở phần hỏi đáp *(cả 4 thành viên cùng tham gia theo phân vai tại [`notes/05-qa-phan-bien-va-luu-y-chung.md`](notes/05-qa-phan-bien-va-luu-y-chung.md))*. | Slide kết gọn gàng |
