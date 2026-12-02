# Ngân hàng câu hỏi phản biện — Phần 4: Hiệu năng & Tổng kết (Slide 18–23)

- **Người trình bày:** Nguyễn Như Bảo (`24001655`)
- **Phạm vi phụ trách:** Slide 18–23 (*Hình 5 mở rộng 1 nút 1–20 lõi, Hình 6 mở rộng phân tán 1–12 nút & Bảng 10 so sánh mã con người, Slide 20–21 thực nghiệm bổ sung Gemini 4 Hydrogen — Hình 7, Hình 8 & Bảng 11, Slide 22–23 Kết luận, 5 khuyến nghị, Bảng 12 & Hướng phát triển*)
- **Người hỗ trợ khi cần chuyền bóng:** Nguyễn Quang Anh *(Phần 2)*
- **Gợi ý đặc biệt:** Phần 4 là **đoạn chốt bài chứa nhiều đồ thị và số liệu hiệu năng nhất**, thầy gần như chắc chắn sẽ hỏi về: (1) cách đọc 2 kiểu đường phẳng ở Hình 5, (2) lý do gãy khúc `2 → 4` nút ở Hình 6, và (3) cách so sánh công bằng trong thực nghiệm mở rộng Gemini 4!

---

## Nhóm A — Câu hỏi về Mở rộng 1 nút & Phân tán (Slide 18–19)

### Câu 4.1 `[Cơ bản | Slide 18 — Hình 5]`
> **Thầy hỏi:** *"Trên Hình 5, có rất nhiều đường nằm phẳng ngang. Làm sao em phân biệt được đường nào phẳng do lỗi code, đường nào phẳng mà thực chất vẫn mở rộng tốt?"*

- **Ý đồ của thầy:** Câu hỏi kinh điển nhất cho Hình 5 — kiểm tra năng lực đọc biểu đồ khoa học!
- **Trả lời mẫu:**
  - Cần nhìn **vị trí đường phẳng so với trục dọc** và **hệ số thang đo** (`×10⁹` ở hình a, d vs `×10⁷` ở hình b, c):
    1. **Đường phẳng nằm CAO** *(như ChatGPT-4, Claude, LLaMA ở Hình 5b `par_algo`; LLaMA ở Hình 5c `coroutine`)*: đây là **LỖI bỏ qua cờ `-t`** — chương trình luôn chiếm trọn 20 lõi kể cả khi yêu cầu `-t 1`, nên thông lượng đứng yên ở mức tối đa.
    2. **Đường phẳng nằm SÁT ĐÁY (trục `0`)** *(như ChatGPT-5, Claude, Human ở Hình 5a `async` và Hình 5d `OpenMP`)*: **KHÔNG phải lỗi** — các chương trình này thực tế vẫn tăng tốc đều khi tăng số lõi, nhưng thông lượng ở mức `~10⁷ px/s` bị nén bẹp sát đáy khi vẽ chung thang tuyến tính `×10⁹` với đường vọt lên `~6×10⁹`.

---

### Câu 4.2 `[Hiểu sâu | Slide 18 — Hình 5]`
> **Thầy hỏi:** *"Tại sao ở Hình 5a (Async) và Hình 5d (OpenMP), thông lượng của một đường (ChatGPT-4/5) lại lên tới `~6×10⁹ px/s`, cao gấp hàng trăm lần `Human [5]` (~`10⁷ px/s`)? Có thật LLM viết code nhanh gấp trăm lần tác giả sách không?"*

