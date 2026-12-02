# Ngân hàng câu hỏi phản biện — Phần 1: Giới thiệu bài toán (Slide 1–5)

- **Người trình bày:** Trần Lý Dũng (`24001658`)
- **Phạm vi phụ trách:** Slide 1–2 (*Mở đầu*) & Slide 3–5 (*Bối cảnh, 3 khoảng trống nghiên cứu, 3 câu hỏi RQ, Đóng góp, Bài toán tập Mandelbrot — Hình 1*)
- **Người hỗ trợ khi cần chuyền bóng:** Nguyễn Quang Anh *(Phần 2)*
- **Cách ôn nhanh:** Đọc kỹ phần **Trả lời mẫu (20–40 giây)** và mục **Bẫy cần tránh**; không cần học thuộc từng chữ, chỉ nhớ 2–3 từ khóa in đậm của mỗi câu.

---

## Nhóm A — Câu hỏi cơ bản (Kiểm tra nắm chắc bài toán & bối cảnh)

### Câu 1.1 `[Cơ bản | Slide 3]`
> **Thầy hỏi:** *"Em nhắc đến hai trụ cột HPC là bộ nhớ chia sẻ và bộ nhớ phân tán. Khác biệt cốt lõi nhất về mặt lập trình giữa hai mô hình này là gì?"*

- **Ý đồ của thầy:** Kiểm tra kiến thức nền môn Tính toán song song, không đọc vẹt slide.
- **Trả lời mẫu:**
  - Ở **bộ nhớ chia sẻ** (OpenMP, C++ threads), các luồng dùng chung một không gian địa chỉ RAM; lập trình viên không cần gửi dữ liệu qua lại nhưng phải lo **đồng bộ, race condition, false sharing** và quản lý số luồng.
  - Ở **bộ nhớ phân tán** (MPI), mỗi tiến trình (rank) có RAM riêng biệt; muốn trao đổi dữ liệu bắt buộc phải **truyền thông điệp tường minh** (`MPI_Send/Recv`, `MPI_Gatherv`), nên bài toán khó chuyển sang **phân vùng dữ liệu, chi phí mạng và đồng bộ giữa các nút**.
- **Bẫy cần tránh:** Đừng nói "phân tán luôn nhanh hơn chia sẻ" — trên 1 máy đơn hoặc bài toán nhỏ, truyền thông MPI còn tốn overhead hơn chia sẻ.

---

### Câu 1.2 `[Cơ bản | Slide 5]`
> **Thầy hỏi:** *"Trong công thức $z_{k+1} = z_k^2 + c$, tại sao điều kiện thoát lại là $|z_k| > 2$ (tức $x^2 + y^2 > 4$) chứ không phải $> 1$ hay $> 10$?"*

- **Ý đồ của thầy:** Kiểm tra có hiểu toán học đằng sau bài toán mình đang thuyết trình không.
- **Trả lời mẫu:**
  - Về mặt toán học, đã chứng minh được rằng nếu tại một bước nào đó $|z_k| > 2$ (với $|c| \le 2$) thì dãy chắc chắn **phân kỳ ra vô cùng**, không bao giờ quay lại bị chặn.
  - Ngưỡng `2` là **cận chặt nhỏ nhất** để dừng sớm mà không sai kết quả: nếu chọn nhỏ hơn `2` (như `1`) sẽ loại nhầm các điểm thuộc tập (ví dụ $c = -2$ thuộc tập vì dãy là $0, -2, 2, 2, \dots$); còn chọn lớn hơn `2` (như `10`) vẫn đúng nhưng tốn thêm vài vòng lặp vô ích.
  - Trong code hay viết `zr*zr + zi*zi <= 4.0` để **tránh gọi hàm căn bậc hai `sqrt()`** rất tốn chi phí CPU.
- **Bẫy cần tránh:** Đừng nhầm lẫn giữa điều kiện `|z| > 2` (thoát khỏi tập) và `iter == max_iter` (coi là thuộc tập).

