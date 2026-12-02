# Ngân hàng câu hỏi phản biện — Phần 2: 5 mô hình, Thực nghiệm & Demo (Slide 6–11)

- **Người trình bày:** Nguyễn Quang Anh (`24001649` — Trưởng nhóm)
- **Phạm vi phụ trách:** Slide 6–11 (*Tiến hóa C++11/17/20 — Hình 2, 5 mô hình song song — Bảng 2, Ma trận thực nghiệm & cụm `rostam` — Bảng 4–5, Prompt P1–P3, Quy trình 4 bước & Độ đo, Demo trực tiếp*)
- **Người hỗ trợ khi cần chuyền bóng:** Nguyễn Như Bảo *(Phần 4)* hoặc Đồng Đức Dương *(Phần 3)*
- **Gợi ý đặc biệt:** Phần 2 gắn liền với kiến thức lõi môn Tính toán song song (C++11/17/20, OpenMP, MPI) và phần **Demo live**, nên thầy rất dễ hỏi sâu vào *cơ chế bên dưới* và *con số vừa hiện trên màn hình demo*.

---

## Nhóm A — Câu hỏi cơ bản về 5 mô hình song song (Slide 6–7)

### Câu 2.1 `[Cơ bản | Slide 6–7]`
> **Thầy hỏi:** *"Em phân biệt nhanh `std::thread` và `std::async` trong C++11? Khi dùng `std::async` mà quên truyền cờ `std::launch::async` thì điều gì có thể xảy ra?"*

- **Ý đồ của thầy:** Kiểm tra kiến thức thực tế về C++11 concurrency.
- **Trả lời mẫu:**
  - `std::thread` là cơ chế cấp thấp tạo luồng hệ điều hành trực tiếp, lập trình viên phải tự quản lý `join()`/`detach()` và tự truyền biến/mutex để lấy kết quả trả về.
  - `std::async` là lớp trừu tượng cấp cao hơn, trả về một `std::future<T>` để lấy kết quả (và cả ngoại lệ) qua `.get()`.
  - **Bẫy quan trọng:** Mặc định chính sách của `std::async` là `std::launch::async | std::launch::deferred`. Nếu không ghi rõ `std::launch::async`, trình biên dịch/runtime **có quyền trì hoãn (`deferred`)** không tạo luồng mới mà chỉ chạy tuần tự ngay trên luồng chính khi gọi `.get()` → chương trình chạy đúng kết quả nhưng **hoàn toàn không song song**!

---

### Câu 2.2 `[Cơ bản | Slide 6–7]`
> **Thầy hỏi:** *"Trong C++17 parallel algorithms, `std::execution::par` khác gì với `std::execution::par_unseq`?"*

- **Ý đồ của thầy:** Kiểm tra hiểu biết về song song đa luồng vs vector hóa SIMD.
- **Trả lời mẫu:**
  - `std::execution::par` cho phép chạy **song song trên nhiều luồng** (multi-threading), nhưng từng phần tử trên mỗi luồng vẫn thực thi tuần tự.
  - `std::execution::par_unseq` cho phép **vừa đa luồng vừa vector hóa (SIMD)** — các phần tử có thể bị xen kẽ lệnh trong cùng một luồng.
  - Vì vậy khi dùng `par_unseq`, thân hàm **không được dùng mutex hay cấp phát bộ nhớ có khóa đồng bộ** (dễ gây deadlock trên cùng 1 luồng); còn với Mandelbrot, mỗi pixel tính toán độc lập thuần túy nên rất hợp `par_unseq`.

---

### Câu 2.3 `[Cơ bản | Slide 6–7]`
> **Thầy hỏi:** *"C++20 coroutine có phải là luồng (thread) không? Bản thân coroutine có tự chạy song song trên nhiều lõi CPU được không?"*