- **Ý đồ của thầy:** Câu hỏi cực sâu về **tính công bằng trong benchmark**!
- **Trả lời mẫu:**
  - **Không hẳn do thuật toán song song vượt trội 100 lần**, mà chủ yếu do **hai yếu tố từ prompt mở và tối ưu toán học**:
    1. **Prompt P1/P2 không cố định tọa độ mặt phẳng phức hay $I_{\max}$ mặc định** (và tác giả phải đổi kích thước ảnh để đo mở rộng). Nếu một phiên bản dùng khung nhìn rộng hơn (nhiều điểm nền thoát sau 1–3 vòng), hoặc dùng ít vòng lặp/kiểu `float` thay vì `double`, thì số `pixel updates/s` sẽ tăng vọt hàng chục lần.
    2. **Tối ưu cắt tỉa toán học (*cardioid / period-2 bulb check*)** hoặc tối ưu vòng lặp bên trong (unrolling/SIMD): chỉ cần thêm vài dòng kiểm tra điểm nằm trong vùng tim chính và bóng chu kỳ 2 là bỏ qua toàn bộ 1000 vòng lặp ở vùng nặng nhất — như thực nghiệm của chính nhóm trên `par_algo.cpp` của Gemini 4 cũng cho thấy tốc độ vọt gấp ~7–13 lần chỉ nhờ thêm cắt tỉa hình tim!
  - Vì vậy muốn so sánh công bằng tuyệt đối tốc độ tuyệt đối giữa các mô hình, cần khóa cứng tham số toán học và chỉ dùng thông lượng trong từng đường để đánh giá **khả năng mở rộng (scaling)**.

---

### Câu 4.3 `[Hiểu sâu | Slide 18 — Hình 5d]`
> **Thầy hỏi:** *"Slide 18 em có ghi chú nhỏ về lỗi nhãn Hình 5d. Cụ thể mâu thuẫn đó là gì?"*

- **Ý đồ của thầy:** Kiểm tra độ nắm chắc chi tiết phản biện bài báo gốc.
- **Trả lời mẫu:**
  - Trong văn bản **Mục VIII.A** của bài báo gốc (`LLM.pdf`), tác giả khẳng định: *"For OpenMP, ChatGPT 5 generated a code outperforming all other LLM generated codes and the human code."*
  - Nhưng khi soi kỹ **Hình 6d gốc** (Hình 5d trong báo cáo), đường tăng cao nhất tới `6×10⁹` lại mang **ký hiệu ô vuông (`■`) của ChatGPT-4**, trong khi tam giác (`▲`) của ChatGPT-5 nằm sát đáy! Khả năng rất cao tác giả bị nhầm nhãn legend giữa ChatGPT-4 và ChatGPT-5 khi vẽ đồ thị. Nhóm nêu rõ phát hiện này để người đọc lưu ý khi trích dẫn.

---

### Câu 4.4 `[Cơ bản | Slide 19 — Hình 6 MPI+OpenMP]`
> **Thầy hỏi:** *"Tại sao Hình 6 lại vẽ cả hai trục theo thang logarit cơ số 2 ($\log_2$)? Trên thang log-log này, mở rộng tuyến tính lý tưởng trông như thế nào?"*

- **Ý đồ của thầy:** Kiểm tra kiến thức đọc đồ thị scaling HPC.
- **Trả lời mẫu:**
  - Trục ngang là số nút tăng theo cấp số nhân `1, 2, 4, 8, 12`, trục dọc là thông lượng từ $2^{19}$ đến $2^{23}$ `px/s`.
  - Dùng **thang log₂–log₂** giúp biến quan hệ mở rộng tuyến tính $T(P) \propto P$ thành **một đường thẳng có hệ số góc bằng `1`** (mỗi khi nhân đôi số nút thì thông lượng cũng nhân đôi, tức nhích lên đúng 1 bậc $2^k \to 2^{k+1}$).
  - Nhìn vào Hình 6 thấy ngay đường màu xanh dương của **`Human [5]`** là đường thẳng dốc đều đẹp nhất, còn 4 đường LLM đều bị gãy khúc nằm ngang ở đoạn `2 → 4` nút.

---

### Câu 4.5 `[Hiểu sâu | Slide 19 — Hình 6]`
> **Thầy hỏi:** *"Em giải thích rất hay hiện tượng cả 4 LLM bị chững ở bước `2 → 4` nút do tính đối xứng của Mandelbrot. Vậy tại sao sang bước `4 → 8` và `8 → 12` nút, cả 4 LLM lại tăng tốc trở lại?"*

