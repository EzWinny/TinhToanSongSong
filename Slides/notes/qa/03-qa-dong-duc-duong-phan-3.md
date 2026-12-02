# Ngân hàng câu hỏi phản biện — Phần 3: Phân tích lỗi thực tế (Slide 12–17)

- **Người trình bày:** Đồng Đức Dương (`24001659`)
- **Phạm vi phụ trách:** Slide 12–17 (*Bảng 6 Build vs Run, Mã gốc lỗi ChatGPT-4/Claude/ChatGPT-5 — Slide 13, Chuỗi lỗi LLaMA Chia sẻ & MPI — Slide 14, Bảng 8 Phân loại lỗi & 2 lớp kiến thức — Slide 15, Hình 3 LOC & Bảng 9 — Slide 16, Hình 4 COCOMO — Slide 17*)
- **Người hỗ trợ khi cần chuyền bóng:** Nguyễn Quang Anh *(Phần 2)*
- **Gợi ý đặc biệt:** Vì Slide 13 và Slide 14 chiếu trực tiếp **đoạn mã C++ gốc** từ kho `distributed-cpp-ai` của tác giả, thầy rất có khả năng chỉ thẳng vào một dòng code trên slide và hỏi: *"Dòng này sai chỗ nào, chạy lên thì bị gì, sửa ra sao?"*

---

## Nhóm A — Câu hỏi cơ bản (Tỉ lệ thành công & Đọc biểu đồ)

### Câu 3.1 `[Cơ bản | Slide 12 — Bảng 6]`
> **Thầy hỏi:** *"Tại sao ChatGPT-4 biên dịch thành công tới 100% (5/5 chương trình) mà tỉ lệ thực thi không lỗi lại tụt thảm xuống chỉ còn 20% (1/5)?"*

- **Ý đồ của thầy:** Kiểm tra thông điệp cốt lõi của Phần 3 (*Build PASS ≠ Run OK*).
- **Trả lời mẫu:**
  - Trình biên dịch C++ chỉ kiểm tra **cú pháp và kiểu tĩnh** (*Lớp 1*), không kiểm tra được **ngữ nghĩa thực thi và giao diện dòng lệnh** (*Lớp 2*).
  - Ở cả **4/4 biến thể bộ nhớ chia sẻ**, ChatGPT-4 đều in hướng dẫn CLI đầy đủ nhưng **chỉ phân tích đúng cờ `-t`** và bỏ qua hết các tham số độ phân giải/tọa độ còn lại; riêng ở C++17 `par_algo` còn đặt nhầm biến môi trường `OPENMP_NUM_THREADS` thay vì gọi Intel TBB. Vì vậy cả 4 bản chia sẻ đều bị đánh dấu lỗi thực thi (`×`), chỉ duy nhất **MPI+OpenMP** chạy sạch (`1/5 = 20%`).

---

### Câu 3.2 `[Cơ bản | Slide 12 — Bảng 6]`
> **Thầy hỏi:** *"Trong Bảng 6 tại sao em lại ghi hai con số `40% / 60%` cho Claude và LLaMA? Cuối cùng số nào mới đúng?"*

- **Ý đồ của thầy:** Thầy thử xem nhóm có tự đối chiếu số liệu bài báo gốc hay chép nhầm. (Đây là câu **cực dễ ăn điểm cộng**!)
- **Trả lời mẫu:**
  - Đây là **sai lệch nội tại trong chính bài báo gốc `LLM.pdf`** mà nhóm phát hiện khi kiểm tra lại:
    - Ở **Bảng III** (tổng hợp), tác giả in `40%` cho Thực thi của Claude, và `40%` cho Biên dịch & Tính đúng của LLaMA.
    - Nhưng nếu đếm trực tiếp từng dấu `✓` trong **Bảng I (4 bản chia sẻ) + Bảng II (1 bản MPI)** của chính bài báo đó, cả ba ô trên đều có **`3/5 = 60%`** dấu `✓` (ví dụ Claude chạy sạch ở Async, OpenMP và MPI+OpenMP = 3/5).
  - Ngoài ra ở văn bản Mục VI.C tác giả viết LLaMA chạy được `20%` (1/5) trong khi Bảng III in `0%`. Nhóm giữ nguyên số của tác giả để trung thực nhưng ghi kèm số đếm lại `60%` và chú thích minh bạch.

---

### Câu 3.3 `[Cơ bản | Slide 16 — Hình 3 & Bảng 9]`
> **Thầy hỏi:** *"Nhìn Hình 3 (số dòng mã LOC), Claude gần như viết dài nhất ở mọi biến thể bộ nhớ chia sẻ. Có phải mô hình viết càng nhiều dòng code thì chất lượng càng tốt không?"*