- **Ý đồ của thầy:** Đây là điểm rất nhiều sinh viên hay hiểu sai về coroutine!
- **Trả lời mẫu:**
  - **Không.** C++20 coroutine là **hàm không ngăn xếp có thể tạm dừng và tiếp tục (stackless, suspendable function)** — bản thân chuẩn C++20 chỉ cung cấp các từ khóa cấp thấp (`co_await`, `co_yield`, `co_return`) và cơ chế lưu trạng thái frame, **chứ KHÔNG có sẵn bộ lập lịch hay thread pool**.
  - Một coroutine chạy trên cùng 1 luồng chỉ là *đa nhiệm hợp tác (cooperative concurrency)* chứ chưa song song thật. Muốn đạt song song nhiều lõi CPU, lập trình viên (hoặc LLM) **phải tự viết thêm task type + thread pool/scheduler** để phân phát các coroutine handle sang nhiều luồng công nhân. Chính vì phải tự quản lý vòng đời này nên LLM rất dễ gây treo hoặc double-free.

---

### Câu 2.4 `[Cơ bản | Slide 7]`
> **Thầy hỏi:** *"Trong mô hình lai MPI+OpenMP, tại sao bài báo lại chọn chạy 1 rank MPI trên mỗi nút kết hợp 20 luồng OpenMP thay vì chạy thẳng 20 rank MPI trên mỗi nút?"*

- **Ý đồ của thầy:** Kiểm tra hiểu biết về mô hình lập trình lai (*hybrid parallel programming*) trên cụm đa nút đa lõi.
- **Trả lời mẫu:**
  - Mô hình lai **1 rank MPI/nút × 20 luồng OpenMP** khai thác đúng kiến trúc phân cấp phần cứng: **MPI lo truyền thông liên nút (qua mạng)**, còn **OpenMP lo song song nội nút (dùng chung RAM)**.
  - So với 20 rank MPI/nút (pure MPI), mô hình lai giúp:
    1. **Tiết kiệm bộ nhớ RAM** (không phải nhân bản cấu trúc dữ liệu/buffer cho 20 tiến trình trên cùng nút).
    2. **Giảm số lượng thông điệp và chi phí gom `MPI_Gather`** (chỉ có 12 rank thay vì `12 × 20 = 240` rank).
    3. **Cân bằng tải nội nút tốt hơn** nhờ `#pragma omp parallel for schedule(dynamic)` chia đều các hàng nặng/nhẹ của Mandelbrot giữa 20 lõi trong nút.

---

## Nhóm B — Câu hỏi hiểu sâu về Thiết kế thực nghiệm & Prompt (Slide 8–10)

### Câu 2.5 `[Hiểu sâu | Slide 8]`
> **Thầy hỏi:** *"Bài báo chỉ sinh mã đúng 1 lần duy nhất (zero-shot) cho mỗi cặp mô hình–biến thể. LLM vốn mang tính ngẫu nhiên (stochastic), làm 1 lần như vậy có đủ tin cậy về mặt khoa học không?"*

- **Ý đồ của thầy:** Kiểm tra tư duy phản biện về thiết kế thí nghiệm của bài báo gốc.
- **Trả lời mẫu:**
  - Đây đúng là **một hạn chế có thật của bài báo gốc** (nhóm cũng ghi rõ ở phần Hạn chế & Hướng phát triển): sinh 1 lần chưa có độ lệch chuẩn hay chỉ số `pass@k`.
  - Tuy nhiên cách làm này vẫn có giá trị vì **mô phỏng đúng kịch bản người dùng thực tế lần đầu gửi prompt** (*first-shot experience*), và 20 chương trình đã đủ để phơi bày các **lỗi hệ thống có tính quy luật** (như nhầm backend TBB/OpenMP, sai hợp đồng `final_suspend` của coroutine) chứ không phải lỗi đánh máy ngẫu nhiên.
  - Ở hướng mở rộng, nên lặp mỗi prompt 5–10 lần để tính `pass@k` và phương sai hiệu năng.

---

### Câu 2.6 `[Hiểu sâu | Slide 9]`
> **Thầy hỏi:** *"Ở Slide 9, tại sao prompt P3 (MPI+OpenMP) lại phải thêm cờ `-p` (số phân vùng)? Tại sao không để tự chia theo số rank `MPI_Comm_size` luôn?"*