- **Ý đồ của thầy:** Câu hỏi nối tiếp cực kỳ thông minh! Nếu chỉ học thuộc lý do `2 → 4` mà không hiểu bản chất thì sẽ bị đứng hình ở câu này!
- **Trả lời mẫu:**
  - Hãy hình dung phân bố vùng ruột đen (tải nặng) nằm tập trung ở khoảng **50% chiều cao giữa** của ảnh (đối xứng qua trục thực $y = 0$):
    - Với **2 nút**: mỗi nút nhận 1 nửa (trên/dưới) → mỗi nút gánh đúng **1/2 ruột đen** (cân bằng hoàn hảo, Speedup ≈ `2×`).
    - Với **4 nút**: chia tĩnh 4 dải liên tiếp → **2 dải giữa ôm gần trọn 100% ruột đen** (mỗi nút giữa vẫn phải gánh gần **1/2 ruột đen**, gần như KHÔNG giảm tải so với lúc chạy 2 nút!), còn 2 nút rìa gần như ngồi chơi chờ `MPI_Gather` → **Speedup chững hẳn lại!**
    - Khi tăng lên **8 nút** (và **12 nút**): vùng ruột đen ở giữa giờ được **chẻ tiếp cho 4 nút (rồi 6 nút) cùng chia nhau**, nên tải trên nút nặng nhất thực sự giảm xuống một nửa (từ ~1/2 xuống ~1/4 rồi ~1/6 ruột đen) → hiệu năng **bật tăng trở lại**, dù vẫn thấp hơn `Human [5]` vì các nút rìa vẫn luôn rảnh sớm.

---

### Câu 4.6 `[Hiểu sâu | Slide 19 — Bảng 10]`
> **Thầy hỏi:** *"Baseline `Human [5]` lấy từ sách giáo khoa *Parallel C++* (Diehl et al., 2024) — mã sách thường viết cho dễ hiểu chứ chưa tối ưu sâu (như SIMD tay, cache blocking). So sánh LLM với mã sách giáo khoa như vậy có công bằng không?"*

- **Ý đồ của thầy:** Kiểm tra tính khách quan khoa học khi chọn baseline.
- **Trả lời mẫu:**
  - Tác giả chọn mã sách giáo khoa một cách **có chủ đích và công khai thừa nhận** đây là mã chuẩn mực, có tối ưu cơ bản nhưng *không tối ưu cực đoan* (*"optimized, but not highly optimized"*).
  - Việc này giúp tạo mốc so sánh **tương đương một kỹ sư C++ HPC có kinh nghiệm viết sạch sẽ**, rất công bằng cho LLM vì prompt cũng không yêu cầu tối ưu assembly/intrinsics.
  - Kết quả càng đáng suy ngẫm: ngay cả với mốc "mã sách giáo khoa" đó, LLM vẫn **thua rõ rệt ở C++17 `par_algo`, C++20 `coroutine` và đặc biệt là `MPI+OpenMP`**. Nếu so với mã chuyên gia tối ưu cao độ thì khoảng cách sẽ còn xa hơn nữa.

---

## Nhóm B — Câu hỏi xoáy vào Thực nghiệm bổ sung Gemini 4 (Slide 20–21 & `test/`)

### Câu 4.7 `[Cơ bản | Slide 20 — Bảng 11]`
> **Thầy hỏi:** *"Tại sao nhóm em lại làm thêm thực nghiệm với Gemini 4 Hydrogen, và tại sao không ghép thẳng cột Gemini 4 vào Bảng 6 cùng ChatGPT-5, Claude, LLaMA của bài báo gốc?"*