- **Ý đồ của thầy:** Kiểm tra khả năng rút kết luận từ biểu đồ LOC.
- **Trả lời mẫu:**
  - **Không.** Hình 3 chứng minh điều ngược lại: **chất lượng không tỉ lệ thuận với độ dài mã**.
  - Claude viết dài nhất (~`137–192 LOC`, nhiều chú thích giải thích rất đẹp), thậm chí dài hơn cả ChatGPT-5 ở Async, Parallel Algorithms và OpenMP, nhưng vẫn bị **treo vô hạn ở coroutine** và chỉ viết **comment thay vì code** ở C++17 parallel algorithms.
  - Còn ở LLaMA coroutine (Hình 3a), thanh hai màu cho thấy con người phải **vá thêm ~37–39 dòng** vào `~98` dòng gốc để sửa hết chuỗi lỗi biên dịch, double-free và định dạng P4/P5 (và ở MPI Bảng 9 phải sửa từ `71 → 82 LOC`).

---

### Câu 3.4 `[Cơ bản | Slide 17 — Hình 4 COCOMO]`
> **Thầy hỏi:** *"Trên Hình 4 (COCOMO), đọc hai biểu đồ trái và phải thế nào cho đúng? Tại sao hình trái có 4 màu còn hình phải toàn màu đen?"*

- **Ý đồ của thầy:** Kiểm tra có thực sự hiểu ký hiệu của Hình 4 không (rất dễ đọc nhầm nếu không để ý!).
- **Trả lời mẫu:**
  - Cả hai hình đều có **trục ngang** là công sức ước lượng theo COCOMO (`Easy → Difficult`) và **trục dọc** là chất lượng tổng hợp (`Poor → Good`) — càng nằm **cao phía trên (`Good`)** càng tốt.
  - Tuy nhiên tác giả đổi quy ước ký hiệu giữa 2 hình:
    - **Hình trái (Bộ nhớ chia sẻ):** **Màu sắc = LLM** (Đen = ChatGPT-5, Xanh dương = ChatGPT-4, Xanh lá = Claude, Xám = LLaMA), còn **hình dạng = 4 biến thể** (`x`, `♠`, `♣`, `★`). Cụm đen ChatGPT-5 nằm gọn trên đỉnh `Good`; 2 điểm xám của LLaMA rơi xuống đáy `Poor`.
    - **Hình phải (MPI+OpenMP):** chỉ có 1 biến thể nên tất cả đều màu đen, **hình dạng đại diện trực tiếp cho 4 LLM**: `♠` ChatGPT-5 cao nhất, `♣` Claude và `x` ChatGPT-4 gần nhau, `★` LLaMA tụt xuống thấp nhất do lỗi thực thi.

---

## Nhóm B — Câu hỏi xoáy thẳng vào ĐOẠN CODE GỐC trên Slide 13 & Slide 14

### Câu 3.5 `[Hiểu sâu | Slide 13 — Mã ChatGPT-4]`
> **Thầy hỏi:** *"Ở Slide 13, đoạn code C++17 `parallel_algorithm.cpp` của ChatGPT-4 bị lỗi gì? Nếu đổi `OPENMP_NUM_THREADS` thành đúng tên `OMP_NUM_THREADS` thì GCC có nhận số luồng không?"*

- **Ý đồ của thầy:** Bẫy cực hay! Kiểm tra sinh viên có phân biệt được 2 lỗi chồng nhau ở đây không.
- **Trả lời mẫu:**
  - **Vẫn KHÔNG nhận!** Ở đây ChatGPT-4 mắc **2 lỗi cùng lúc**:
    1. Gõ sai tên biến môi trường OpenMP (`OPENMP_NUM_THREADS` thay vì `OMP_NUM_THREADS`).
    2. **Lỗi gốc nghiêm trọng hơn:** trên Linux/GCC (`libstdc++`), backend thực thi của `std::execution::par` là **Intel TBB**, hoàn toàn không phải OpenMP! Nên kể cả có sửa thành `OMP_NUM_THREADS` thì Intel TBB vẫn phớt lờ và dùng toàn bộ 20 lõi.
  - Cách sửa chuẩn (như ChatGPT-5 đã làm) là dùng API của Intel TBB:
    `tbb::global_control limit(tbb::global_control::max_allowed_parallelism, num_threads);`

---