- **Ý đồ của thầy:** Kiểm tra xem có hiểu lý do thực sự được nêu trong bài báo gốc không.
- **Trả lời mẫu:**
  - Theo chính tác giả ghi nhận trong bài báo gốc, khi chưa có câu yêu cầu cấu hình số phân vùng `-p`, một số LLM đã sinh mã **mỗi tiến trình MPI tự tính lặp lại toàn bộ ảnh Mandelbrot** (redundant computation) thay vì chia nhỏ công việc!
  - Việc ép rõ cờ `-p` trong prompt đóng vai trò như một **ràng buộc thiết kế tường minh**, buộc LLM phải viết logic phân chia miền tính toán thành `p` phần và gom kết quả về rank 0. Ngoài ra, tách số phân vùng `-p` lớn hơn số rank còn mở đường cho kỹ thuật chia **block-cyclic** giúp cân bằng tải tốt hơn (như Gemini 4 làm ở Phần 4).

---

### Câu 2.7 `[Hiểu sâu | Slide 10]`
> **Thầy hỏi:** *"Tại sao công thức đánh giá hiệu năng lại phải loại trừ thời gian ghi ảnh I/O? Nếu tính cả I/O vào thời gian chạy thì điều gì xảy ra?"*

- **Ý đồ của thầy:** Kiểm tra ứng dụng thực tế của **Định luật Amdahl**.
- **Trả lời mẫu:**
  - Ghi file PBM/PGM ra ổ đĩa là **thao tác tuần tự** (thường chỉ 1 luồng hoặc rank 0 thực hiện), không tăng tốc khi tăng số lõi CPU.
  - Theo **Định luật Amdahl**, nếu phần tuần tự I/O chiếm tỉ trọng đáng kể (nhất là ở ảnh lớn `12000×80000` nặng hàng trăm MB), phần $T_{\text{I/O}}$ sẽ **áp đảo và chặn trần Speedup**, che lấp hoàn toàn khả năng mở rộng thực sự của phần tính toán song song.
  - Ngược lại, **truyền thông `MPI_Gather` giữa các nút thì BẮT BUỘC phải nằm trong $T_{\text{compute}}$** vì đó là chi phí trực tiếp của việc song song hóa (LLaMA đặt timer trước `MPI_Gather` là một lỗi đo đạc nghiêm trọng).

---

### Câu 2.8 `[Hiểu sâu | Slide 10]`
> **Thầy hỏi:** *"Tại sao bài báo lại dùng đơn vị `pixel updates per second` $= (W \cdot H) / T_{\text{compute}}$ thay vì so sánh trực tiếp thời gian chạy tính bằng giây?"*

- **Ý đồ của thầy:** Kiểm tra hiểu biết về chuẩn hóa độ đo khi kích thước bài toán thay đổi.
- **Trả lời mẫu:**
  - Vì ở các cấu hình khác nhau (và do prompt không khóa cứng độ phân giải mặc định), mỗi chương trình có thể chạy trên kích thước ảnh khác nhau (ví dụ `1920×1080` ≈ 2,07 triệu pixel vs `2048×2048` ≈ 4,19 triệu pixel, hoặc trên cụm phải phóng to ảnh để đủ tải cho 20 lõi / 12 nút).
  - Quy đổi về **thông lượng (`pixel updates/s`)** chuẩn hóa theo số điểm ảnh, cho phép so sánh công bằng tốc độ xử lý trên cùng một trục *(tuy nhiên vẫn còn phụ thuộc vào diện tích miền phức và $I_{\max}$, điều sẽ được phân tích kỹ ở Phần 4)*.

---

## Nhóm C — Câu hỏi trực tiếp về Demo & Lập lịch OpenMP (Slide 11)

### Câu 2.9 `[Cơ bản | Slide 11 — Demo Menu 3]`
> **Thầy hỏi:** *"Trong Demo em vừa so sánh `static`, `dynamic` và `guided` của OpenMP. Em giải thích bản chất khác nhau của 3 chiến lược lập lịch này và trường hợp nào nên dùng loại nào?"*