- **Ý đồ của thầy:** Kiểm tra tính liêm chính khoa học trong so sánh thực nghiệm.
- **Trả lời mẫu:**
  - **Lý do làm thêm:** Bài báo gốc đánh giá các mô hình cuối 2025 / đầu 2026 và chính tác giả ở Mục IX.A (Outlook) đã đề xuất hướng tiếp theo là kiểm chứng thêm dòng **Google Gemini**. Nhóm chạy thử để kiểm tra xem thế hệ LLM mới nhất đã vượt qua được 3 điểm nghẽn cố hữu (TBB, coroutine, MPI) hay chưa.
  - **Lý do TUYỆT ĐỐI không gộp bảng:** Khác hoàn toàn về **phần cứng và trình biên dịch** — bài gốc chạy trên cụm Linux `rostam` (Xeon Gold 6148 20 lõi/nút, GCC 11.5, OpenMPI 5.0.7), còn nhóm chạy trên máy cục bộ Windows (12 luồng logic, MinGW-W64 GCC). Gộp chung hai môi trường vào một bảng sẽ vi phạm nguyên tắc công bằng thực nghiệm, nên nhóm tách thành một tiểu mục đối chứng độc lập kèm mốc tham chiếu cục bộ `mandel_omp.cpp`.

---

### Câu 4.8 `[Hiểu sâu | Slide 21 — Hình 8a]`
> **Thầy hỏi:** *"Nhìn Hình 8a, tại sao `mandel_omp.cpp` của nhóm đạt `5,36×10⁷ px/s`, cao gần gấp 3 lần `async.cpp` (`1,75×10⁷`) của Gemini 4, dù Speedup cả hai đều khoảng `10,5×`? Có phải code Gemini 4 viết chậm hơn?"*

- **Ý đồ của thầy:** Câu kiểm tra khả năng phát hiện biến nhiễu ẩn (*confounding variable*) trong đo đạc!
- **Trả lời mẫu:**
  - **Không phải code Gemini 4 kém hơn**, mà do **prompt P1/P2 không khóa khung tọa độ mặt phẳng phức**, nên mỗi chương trình tự chọn mức "phóng to" khác nhau vào tập Mandelbrot:
    - `mandel_omp.cpp` quét khung $[-2, 2] \times [-2, 2]$ → diện tích mặt phẳng phức là **`16,0`** (rất nhiều khoảng trống nền thoát sớm sau 1–3 vòng).
    - `openmp.cpp` (Gemini 4) quét diện tích **`9,0`** (hẹp hơn `1,78×`).
    - `async.cpp` / `coroutine.cpp` (Gemini 4) phóng sát vào vùng chính với diện tích chỉ **`5,06`** (hẹp hơn **`3,16×`**, tỉ lệ điểm rơi vào ruột 1000 vòng cao hơn gấp nhiều lần!).
  - Khi quy đổi theo diện tích khung nhìn phức (hoặc số vòng lặp thực tế mỗi pixel), hiệu năng tính thuần của Gemini 4 **tương đương mốc con người**, và Speedup ở 12 luồng đạt tới **`10,5×–11,23×`** (rất tốt!).

---

### Câu 4.9 `[Hiểu sâu | Slide 20–21 & kết quả TBB mới ở test/]`
> **Thầy hỏi:** *"Ở biến thể `par_algo.cpp` của Gemini 4, tại sao tốc độ lại vọt lên nhanh gấp 7–13 lần các biến thể khác (đạt tới ~29M px/s trên 1 luồng và >240M px/s trên 12 luồng khi cài thêm TBB)?"*

- **Ý đồ của thầy:** Xem có thực sự đọc code `par_algo.cpp` do Gemini sinh ra không!
- **Trả lời mẫu:**
  - Do Gemini 4 đã **tự động thêm phép cắt tỉa hình học Mandelbrot** ngay đầu hàm tính pixel:
    1. Kiểm tra **bóng chu kỳ 2 (*period-2 bulb*)**: $(x+1)^2 + y^2 < \frac{1}{16}$.
    2. Kiểm tra **hình tim chính (*main cardioid*)**: $q(q + x - 0{,}25) \le 0{,}25 y^2$ với $q = (x - 0{,}25)^2 + y^2$.
  - Mọi điểm nằm trong 2 miền lớn nhất này được kết luận ngay là thuộc tập (`return 1`) **mà không cần chạy 1000 vòng lặp**! Nhờ loại bỏ phần lớn công việc nặng nhất ở ruột tập, thông lượng tăng vọt hàng chục lần — đồng thời cũng là minh chứng rất hay rằng khi so sánh mô hình song song cần giữ **cùng kernel tính toán** nếu muốn so thuần túy cơ chế song song hóa.