### Câu 3.6 `[Hiểu sâu | Slide 13 — Mã Claude Coroutine]`
> **Thầy hỏi:** *"Chỉ vào đoạn code của Claude trên Slide 13: tại sao `final_suspend() { return std::suspend_never{}; }` lại làm vòng lặp `while (!tasks[i].done())` treo vô hạn, trong khi đổi sang `std::suspend_always` thì hết treo?"*

- **Ý đồ của thầy:** Kiểm tra hiểu sâu nhất về C++20 coroutines — câu hỏi phân loại sinh viên giỏi!
- **Trả lời mẫu:**
  - Trong chuẩn C++20, khi coroutine chạy xong thân hàm, nó đi vào điểm treo cuối `final_suspend()`.
  - Nếu `final_suspend()` trả về **`std::suspend_always`**, coroutine **tạm dừng tại điểm cuối và giữ nguyên frame** trong bộ nhớ; lúc này `handle.done()` được định nghĩa rõ ràng là trả về **`true`**, vòng `while (!done())` thoát ra, rồi destructor của `Task` gọi `handle.destroy()` để dọn sạch frame một cách an toàn.
  - Ngược lại, Claude trả về **`std::suspend_never`**, nghĩa là coroutine chạy tuột qua điểm cuối và **tự hủy ngay frame của chính nó**! Khi luồng chính gọi `tasks[i].done()` trên một handle đã bị hủy, đó là **Undefined Behavior (UB)** (hoặc `done()` không bao giờ trả về `true`), dẫn tới vòng lặp `while` quay mãi mãi không dừng.

---

### Câu 3.7 `[Hiểu sâu | Slide 14 — Mã LLaMA Coroutine Double-Free]`
> **Thầy hỏi:** *"Cũng dùng `final_suspend = std::suspend_never`, tại sao code của Claude thì bị treo vô hạn còn code của LLaMA lại bị `Segmentation fault (core dumped)`?"*

- **Ý đồ của thầy:** Câu so sánh cực sắc giữa Claude và LLaMA!
- **Trả lời mẫu:**
  - Cả hai đều sai ở chỗ chọn `final_suspend = std::suspend_never` (tức để runtime tự hủy coroutine frame ngay khi kết thúc):
    - **Claude** dính lỗi **trước khi hủy**: vòng `while (!tasks[i].done())` thăm dò handle đã tự hủy nên bị kẹt lặp vô hạn trước khi kịp chạy tới destructor.
    - **LLaMA** lại đi tới **destructor của đối tượng `Task`**, và trong destructor đó gọi tiếp `handle.destroy()` (giải phóng đối tượng tác vụ lần thứ hai) → gây lỗi **double-free**, dẫn ngay tới `Segmentation fault (core dumped)`.
  - Bài học chung về vòng đời C++20: hễ destructor của `Task` chịu trách nhiệm gọi `destroy()` thì `final_suspend()` **bắt buộc** phải là `std::suspend_always`.

---

### Câu 3.8 `[Hiểu sâu | Slide 14 — Mã LLaMA P4 vs P5]`
> **Thầy hỏi:** *"Tại sao LLaMA tính mảng màu theo kiểu P5 nhưng ghi header `P4` lại chỉ ra ảnh đen thui mà không hề báo lỗi hay crash chương trình?"*

- **Ý đồ của thầy:** Kiểm tra hiểu biết về cấu trúc nhị phân Netpbm và khái niệm *silent data corruption*.
- **Trả lời mẫu:**
  - **P5 (PGM nhị phân)** dùng **1 byte (8 bit) cho 1 pixel** (mức xám `0..255`), còn **P4 (PBM nhị phân)** dùng **1 bit cho 1 pixel** (8 pixel nén vào 1 byte, trong đó bit `1` = đen, bit `0` = trắng).
  - Về mặt hệ điều hành, lệnh `ofstream::write()` chỉ ghi một luồng byte ra đĩa rồi thoát bình thường (`exit 0`) — trình biên dịch và OS không hề biết ngữ nghĩa bên trong file ảnh.
  - Khi trình xem ảnh đọc header `P4`, nó chỉ đọc 1/8 dung lượng đầu tiên và diễn giải các byte mức xám khác `0` thành hàng loạt bit `1` (đen đặc), làm ảnh biến thành màu đen hoàn toàn hoặc sai hoàn toàn hình dạng tập Mandelbrot.

---

### Câu 3.9 `[Hiểu sâu | Slide 14 — Mã LLaMA MPI Heap Corruption]`
> **Thầy hỏi:** *"Trên Slide 14, tại sao code MPI của LLaMA chạy 1 tiến trình thì không sao, nhưng chạy từ 2 tiến trình trở lên lại chết ngay với lỗi `free(): invalid pointer`?"*