- **Ý đồ của thầy:** Câu hỏi kinh điển nhất của môn Tính toán song song về OpenMP!
- **Trả lời mẫu:** *(Xem thêm [`06-giai-thich-lap-lich-openmp.md`](../06-giai-thich-lap-lich-openmp.md))*
  - **`static`:** Chia cố định số vòng lặp cho các luồng ngay từ đầu (overhead lập lịch gần như bằng 0). Tốt nhất khi **mỗi vòng lặp tốn thời gian đều nhau** (ví dụ nhân ma trận, cộng vector). Với Mandelbrot thì bị chậm vì luồng ôm vùng đen giữa chạy lâu nhất.
  - **`dynamic`:** Các luồng rảnh sẽ tự đến hàng đợi lấy từng khối (`chunk`) hàng tiếp theo để tính. Cân bằng tải rất tốt cho bài toán **tải không đều như Mandelbrot**, nhưng tốn thêm chi phí đồng bộ hàng đợi nếu `chunk` quá nhỏ (ví dụ `chunk=1` với hàng trăm nghìn vòng nhẹ).
  - **`guided`:** Cũng cấp phát động nhưng **kích thước khối giảm dần theo hàm mũ** (lúc đầu chia khối lớn để giảm overhead, về cuối chia khối nhỏ tới `chunk` tối thiểu để vét nốt phần đuôi không bị lệch tải). Rất cân bằng giữa overhead và độ đều tải.

---

### Câu 2.10 `[Hiểu sâu | Slide 11 — Demo Menu 3]`
> **Thầy hỏi:** *"Nếu ở chế độ `schedule(static, 1)` (cyclic với chunk = 1), hiệu năng trên bài toán Mandelbrot có cải thiện so với `schedule(static)` mặc định không? Vì sao?"*

- **Ý đồ của thầy:** Kiểm tra hiểu biết thực sự sâu về `static` mặc định vs `static, 1` (cyclic)!
- **Trả lời mẫu:**
  - **Có, cải thiện rất mạnh — thậm chí tiệm cận `dynamic`!**
  - Vì `schedule(static)` mặc định chia thành từng **khối lớn liên tiếp** (luồng giữa ôm trọn ruột đen, luồng rìa chỉ nhận nền trắng).
  - Còn `schedule(static, 1)` chia **xen kẽ xoay vòng từng hàng (round-robin / cyclic)**: hàng 0 cho luồng 0, hàng 1 cho luồng 1… Vì hai hàng kề nhau trên tập Mandelbrot có độ khó gần như tương đương nhau, nên mọi luồng đều nhận tỉ lệ điểm đen/trắng xấp xỉ bằng nhau mà **vẫn giữ overhead lập lịch thấp hơn `dynamic`**!
  - *(Chú ý phụ: nếu chunk quá nhỏ theo từng pixel thì có thể dính **false sharing** ở cùng cache line 64 byte, nhưng chia theo từng **hàng** `1920` pixel thì mỗi hàng dài nhiều cache line nên hầu như không bị false sharing.)*

---

### Câu 2.11 `[Hiểu sâu | Slide 11 — Demo Menu 4]`
> **Thầy hỏi:** *"Trên đồ thị Demo Menu 4 (`--ignore-t`), đường bản lỗi lại nằm NGANG VÀ CAO HƠN đường bản đúng ở `t = 1, 2, 4`. Nếu nhìn thoáng qua người ta tưởng bản lỗi 'nhanh hơn' — em giải thích hiện tượng này thế nào?"*

- **Ý đồ của thầy:** Kiểm tra năng lực diễn giải đồ thị hiệu năng HPC.
- **Trả lời mẫu:**
  - Ở `t = 1, 2, 4`, bản lỗi trông "nhanh hơn" **không phải vì thuật toán tối ưu hơn**, mà vì nó **gian lận tài nguyên**: bỏ qua cờ `-t` và gọi thẳng toàn bộ `omp_get_num_procs()` (12 luồng) ngay cả khi người dùng yêu cầu chạy 1 luồng!
  - Do đó thông lượng đứng yên một đường phẳng từ đầu đến cuối (Speedup $\approx 1\times$ dù tăng `-t`).
  - Trong thực tế vận hành cụm HPC dùng chung (Slurm/PBS), lỗi này rất nguy hiểm vì gây **oversubscription** (tranh chấp lõi với job khác trên cùng nút), làm sụt hiệu năng toàn cụm.

---

### Câu 2.12 `[Hiểu sâu | Slide 11 — Demo Menu 1/2]`
> **Thầy hỏi:** *"Tại sao máy em có 12 luồng logic mà khi chạy Demo với `-t 12` (hoặc `-t 16`), Speedup không đạt đúng `12×` hay `16×`?"*