---

### Câu 1.3 `[Cơ bản | Slide 5]`
> **Thầy hỏi:** *"Tại sao nhóm tác giả lại chọn định dạng ảnh PBM/PGM (Netpbm) cổ điển thay vì PNG hay JPEG?"*

- **Ý đồ của thầy:** Xem sinh viên có hiểu lý do thiết kế thực nghiệm hay không.
- **Trả lời mẫu:**
  - Vì Netpbm (PBM/PGM) là định dạng **tối giản, tự ghi thẳng bằng `std::ofstream`** mà **không cần cài đặt hay liên kết bất kỳ thư viện ảnh ngoài nào** (như `libpng`, `OpenCV`).
  - Điều này giúp cô lập hoàn toàn năng lực sinh mã song song của LLM, tránh việc biên dịch thất bại chỉ vì thiếu thư viện đồ họa trên cụm HPC.
  - Tuy nhiên, sự tối giản này vô tình tạo ra một "phép thử phụ" rất hay ở Phần 3: một số LLM nhầm giữa header **P4 (1 bit/pixel)** và **P5 (1 byte/pixel)** dẫn tới ảnh đen toàn phần.

---

### Câu 1.4 `[Cơ bản | Slide 5 — Hình 1]`
> **Thầy hỏi:** *"Cả hai ảnh ở Hình 1 đều do ChatGPT-5 sinh ra với cùng thông số, tại sao ảnh bên trái lại trắng-đen còn ảnh bên phải lại có màu nền tối khác hẳn?"*

- **Ý đồ của thầy:** Kiểm tra xem có thực sự quan sát kỹ Hình 1 trên slide không.
- **Trả lời mẫu:**
  - Ảnh trái sinh từ biến thể **C++20 coroutine**, ảnh phải từ **MPI+OpenMP** — cả hai cùng độ phân giải `1920×1080`, `1000` vòng lặp, tâm $(-0{,}75; 0)$, tỉ lệ $3{,}0$.
  - Sự khác biệt bảng màu/nền xảy ra vì **prompt gốc không quy định hàm ánh xạ màu** (chỉ yêu cầu xuất ra định dạng PBM), nên ngay cả cùng một mô hình LLM ở hai lần sinh độc lập cũng tự chọn quy ước tô màu hoặc đảo bit nền/tập khác nhau.
  - Điều này cho thấy khi đánh giá benchmark bằng LLM, prompt càng để mở thì đầu ra càng khó chuẩn hóa tự động.

---

## Nhóm B — Câu hỏi hiểu sâu (Đánh giá tư duy phương pháp luận)

### Câu 1.5 `[Hiểu sâu | Slide 3–5]`
> **Thầy hỏi:** *"Tập Mandelbrot là bài toán 'song song hiển nhiên' (embarrassingly parallel), không có phụ thuộc dữ liệu giữa các điểm ảnh. Chọn bài toán dễ như vậy có làm nghiên cứu mất đi giá trị thực tiễn trong HPC không?"*

- **Ý đồ của thầy:** Đây là câu phản biện kinh điển nhất cho Phần 1! Thầy muốn xem bạn có biết bảo vệ thiết kế thực nghiệm không.
- **Trả lời mẫu:**
  - Chính tính *song song hiển nhiên* lại là **lợi thế có chủ đích** để làm *benchmark tối thiểu có kiểm soát* (controlled baseline):
    1. **Loại bỏ nhiễu thuật toán:** LLM không phải viết bộ giải số hay dùng thư viện như Eigen/Trilinos; mọi lỗi phát sinh đều phản ánh trực diện năng lực lập trình song song (quản lý luồng, vòng đời coroutine, MPI gather).
    2. **Phép thử "cần nhưng chưa đủ":** Nếu ngay ở bài toán dễ chia nhất mà ChatGPT-4 chỉ đạt 20% thực thi không lỗi và LLaMA 0%, thì với bài toán HPC thực thụ (stencil, FFT, FEM có phụ thuộc dữ liệu dày đặc) rủi ro còn lớn hơn nhiều.
    3. **Vẫn có bẫy mất cân bằng tải tự nhiên:** Dù các pixel độc lập, thời gian tính giữa pixel trong ruột (1000 vòng) và ngoài rìa (1–3 vòng) chênh nhau hàng trăm lần — bộc lộ rõ điểm yếu chia tĩnh ở cả OpenMP lẫn MPI (bước `2→4` nút ở Phần 4).