- **Ý đồ của thầy:** Kiểm tra xem sinh viên có thực sự đọc hiểu đoạn mã `llama.cpp` chiếu trên Slide 14 không!
- **Trả lời mẫu:**
  - Nhìn vào đoạn mã gốc trên Slide 14: mỗi rank chỉ cấp phát mảng cục bộ `local_pixels` vừa đủ cho **số hàng của riêng mình** (`local_height * width` phần tử, chỉ số hợp lệ từ `0` đến `local_height - 1`).
  - Nhưng trong vòng lặp tính toán, LLaMA lại chạy biến `row` theo **chỉ số hàng toàn cục** (`start_row` đến `end_row`) và ghi thẳng vào `local_pixels[row * width + col]` (quên trừ `start_row`)!
  - Khi chạy **1 tiến trình** (`rank = 0`), `start_row = 0` nên vô tình khớp chỉ số và không crash! Nhưng từ **2 tiến trình trở lên** (`rank >= 1`), `start_row > 0` làm mọi phép ghi đều **tràn ra ngoài vùng nhớ heap đã cấp phát**, phá hỏng metadata của bộ cấp phát bộ nhớ (`malloc/free`), nên khi thoát hàm hủy `std::vector` thì `glibc` báo ngay `free(): invalid pointer`!
  - Sửa bằng cách đổi thành `(row - start_row) * width + col` là hết tràn bộ nhớ.

---

### Câu 3.10 `[Hiểu sâu | Slide 14 — Mã LLaMA MPI_Gather vs MPI_Gatherv]`
> **Thầy hỏi:** *"Sau khi sửa lỗi tràn chỉ số ở trên, tại sao code MPI của LLaMA vẫn bị segfault ở `MPI_Gather`? Sửa bằng `MPI_Gatherv` cần truyền thêm những gì?"*

- **Ý đồ của thầy:** Kiểm tra kiến thức thực hành MPI chuẩn môn Tính toán song song.
- **Trả lời mẫu:**
  - `MPI_Gather` yêu cầu **mọi rank gửi đúng một kích thước bằng nhau** (`sendcount`). Khi chia ảnh kích thước $H$ hàng cho $P$ tiến trình mà $H$ không chia hết cho $P$ (hoặc rank cuối nhận thêm phần dư), kích thước mảng gửi giữa các rank không đều → dùng `MPI_Gather` sẽ đọc/ghi vượt biên buffer gây segfault.
  - Chuyển sang **`MPI_Gatherv`** giải quyết triệt để vì cho phép truyền thêm 2 mảng trên rank gốc (`root = 0`):
    - `recvcounts[r]`: số byte chính xác mà rank `r` gửi về.
    - `displs[r]`: vị trí dịch chuyển (*offset*) nơi đặt dữ liệu của rank `r` trong mảng tổng `gathered_buf`.

---

### Câu 3.11 `[Hiểu sâu | Slide 14 — Mã LLaMA MPI Timer]`
> **Thầy hỏi:** *"Việc LLaMA đặt `MPI_Wtime()` kết thúc TRƯỚC lời gọi `MPI_Gather` gây sai lệch gì trong kết quả đánh giá hiệu năng?"*

- **Ý đồ của thầy:** Kiểm tra kỹ năng đo benchmark phân tán đúng chuẩn.
- **Trả lời mẫu:**
  - Có 2 sai lệch lớn:
    1. **Bỏ sót toàn bộ chi phí truyền thông mạng** để gom ảnh về rank 0 (`MPI_Gather`/`MPI_Gatherv`), khiến thông lượng đo được **cao giả tạo** so với các mô hình khác (vốn tính cả thời gian gom).
    2. **Không đồng bộ kết thúc giữa các nút:** nếu rank 0 tính xong sớm hơn các nút khác (do mất cân bằng tải Mandelbrot), `t_end` đo trên rank 0 chỉ phản ánh thời gian của riêng rank 0 chứ không phải thời gian cả cụm hoàn thành! Đúng chuẩn phải đặt `MPI_Barrier` (hoặc đặt `t_end` sau `MPI_Gatherv` + `MPI_Barrier`), và chỉ loại trừ phần ghi đĩa I/O ở phía sau.

---

## Nhóm C — Câu hỏi xoáy & Tư duy tổng hợp (Slide 15–17)