- **Ý đồ của thầy:** Kiểm tra kiến thức phần cứng (lõi vật lý vs Hyper-Threading/SMT, overhead, Amdahl).
- **Trả lời mẫu:**
  - Có **3 nguyên nhân phần cứng và phần mềm**:
    1. **Lõi vật lý vs SMT (Hyper-Threading):** CPU 12 luồng logic thực chất chỉ có ít lõi vật lý hơn (ví dụ 6 lõi vật lý × 2 luồng SMT hoặc cấu trúc P-core/E-core); hai luồng SMT dùng chung bộ thực thi dấu phẩy động (FPU/ALU) nên vượt quá số lõi vật lý thì tăng tốc chậm lại rõ rệt.
    2. **Turbo Boost giảm xung nhịp:** khi tất cả lõi chạy tải nặng 100%, CPU tự hạ xung nhịp (all-core turbo thấp hơn single-core turbo) để giữ giới hạn nhiệt/điện (TDP).
    3. **Chi phí quản lý luồng + oversubscription:** khi `-t 16` vượt quá 12 luồng phần cứng, hệ điều hành phải chuyển ngữ cảnh (*context switch*) liên tục làm thời gian không giảm thêm hoặc thậm chí chậm đi.

---

### Câu 2.13 `[Hỏi xoáy | Slide 11 — Mã nguồn Demo]`
> **Thầy hỏi:** *"Em mở `mandel_omp.cpp` ra cho thầy xem: làm sao em đảm bảo kết quả ảnh của bản tuần tự và bản song song OpenMP là hoàn toàn giống nhau, không bị race condition khi nhiều luồng cùng ghi vào mảng ảnh?"*

- **Ý đồ của thầy:** Kiểm tra có tự viết và hiểu code demo của mình không.
- **Trả lời mẫu:**
  - Cả `mandel_seq.cpp` và `mandel_omp.cpp` dùng chung hàm tính cốt lõi trong `Demo/mandelbrot/mandel.h`.
  - Mảng ảnh 1 chiều `buf` kích thước `W × H` được cấp phát sẵn trước vùng song song. Vòng lặp song song chia theo **chỉ số hàng `y` phân biệt**; mỗi luồng chỉ ghi vào dải `buf[y * W .. y * W + W - 1]` thuộc về hàng `y` mà nó sở hữu — **tập chỉ số ghi của các luồng hoàn toàn rời nhau (disjoint)** nên tuyệt đối không có *data race*, không cần `critical` hay `atomic`, và ảnh đầu ra trùng khớp từng pixel với bản tuần tự.

---

### Câu 2.14 `[Hỏi xoáy | Slide 7–11]`
> **Thầy hỏi:** *"Trong báo cáo và slide em ghi máy cục bộ không có Intel TBB và MPI. Vậy giả sử thầy muốn chạy thử cả C++17 `par_algo` và `MPI+OpenMP` trên Windows thì có chạy được không và cần cài những gì?"*

- **Ý đồ của thầy:** Kiểm tra hiểu biết hệ sinh thái công cụ thực tế (và đây là cơ hội khoe nhẹ việc nhóm đã nghiên cứu/thử nghiệm thêm ở thư mục `test/`!).
- **Trả lời mẫu:**
  - **Hoàn toàn chạy được** nếu cấu hình thêm môi trường:
    - Với **C++17 `par_algo`** trên MinGW-W64: cài gói **oneAPI TBB** (`mingw-w64-ucrt-x86_64-tbb` qua MSYS2 UCRT64) và liên kết thêm cờ `-ltbb12`. *(Nhóm đã test biên dịch & chạy thử thành công `par_algo.cpp` của Gemini 4 ở thư mục `test/`, đạt speedup >9× trên 12 luồng.)*
    - Với **MPI+OpenMP** trên Windows: cài **MS-MPI SDK** (`-lmsmpi`) + runtime **Microsoft MPI** (`mpiexec.exe`) để mô phỏng nhiều rank trên 1 máy. Tuy nhiên cần lưu ý **chạy nhiều rank trên 1 máy đơn không thay thế được phép đo mở rộng đa nút qua mạng thật** như trên cụm `rostam` 16 nút.