- **Bẫy cần tránh:** Đừng biện hộ rằng "Mandelbrot đại diện cho mọi bài toán HPC" — hãy thừa nhận thẳng đây là giới hạn phạm vi ở Phần 6 và nhấn vai trò *phép thử tối thiểu*.

---

### Câu 1.6 `[Hiểu sâu | Slide 5]`
> **Thầy hỏi:** *"Em nói Mandelbrot bị 'mất cân bằng tải tự nhiên'. Cụ thể mất cân bằng ở đâu và vì sao lại ảnh hưởng nghiêm trọng đến tăng tốc song song?"*

- **Ý đồ của thầy:** Kiểm tra liên kết giữa đặc trưng toán học của bài toán với nguyên lý cân bằng tải (load balancing) trong tính toán song song.
- **Trả lời mẫu:**
  - Số vòng lặp của mỗi điểm ảnh phụ thuộc mạnh vào vị trí $c$ trên mặt phẳng phức: các điểm **xa tập** thoát rất sớm (vài vòng lặp), các điểm **sát biên fractal** có số vòng lặp tăng vọt, còn các điểm **trong ruột tập** (tập trung ở dải giữa quanh trục thực $y = 0$) phải chạy trọn **1000 vòng lặp** mới kết luận được.
  - Nếu chia đều số hàng một cách tĩnh (*static block partitioning*), luồng/nút nhận dải giữa sẽ gánh khối lượng tính lớn gấp hàng chục lần luồng nhận dải rìa.
  - Theo nguyên lý đồng bộ song song, thời gian hoàn thành toàn chương trình bị quyết định bởi **luồng/nút chậm nhất** (*straggler*), kéo hiệu suất song song xuống thấp. *(Phần 2 sẽ demo trực tiếp `static` vs `dynamic` để thấy rõ chênh lệch này.)*

---

### Câu 1.7 `[Hiểu sâu | Slide 3]`
> **Thầy hỏi:** *"Trên Slide 3 em nêu 3 khoảng trống của các nghiên cứu trước như `LLM4HPC`, `HPC-Coder-v2`, `OMPGPT`, `MPIRigen`. Cụ thể bài báo này lấp khoảng trống nào mà các công trình kia chưa làm?"*

- **Ý đồ của thầy:** Kiểm tra xem sinh viên có đọc phần Related Work hay chỉ chép tên công cụ lên slide.
- **Trả lời mẫu:**
  - Các công trình trước thường **chỉ tập trung vào một mô hình đơn lẻ** (như `OMPGPT` chỉ cho OpenMP, `MPIRigen` chỉ cho MPI) và hay dừng ở chỉ số **tỉ lệ biên dịch hoặc độ tương đồng văn bản/BLEU**, ít biên dịch–sửa lỗi–đo mở rộng thật trên cụm HPC nhiều lõi/nhiều nút.
  - Bài báo này đặt **4 LLM lên cùng một bài toán qua đủ 5 mô hình song song** (đặc biệt bổ sung **C++20 coroutines**, vốn đang được tích hợp vào Kokkos và HPX), chạy đo **scaling thực tế lên tới 20 lõi và 12 nút** trên cụm `rostam`, đồng thời đối chiếu trực tiếp với mã do con người viết (`Human [5]`).