### Câu 3.12 `[Hỏi xoáy | Slide 15 — Bảng 8]`
> **Thầy hỏi:** *"Ở Slide 15 em chia thành 'Lớp 1 (cú pháp)' và 'Lớp 2 (ngữ cảnh thực thi)'. Theo em tại sao LLM hiện nay rất giỏi Lớp 1 nhưng lại hay sai Lớp 2?"*

- **Ý đồ của thầy:** Đánh giá khả năng giải thích bản chất vấn đề thay vì chỉ liệt kê triệu chứng.
- **Trả lời mẫu:**
  - LLM được huấn luyện bằng mục tiêu dự đoán token tiếp theo trên kho mã nguồn tĩnh (GitHub, diễn đàn) mà **không chạy trình biên dịch hay profiler trong lúc sinh mã**.
  - Kiến thức **Lớp 1** (vòng lặp Mandelbrot, cú pháp `#pragma omp`, khung hàm `MPI_Init`) xuất hiện dày đặc, giống nhau trên mọi nền tảng nên LLM học thuộc rất tốt.
  - Kiến thức **Lớp 2** phụ thuộc vào **môi trường biên dịch & trạng thái runtime cụ thể** (ví dụ `std::execution::par` trên GCC Linux dùng TBB, trên MSVC Windows lại dùng ConcRT; `final_suspend` gắn với máy trạng thái coroutine ẩn do trình biên dịch sinh ra; kích thước buffer `MPI_Gather` phụ thuộc giá trị $H, P$ lúc chạy). Thiếu vòng phản hồi biên dịch–chạy–đo, LLM rất dễ "ảo giác" ra các giả định hợp lý về mặt chữ nghĩa (như `OPENMP_NUM_THREADS` hay `execution_policy_tag`) nhưng sai với hệ thống thật.

---

### Câu 3.13 `[Hỏi xoáy | Slide 17 — COCOMO]`
> **Thầy hỏi:** *"Nếu mô hình COCOMO được thiết kế cho phần mềm tuần tự và không đo được độ khó của race condition hay treo coroutine, vậy tại sao bài báo vẫn dùng COCOMO? Em có đề xuất thay bằng thước đo nào tốt hơn cho mã HPC không?"*

- **Ý đồ của thầy:** Thử sức tư duy thiết kế tiêu chí đánh giá nghiên cứu.
- **Trả lời mẫu:**
  - Bài báo vẫn dùng COCOMO (qua công cụ `scc`) vì như tác giả giải thích ở Mục VII, **cộng đồng HPC từ thập niên 1990 đến nay vẫn chưa có mô hình chi phí chuẩn riêng cho mã song song**, nên COCOMO tạm được dùng làm thước đo tương đối giữa các biến thể cùng bài toán.
  - Để đánh giá thực tế hơn cho mã HPC do LLM sinh, nên kết hợp thêm:
    1. **Số dòng/số bước sửa tối thiểu (edit distance / patch LOC)** và **phân loại mức độ khó gỡ lỗi** (như Bảng 8 của nhóm: Mức 1 → Mức 5).
    2. **Thời gian gỡ lỗi thực tế của kỹ sư** (human debugging time) kèm số lần biên dịch–chạy lại.
    3. **Điểm chất lượng hiệu năng chuẩn hóa** (ví dụ hiệu suất song song $E_p = S_p / p$ và tỉ lệ đạt được so với mã tham chiếu con người).

---

### Câu 3.14 `[Hỏi xoáy | Slide 13–14]`
> **Thầy hỏi:** *"Trong tất cả các lỗi em trình bày ở Phần 3, lỗi nào theo em là nguy hiểm nhất nếu đưa thẳng mã LLM vào một dự án khoa học thật?"*

- **Ý đồ của thầy:** Xem sinh viên có phân biệt được *fail-fast* (lỗi nổ sớm) với *silent failure* (lỗi im lặng) không.
- **Trả lời mẫu:**
  - Nguy hiểm nhất **không phải** lỗi biên dịch hay segfault (vì các lỗi này nổ ngay lập tức, lập trình viên biết ngay để sửa).
  - Nguy hiểm nhất là **nhóm lỗi im lặng (*silent bugs*)** — chương trình biên dịch sạch, chạy thoát `exit 0` nhưng sai bản chất:
    1. **Bỏ qua `-t` / đặt sai `OPENMP_NUM_THREADS`** (lãng phí hoặc tranh chấp tài nguyên cụm HPC).
    2. **Đặt timer trước `MPI_Gather`** (báo cáo sai hiệu năng nghiên cứu).
    3. **Nhầm định dạng `P4/P5`** (xuất dữ liệu hỏng mà không có cảnh báo nếu không kiểm tra đầu ra).