---

### Câu 4.10 `[Hiểu sâu | Slide 20 — Gemini 4 Coroutine & MPI]`
> **Thầy hỏi:** *"Cụ thể Gemini 4 đã dùng kỹ thuật gì để khắc phục lỗi treo coroutine của Claude và lỗi chững `2 → 4` nút MPI của cả 4 LLM cũ?"*

- **Ý đồ của thầy:** Kiểm tra hiểu sâu chi tiết kỹ thuật trong code mới của Gemini 4.
- **Trả lời mẫu:**
  - **Với C++20 Coroutines (`coroutine.cpp`):** Gemini 4 không dùng vòng lặp thăm dò `while (!done())` nguy hiểm như Claude mà tự xây `ThreadPool` bằng `std::jthread` (tự động join an toàn), kết hợp điểm treo `co_await` để đưa coroutine vào hàng đợi luồng công nhân và đồng bộ hoàn thành bằng **`std::latch`** (một tiện ích đồng bộ mới của chính C++20) → triệt tiêu hoàn toàn cả lỗi treo lẫn double-free.
  - **Với MPI+OpenMP (`mpi_omp.cpp`):** Gemini 4 khởi tạo `MPI_Init_thread(..., MPI_THREAD_FUNNELED)`, chia hàng theo kiểu **block-cyclic (`p % world_size`)** theo tham số `-p` (tránh tình trạng nút giữa ôm trọn ruột đen khi `P = 4`), dùng **`MPI_Gatherv`** xử lý mọi kích thước không chia hết, và đặt `MPI_Barrier` + `MPI_Wtime()` **sau** khi gom dữ liệu xong, trước khi ghi đĩa.

---

## Nhóm C — Câu hỏi tổng kết, Khuyến nghị & Hướng mở rộng (Slide 22–23)

### Câu 4.11 `[Hiểu sâu | Slide 22 — Hướng phát triển]`
> **Thầy hỏi:** *"Giả sử nhóm mở rộng đánh giá LLM sang các bài toán HPC phức tạp hơn như Stencil 2D (truyền nhiệt), FFT song song hay Phần tử hữu hạn (FEM). Theo em LLM sẽ phát sinh thêm những nhóm lỗi mới nào chưa từng xuất hiện ở Mandelbrot?"*

- **Ý đồ của thầy:** Đánh giá tầm nhìn môn Tính toán song song vượt ra ngoài bài toán Mandelbrot.
- **Trả lời mẫu:**
  - Ở Mandelbrot các điểm ảnh độc lập nên chưa đụng tới phụ thuộc dữ liệu; sang Stencil/FFT/FEM sẽ phát sinh ít nhất **4 nhóm lỗi cực khó với LLM**:
    1. **Deadlock truyền thông MPI:** khi trao đổi vùng biên (*halo exchange*) giữa các nút láng giềng bằng `MPI_Send`/`MPI_Recv` đồng bộ sai thứ tự (cần `MPI_Sendrecv` hoặc non-blocking `MPI_Isend`/`MPI_Irecv` + `MPI_Waitall`).
    2. **Data race & sai đồng bộ OpenMP:** thiếu `reduction`, thiếu `barrier` giữa các bước thời gian (*time step*) hoặc ghi đè mảng cũ/mới trong cùng một bước lặp Stencil.
    3. **Sai cục bộ bộ nhớ đệm (*cache locality / false sharing / NUMA*):** duyệt sai thứ tự hàng–cột trên mảng 2D/3D làm sụt băng thông bộ nhớ, hiệu năng kém xa mã chuyên gia dù không hề crash.
    4. **Sai số hội tụ số học & điều kiện biên:** sai chỉ số ô biên (*ghost cells*) làm nghiệm vật lý phân kỳ hoặc sai lệch âm thầm.