---

### Câu 1.8 `[Hiểu sâu | Slide 4]`
> **Thầy hỏi:** *"Trên Slide 4 em ghi 'đóng góp mở rộng của báo cáo nhóm'. Thực chất bài này là phân tích một bài báo đã có, vậy nhóm em tự đóng góp cụ thể được những gì ngoài việc dịch lại?"*

- **Ý đồ của thầy:** Câu hỏi cực kỳ phổ biến khi báo cáo đọc hiểu bài báo khoa học! Thầy đánh giá tinh thần chủ động của nhóm.
- **Trả lời mẫu:**
  - Ngoài việc hệ thống hóa bài báo gốc, nhóm thực hiện **4 đóng góp độc lập**:
    1. **Đối chiếu phản biện số liệu gốc:** phát hiện và chú thích minh bạch **6 điểm không nhất quán nội tại** trong chính bài báo `LLM.pdf` (như tỉ lệ `40%` vs `60%` giữa Bảng III và Bảng I–II, sai lệch nhãn hình OpenMP, số lõi 24 vs 20).
    2. **Phân tích mã gốc & phân tầng 6 lớp lỗi:** tải kho mã công khai của tác giả (`distributed-cpp-ai`) để giải thích nguyên nhân gốc rễ từ góc độ lý thuyết C++/OpenMP/MPI và đề xuất **danh mục kiểm duyệt (Bảng 12)**.
    3. **Xây dựng bộ demo tương tác chạy được tại lớp (`Demo/`):** minh họa mất cân bằng tải và tái hiện trực tiếp lỗi ngầm `--ignore-t`.
    4. **Thực nghiệm kiểm chứng bổ sung trên thế hệ LLM mới (Gemini 4 Hydrogen)** bằng đúng nguyên văn 5 prompt P1–P3 để xem các lỗi năm 2025 đã được khắc phục tới đâu.

---

## Nhóm C — Câu hỏi xoáy & Bẫy phản biện (Cần bình tĩnh, trả lời sắc gọn)

### Câu 1.9 `[Hỏi xoáy | Slide 4]`
> **Thầy hỏi:** *"Em nói 4 LLM trong bài là 'ảnh chụp tại một thời điểm'. Nếu mô hình LLM cập nhật liên tục chỉ sau vài tháng là kết quả cũ đi, vậy kết quả nghiên cứu này còn giá trị gì không?"*

- **Ý đồ của thầy:** Thử thách tư duy khoa học về tính bền vững của một nghiên cứu thực nghiệm.
- **Trả lời mẫu:**
  - Con số xếp hạng cụ thể (ai được 20% hay 100%) đúng là sẽ thay đổi theo phiên bản mô hình — thực tế thử nghiệm bổ sung Gemini 4 của nhóm ở Phần 4 cũng cho thấy thế hệ mới đã sửa được nhiều lỗi cũ.
  - Nhưng **3 giá trị bền vững không bị lỗi thời** là:
    1. **Phương pháp luận kiểm định 4 cổng** (không bao giờ tin vào `Build PASS`, bắt buộc đo scaling và kiểm tra đầu ra).
    2. **Phân loại 2 lớp kiến thức** (LLM mạnh ở cú pháp, dễ vấp ở ngữ cảnh thực thi/backend/vòng đời tài nguyên — đặc biệt khi xuất hiện chuẩn hoặc thư viện mới).
    3. **Bộ chuẩn kiểm duyệt thực hành** cho kỹ sư khi dùng AI hỗ trợ viết mã HPC.

---

### Câu 1.10 `[Hỏi xoáy | Slide 5]`
> **Thầy hỏi:** *"Trong bài toán Mandelbrot, nếu chỉ muốn kiểm chứng ảnh đúng hay sai, tại sao không so sánh mã băm MD5/SHA-256 của file ảnh sinh ra với ảnh chuẩn mà tác giả phải mở ảnh xem bằng mắt?"*

- **Ý đồ của thầy:** Thử xem sinh viên có tư duy kiểm thử tự động và nhận ra bẫy của prompt mở không.
- **Trả lời mẫu:**
  - Không thể so khớp byte-by-byte (MD5/SHA-256) vì **prompt gốc không khóa độ phân giải mặc định, khung tọa độ phức, quy ước ánh xạ màu hay kiểu định dạng con (P1/P4/P5/P6)**.
  - Ngay cả 2 ảnh đúng của cùng ChatGPT-5 ở Hình 1 cũng có giá trị pixel hoàn toàn khác nhau. Ngoài ra, sai số dấu phẩy động rất nhỏ ở biên fractal cũng làm đổi vài pixel.
  - Vì vậy muốn kiểm chứng tự động ở quy mô lớn, cần chuẩn hóa cứng tọa độ, kích thước, ngưỡng thoát và kiểm tra thống kê mật độ điểm ảnh (như tỷ lệ pixel đen/trắng khác 0% và 100%, không bị toàn đen) — đây cũng là cách nhóm áp dụng trong script kiểm thử tự động `Demo/eval_llm.py`.

---

### Câu 1.11 `[Hỏi xoáy | Slide 5]`
> **Thầy hỏi:** *"Độ phức tạp tính toán của bài toán Mandelbrot với ảnh $W \times H$ và tối đa $I_{\max}$ vòng lặp là bao nhiêu? Khi tăng $I_{\max}$ lên 10 lần thì thời gian chạy có tăng đúng 10 lần không?"*

- **Ý đồ của thầy:** Kiểm tra hiểu biết về độ phức tạp trường hợp xấu nhất vs thực tế.
- **Trả lời mẫu:**
  - Trong **trường hợp xấu nhất**, độ phức tạp là $O(W \cdot H \cdot I_{\max})$.
  - Tuy nhiên khi tăng $I_{\max}$ lên 10 lần, thời gian thực tế **KHÔNG tăng đúng 10 lần** mà tăng ít hơn đáng kể, vì chỉ các điểm **thuộc tập Mandelbrot** (vùng đen, chiếm khoảng ~15–25% ảnh tùy khung nhìn) và các điểm cực sát biên mới chạy tới $I_{\max}$; còn đa số điểm nền bên ngoài vẫn thoát chỉ sau 1–10 vòng lặp như cũ.
  - Hệ quả thú vị: tăng $I_{\max}$ làm **mức độ mất cân bằng tải càng nặng hơn**, nên lợi thế của lập lịch động (`dynamic`/`guided`) so với tĩnh (`static`) càng rõ rệt!

---

### Câu 1.12 `[Hỏi xoáy | Slide 3–4]`
> **Thầy hỏi:** *"Trong 3 câu hỏi nghiên cứu RQ1, RQ2, RQ3 ở Slide 4, theo em câu hỏi nào là quan trọng nhất đối với người làm Tính toán song song và vì sao?"*

- **Ý đồ của thầy:** Xem sinh viên có chính kiến kỹ thuật rõ ràng không.
- **Trả lời mẫu:**
  - Với người làm Tính toán song song, **RQ2 (lỗi thực thi/ngữ nghĩa) và RQ3 (khả năng mở rộng)** quan trọng hơn hẳn RQ1 (biên dịch).
  - Vì lỗi biên dịch (RQ1) được trình biên dịch chỉ rõ dòng sai và sửa rất nhanh; còn lỗi ngữ nghĩa (RQ2 — như bỏ qua `-t`, nhầm P4/P5, đặt timer sai chỗ) và không mở rộng được (RQ3) đều là **lỗi im lặng (silent bugs)**: chương trình vẫn chạy hết và trả về `exit 0`, nhưng đánh mất hoàn toàn mục tiêu tăng tốc hoặc cho kết quả sai mà người dùng dễ tin nhầm.