---

### Câu 4.12 `[Hỏi xoáy | Slide 22 — 5 Khuyến nghị]`
> **Thầy hỏi:** *"Dựa trên kết quả nghiên cứu này, nếu em là trưởng nhóm một dự án HPC thực tế, em có cho phép lập trình viên dùng LLM sinh mã C++/MPI không? Nếu có thì quy trình kiểm soát tối thiểu gồm mấy bước?"*

- **Ý đồ của thầy:** Kiểm tra khả năng đúc kết kiến thức thành quy trình kỹ thuật thực tế.
- **Trả lời mẫu:**
  - **Có — nhưng chỉ ở vai trò sinh bản nháp có kiểm soát**, tuyệt đối không đưa thẳng vào chạy sản xuất.
  - Quy trình **4 cổng bắt buộc** (từ Bảng 12 của báo cáo):
    1. **Ràng buộc prompt đầy đủ:** ghi rõ chuẩn C++, backend (`TBB`/`OpenMP`), độ phân giải/tham số, cờ `-t`/`-p` và phạm vi đo thời gian (loại trừ I/O, bao gồm MPI gather).
    2. **Biên dịch chặt & phân tích tĩnh:** bật `-Wall -Wextra` (và `-fsanitize=address,undefined` hoặc ThreadSanitizer khi test nhỏ) để bắt sớm tràn mảng, double-free, data race.
    3. **Kiểm chứng tính đúng đầu ra:** kiểm tra cả định dạng (header/kích thước file) lẫn giá trị số/hình ảnh so với bản tuần tự chuẩn.
    4. **Bắt buộc chạy phép thử mở rộng nhỏ (`t = 1, 2, 4, 8`) trước khi đẩy lên cụm lớn:** để chắc chắn chương trình thực sự tôn trọng `-t` (có thể kiểm tra thêm `effective cores = CPU time / wall time`), không bị lỗi phẳng ẩn.

---

### Câu 4.13 `[Hỏi xoáy | Slide 22]`
> **Thầy hỏi:** *"Nếu dùng mô hình kiểu 'Agentic Coding' (LLM tự viết code → tự gọi g++ biên dịch → đọc lỗi → tự chạy test và sửa lặp lại nhiều vòng) thì có giải quyết được hết các điểm yếu em nêu trong bài không?"*

- **Ý đồ của thầy:** Câu hỏi rất thời sự năm 2026 (gắn với các tài liệu mới `[9]–[11]` trong báo cáo)!
- **Trả lời mẫu:**
  - **Giải quyết rất tốt nhóm lỗi nổ ngay (*fail-fast*):** lỗi cú pháp, thiếu `promise_type::return_void()`, segfault hay lỗi `MPI_Gather` đều có thể được agent tự phát hiện và vá chỉ sau 1–3 vòng lặp biên dịch–chạy.
  - **Nhưng vẫn CHƯA tự động giải quyết được nhóm lỗi im lặng (*silent bugs*)** nếu con người không cung cấp **bộ kiểm thử đúng đắn (test oracle)** ngay từ đầu: ví dụ nếu test không đo speedup trên nhiều mức `-t`, agent sẽ không biết mình đặt sai `OPENMP_NUM_THREADS`; nếu test không kiểm tra nội dung ảnh, agent sẽ không biết ảnh P4 bị đen thui; và nếu test không duyệt code đo thời gian, agent cũng không phát hiện timer đặt trước `MPI_Gather`.
  - Vì vậy vai trò của **kỹ sư HPC** dịch chuyển từ *gõ từng dòng boilerplate* sang **thiết kế đặc tả, viết bộ kiểm thử scaling/đúng đắn và kiểm duyệt kiến trúc song song**.
