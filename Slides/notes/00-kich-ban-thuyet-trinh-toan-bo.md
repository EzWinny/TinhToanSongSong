# Kịch bản giả lập lời thuyết trình toàn bộ (Slide 1 → Slide 23)

- **Đề tài:** Đánh giá mã C++ hiện đại và MPI+OpenMP do LLM sinh cho bài toán tập Mandelbrot có khả năng mở rộng (*LLM-HPC++*)
- **Slide đi kèm:** [`Slide-LLM-HPC-Mandelbrot.pdf`](../Slide-LLM-HPC-Mandelbrot.pdf) *(23 slide, 16:9 — **Demo trực tiếp ở cuối bài, Slide 22**)*
- **Tổng thời lượng dự kiến:** **~23–25 phút** trình bày + **5–10 phút** Hỏi – Đáp (Q&A)
- **Quy ước ký hiệu trong kịch bản:**
  - `[Chuyển Slide X]` / `[Chỉ vào ...]` / `[Tương tác lớp]`: gợi ý hành động sân khấu.
  - Câu trong dấu trích dẫn `>` là **lời nói trực tiếp** (giọng tự nhiên, mạch lạc, không đọc cứng theo từng gạch đầu dòng).

---

## Bảng điều phối thời gian tổng thể

| Thứ tự | Người nói (MSSV) | Phạm vi Slide | Thời lượng |
|---|---|---|---:|
| **1** | **Trần Lý Dũng** (`24001658`) | Slide 1 – Slide 5 *(Mở đầu & Giới thiệu bài toán)* | ~4,5 phút |
| **2** | **Nguyễn Quang Anh** (`24001649` — Trưởng nhóm) | Slide 6 – Slide 10 *(5 mô hình & Kiến trúc thực nghiệm)* | ~4,5 phút |
| **3** | **Đồng Đức Dương** (`24001659`) | Slide 11 – Slide 16 *(Phân tích lỗi thực tế, Mã gốc, LOC/COCOMO)* | ~5,5 phút |
| **4** | **Nguyễn Như Bảo** (`24001655`) | Slide 17 – Slide 21 *(Hiệu năng scaling, Gemini 4 & Kết luận)* | ~6,5 phút |
| **5** | **Nguyễn Quang Anh** *(Demo chốt bài)* + **Cả nhóm** | Slide 22 *(Demo trực tiếp)* → Slide 23 *(Cảm ơn & Q&A)* | ~3,5 phút |

---

# PHẦN 1 — TRẦN LÝ DŨNG (`Slide 1 → Slide 5`, ~4,5 phút)

### Slide 1 — Trang bìa *(~30 giây)*
`[Đứng thẳng, nhìn thầy và cả lớp, mỉm cười chào]`

> "Em xin chào thầy và toàn thể các bạn. Hôm nay nhóm chúng em gồm bốn thành viên: Nguyễn Quang Anh, Trần Lý Dũng, Đồng Đức Dương và Nguyễn Như Bảo xin phép trình bày đề tài báo cáo môn Tính toán song song: **Đánh giá mã C++ hiện đại và MPI+OpenMP do các mô hình ngôn ngữ lớn (LLM) sinh cho bài toán tập Mandelbrot có khả năng mở rộng** — dựa trên nghiên cứu *LLM-HPC++* của nhóm tác giả Diehl, Nader và Gupta, kết hợp với phần đối chiếu mã gốc, kiểm chứng bổ sung và demo tương tác do nhóm thực hiện."

---

### Slide 2 — Bố cục thuyết trình *(~25 giây)*
`[Chuyển Slide 2 — lướt tay qua 4 ô bố cục]`

> "Bài trình bày của nhóm được chia thành bốn phần nối tiếp nhau, khép lại bằng phần demo trực tiếp:
> - **Phần 1**, do em — Trần Lý Dũng — trình bày về bối cảnh bài toán, khoảng trống nghiên cứu, các câu hỏi nghiên cứu và đặc trưng tính toán của tập Mandelbrot.
> - **Phần 2**, bạn Nguyễn Quang Anh sẽ trình bày 5 mô hình song song trong C++/OpenMP/MPI, bộ prompt và kiến trúc thực nghiệm.
> - **Phần 3**, bạn Đồng Đức Dương sẽ mổ xẻ các lỗi thực tế trên chính đoạn mã gốc do các LLM sinh ra, cùng phân tích LOC và mô hình chi phí COCOMO.
> - **Phần 4**, bạn Nguyễn Như Bảo sẽ phân tích đồ thị mở rộng trên 1 nút, 12 nút, so sánh với mã con người viết, kết quả kiểm chứng mới trên **Gemini 4 Hydrogen** và 5 khuyến nghị thực hành.
> - Và ngay trước khi mở phần Hỏi – Đáp, bạn Quang Anh sẽ trở lại thực hiện **demo trực tiếp tại lớp** để thầy và các bạn trực tiếp nhìn thấy các hiện tượng lý thuyết đã phân tích."

---

### Slide 3 — Bối cảnh & Vấn đề nghiên cứu *(~1 phút 10 giây)*
`[Chuyển Slide 3 — chỉ sang khung trái trước, rồi khung phải]`

> "Bước vào Phần 1, trước hết em xin đặt vấn đề từ thực tế của Tính toán hiệu năng cao — HPC. Trong lập trình song song hiện đại, chúng ta đứng trên hai trụ cột quen thuộc: **bộ nhớ chia sẻ** — nơi nhiều luồng dùng chung RAM và phải kiểm soát tốt đồng bộ, tranh chấp; và **bộ nhớ phân tán** — nơi nhiều nút máy tính trao đổi qua thông điệp và chịu chi phối bởi độ trễ, băng thông mạng.
>
> Sự tồn tại song song của nhiều cơ chế từ C++11, C++17, C++20 đến OpenMP và MPI giúp lập trình viên linh hoạt hơn, nhưng đồng thời cũng mở rộng không gian lỗi. Với mã tuần tự, biên dịch sạch là đã đi được phần lớn quãng đường; còn với mã HPC, một chương trình biên dịch không một cảnh báo vẫn có thể chạy sai kết quả, treo vô hạn, hoặc âm thầm chạy trên 1 lõi duy nhất.
>
> Hiện nay LLM như ChatGPT, Claude hay LLaMA được dùng rất nhiều để hỗ trợ viết mã, nhưng nhìn lại các nghiên cứu trước như LLM4HPC, HPC-Coder hay OMPGPT, nhóm tác giả chỉ ra **ba khoảng trống lớn**: thứ nhất, chúng thường chỉ đánh giá đơn lẻ một mô hình như riêng OpenMP hoặc riêng MPI; thứ hai, đa số dừng ở tỉ lệ biên dịch chứ chưa đo khả năng mở rộng trên cụm HPC thật; và thứ ba, ít kiểm chứng xem LLM có thực sự hiểu backend thư viện và trình biên dịch hay không.
>
> Chính vì vậy, bài toán **tập Mandelbrot** được chọn làm một *benchmark tối thiểu có kiểm soát* — đủ gọn để không cần thư viện giải số bên ngoài, nhờ đó cô lập thuần năng lực sinh mã song song của LLM."

---

### Slide 4 — Mục tiêu, Câu hỏi nghiên cứu & Đóng góp *(~1 phút)*
`[Chuyển Slide 4]`

> "Mục tiêu của nghiên cứu là đánh giá có hệ thống **4 mô hình LLM** — ChatGPT-4, ChatGPT-5, Claude và LLaMA — trên **5 biến thể song song** khác nhau. Xin lưu ý rằng đây là một *ảnh chụp tại một thời điểm*, không phải bảng xếp hạng vĩnh viễn của các mô hình.
>
> Toàn bộ đánh giá xoay quanh **ba câu hỏi nghiên cứu**:
> - **RQ1:** LLM biên dịch mã C++ song song đúng cú pháp ở mức nào?
> - **RQ2:** Khi chạy thật, những lỗi thực thi và lỗi ngữ nghĩa nào xuất hiện, mức độ khó sửa ra sao và nguyên nhân gốc ở đâu?
> - **RQ3:** Sau khi con người sửa tối thiểu, mã do LLM sinh có thực sự mở rộng theo số lõi, số nút và cạnh tranh được với mã con người viết hay không?
>
> Ngoài **4 đóng góp của bài báo gốc** — đặc biệt là lần đầu đánh giá có hệ thống **C++20 coroutines** đang được tích hợp vào các framework HPC như Kokkos và HPX — báo cáo của nhóm cũng đóng góp thêm **3 phần mở rộng**: hệ thống hóa nguyên nhân gốc từ lý thuyết, phân tầng 6 lớp lỗi kèm độ khó sửa, và xây dựng bộ kiểm chứng bổ sung trên Gemini 4 cùng demo tương tác."

---

### Slide 5 — Bài toán tập Mandelbrot & đặc trưng tính toán *(~1 phút 20 giây)*
`[Chuyển Slide 5 — chỉ vào công thức bên trái trên, 4 đặc trưng bên trái dưới, rồi chỉ sang 2 ảnh bên phải]`

> "Slide 5 tóm tắt bài toán phép thử: **tập Mandelbrot**. Với mỗi điểm ảnh tương ứng một số phức $c$, ta lặp công thức $z_{k+1} = z_k^2 + c$ bắt đầu từ $z_0 = 0$. Vòng lặp dừng khi $|z_k| > 2$ — tức điểm đó thoát khỏi tập — hoặc khi chạm ngưỡng tối đa $I_{\max} = 1000$ vòng lặp thì kết luận điểm đó thuộc tập Mandelbrot.
>
> Về góc độ Tính toán song song, bài toán này hội tụ **4 đặc trưng rất đắt giá**:
> 1. **Độc lập dữ liệu (*embarrassingly parallel*):** mỗi điểm ảnh tính độc lập hoàn toàn, không phụ thuộc dữ liệu vào pixel bên cạnh và không cần bộ giải toán ngoài. Nếu ngay ở bài toán dễ chia thế này mà LLM vẫn mắc lỗi, thì với các bài toán HPC phức tạp hơn rủi ro sẽ còn lớn hơn nhiều.
> 2. **Tải phân bố không đều theo không gian:** số vòng lặp phụ thuộc rất mạnh vào vị trí điểm phức $c$ — những điểm ở xa tập thoát rất sớm, vùng sát biên fractal có số vòng lặp tăng vọt, còn những điểm nằm trong ruột tập phải chạy đủ toàn bộ $I_{\max} = 1000$ vòng. Vì thế, nếu chia khối hàng một cách tĩnh (*static*), các luồng hoặc nút ôm vùng giữa sẽ bị nghẽn tải nặng hơn rất nhiều so với vùng rìa.
> 3. **Thuần tính toán (*compute-bound*):** công việc chủ yếu là phép toán dấu phẩy động trong vòng lặp; nên chỉ cần tách phần ghi đĩa I/O ra khỏi phép đo là ta quan sát rất rõ hiệu năng song song thuần túy.
> 4. **Định dạng ảnh đầu ra Netpbm (PBM/PGM):** được chọn vì cực kỳ tối giản, ghi trực tiếp không cần cài thư viện đồ họa ngoài — nhưng lại vô tình tạo ra bẫy rất dễ nhầm giữa chuẩn nhị phân **P4** (1 bit/pixel) và **P5** (1 byte/pixel) mà Phần 3 sẽ phân tích.
>
> `[Chỉ sang 2 ảnh bên phải]` Một chi tiết rất thú vị trên Hình 1: cả ảnh trên (coroutine) và ảnh dưới (MPI+OpenMP) đều do **cùng một mô hình ChatGPT-5** sinh ra với cùng tham số, nhưng lại ra hai bảng màu hoàn toàn khác nhau — vì prompt gốc không cố định hàm tô màu.
>
> `[Chuyền mic sang Quang Anh]` Vậy trên bài toán giàu tính thử thách như vậy, 5 mô hình song song cụ thể được chọn là gì, bộ prompt và quy trình kiểm định được thiết kế ra sao? Em xin mời bạn Quang Anh tiếp tục Phần 2 ạ."

---

# PHẦN 2 — NGUYỄN QUANG ANH (`Slide 6 → Slide 10`, ~4,5 phút)

### Slide 6 — Tiến hóa lập trình song song trong chuẩn C++ hiện đại *(~1 phút)*
`[Nhận mic, chuyển Slide 6 — chỉ theo dòng thời gian từ trái sang phải]`

> "Cảm ơn bạn Dũng. Tiếp nối Phần 1, em là Nguyễn Quang Anh, xin trình bày Phần 2 về **5 mô hình song song và kiến trúc thực nghiệm** của nghiên cứu.
>
> Nhìn vào Hình 2 trên Slide 6, chúng ta thấy bức tranh tiến hóa các cơ chế song song chuẩn hóa ngay trong ngôn ngữ C++ qua hơn một thập kỷ:
> - **C++11** mở màn với `std::thread`, `std::async` và `std::future`. Đây là nhóm tính năng đã tồn tại lâu đời, ví dụ mẫu trên Internet cực kỳ phong phú nên LLM rất quen thuộc.
> - **C++17** bổ sung **thuật toán song song** như `std::for_each(std::execution::par, ...)`. Viết thì rất gọn, nhưng có một bẫy hệ sinh thái rất lớn: chuẩn C++ **ẩn đi backend thực thi bên dưới** — cụ thể trên GCC Linux, backend là **Intel TBB** chứ hoàn toàn không phải OpenMP.
> - **C++20** là bước mới nhất với **coroutines** (`co_await`, `co_return`) cùng các tiện ích đồng bộ như `latch` và `barrier`. Bản thân C++20 chỉ cung cấp từ khóa cấp thấp, còn lập trình viên phải tự xây task type, bộ lập lịch và quản lý vòng đời frame.
>
> Từ dòng thời gian này, ta có thể dự đoán ngay một quy luật: **tính năng càng mới và càng trừu tượng thì dữ liệu huấn luyện mẫu càng ít, nên LLM sẽ dễ vấp nhất ở C++17 và C++20.**"

---

### Slide 7 — 5 mô hình song song được đánh giá *(~1 phút)*
`[Chuyển Slide 7 — lướt nhanh 5 hàng trong Bảng 2]`

> "Slide 7 tóm tắt đủ **5 mô hình song song** đem vào phép thử — gồm 4 mô hình bộ nhớ chia sẻ trên một nút và 1 mô hình lai bộ nhớ phân tán:
> 1. **C++11 `std::async`**: tự chia tác vụ theo số luồng `-t`, dễ mắc bẫy quên `std::launch::async` khiến chương trình chạy trì hoãn tuần tự.
> 2. **C++17 `par_algo`**: muốn giới hạn số luồng trên GCC bắt buộc phải gọi `tbb::global_control`; nếu đặt nhầm `OMP_NUM_THREADS` thì sẽ bị bỏ qua hoàn toàn.
> 3. **C++20 Coroutines**: phải tự quản lý `promise_type`, handle và thread pool, rất dễ treo ở `done()` hoặc gây *double-free*.
> 4. **OpenMP**: dùng chỉ thị biên dịch `#pragma omp parallel for` quen thuộc, điểm cần lưu ý là chọn đúng chính sách lập lịch (`dynamic`/`guided`) và tôn trọng cờ `-t`.
> 5. Và **MPI+OpenMP**: mô hình lai phân tán nhiều nút — mỗi nút chạy 1 rank MPI chia phân vùng theo cờ `-p`, còn bên trong nút dùng OpenMP chia cho các lõi; điểm dễ sai nhất là kích thước bộ đệm ở `MPI_Gather` và vị trí đặt bộ đếm thời gian."

---

### Slide 8 — Ma trận thực nghiệm & Hạ tầng đo *(~50 giây)*
`[Chuyển Slide 8]`

> "Về tổ chức thực nghiệm ở Slide 8: tác giả đánh giá **4 LLM** — ChatGPT-5, ChatGPT-4, Claude và LLaMA — trên đủ **5 biến thể**, tạo thành ma trận **20 chương trình**. Điểm đáng chú ý là mỗi chương trình chỉ sinh **1 lần duy nhất theo kiểu zero-shot**, không nhắc lỗi hay cho LLM tự sửa lại, nhằm phản ánh đúng trải nghiệm người dùng gửi một câu lệnh đầu tiên.
>
> Toàn bộ thí nghiệm gốc chạy trên cụm **rostam** của Đại học Bang Louisiana (LSU), phân vùng `medusa` gồm 16 nút, mỗi nút 1 CPU **Intel Xeon Gold 6148 với 20 lõi**, 92 GB RAM, dùng **GCC 11.5.0**, **Intel TBB 2022.2** và **OpenMPI 5.0.7**. Ở phần bộ nhớ chia sẻ, tác giả quét từ 1 đến 20 lõi trên 1 nút; còn ở phần phân tán, chạy trên ảnh cực lớn `12000 × 80000` qua 1, 2, 4, 8 và 12 nút."

---

### Slide 9 — Thiết kế bộ prompt P1, P2, P3 *(~55 giây)*
`[Chuyển Slide 9 — chỉ rõ vào 3 hộp prompt và 2 điểm nhấn ở dưới]`

> "Slide 9 trích nguyên văn ba prompt **P1, P2, P3** dùng chung cho cả 4 LLM: P1 cho C++11/17/20, P2 cho OpenMP và P3 cho MPI+OpenMP. Cấu trúc rất ngắn gọn: yêu cầu viết mã Mandelbrot, xuất định dạng PBM, cấu hình số luồng qua `-t` (hoặc số phân vùng qua `-p`) và **in thời gian chạy loại trừ I/O**.
>
> Ở đây có **hai chi tiết sống còn** giải thích trực tiếp các kết quả ở hai phần tiếp theo:
> - **Thứ nhất:** Ở prompt P3 cho MPI+OpenMP, tác giả **bắt buộc phải ghi rõ thêm tùy chọn `-p`** để cấu hình số phân vùng. Vì nếu không ghi rõ, LLM có xu hướng sinh mã kiểu mỗi rank MPI tự tính lặp lại nguyên cả bức ảnh chứ không hề chia tải phân tán!
> - **Thứ hai:** Cả ba prompt đều **không cố định độ phân giải mặc định, tọa độ mặt phẳng phức hay bảng màu**. Chính sự để mở này khiến tốc độ tuyệt đối giữa các LLM có thể chênh nhau rất lớn dù cùng giải bài toán Mandelbrot."

---

### Slide 10 — Quy trình kiểm định 4 bước & Độ đo hiệu năng *(~50 giây)*
`[Chuyển Slide 10]`

> "Mỗi chương trình sinh ra đi qua **4 cổng kiểm định tuần tự**:
> - Cổng 1: **Biên dịch (`Build`)** với GCC 11.5 — nếu lỗi, tác giả ghi nhận rồi sửa tối thiểu để đi tiếp.
> - Cổng 2: **Thực thi (`Run`)** — kiểm tra crash, segfault, treo vô hạn và hành vi nhận cờ `-t`, `-p`.
> - Cổng 3: **Kiểm tra ảnh (`Correctness`)** — mở file PBM xem trực quan, tránh lỗi ra ảnh đen toàn phần.
> - Cổng 4: **Đo chất lượng & mở rộng** bằng `cloc` (đếm LOC), `scc` (mô hình COCOMO) và chạy đo thông lượng.
>
> Độ đo hiệu năng trung tâm là **`pixel updates per second`** bằng $(W \cdot H) / T_{\text{compute}}$, trong đó $T_{\text{compute}}$ **bắt buộc loại trừ thời gian ghi ảnh I/O** để tránh phần ghi đĩa tuần tự che lấp khả năng tăng tốc theo định luật Amdahl.
>
> `[Chuyền mic sang Đức Dương]` Sau phần kết quả và kết luận ở cuối buổi, em sẽ quay lại thực hiện **demo trực tiếp trên máy cục bộ** để tái hiện tận mắt các lỗi này. Còn bây giờ, khi đem đủ 20 chương trình của 4 LLM đi qua 4 cổng kiểm định trên cụm `rostam`, những lỗi thực tế nào đã lộ diện? Em xin mời bạn Đức Dương trình bày Phần 3."

---

# PHẦN 3 — ĐỒNG ĐỨC DƯƠNG (`Slide 11 → Slide 16`, ~5,5 phút)

### Slide 11 — Tổng quan tỉ lệ thành công: Hố ngăn cách Build vs Run *(~1 phút)*
`[Nhận mic, chuyển Slide 11 — chỉ vào Bảng 6]`

> "Cảm ơn bạn Quang Anh. Em là Đồng Đức Dương, xin trình bày Phần 3: **Phân tích các lỗi thực tế** trên 20 chương trình do 4 LLM sinh ra.
>
> Thông điệp lớn nhất của Phần 3 nằm gọn trong Bảng 6 trên Slide 11: **Biên dịch thành công 100% KHÔNG đồng nghĩa với chạy đúng!**
>
> Nhìn vào hàng đầu tiên (*Build*): cả **3 trên 4 mô hình** — ChatGPT-5, ChatGPT-4 và Claude — đều đạt **100% (5/5)** sạch lỗi cú pháp. Nhưng vừa bước sang hàng thứ hai (*Run* — chạy thật), một cú rơi tự do lập tức xảy ra: **ChatGPT-4 tụt từ 100% xuống chỉ còn 20%** (tức chỉ 1/5 biến thể — MPI+OpenMP — chạy không lỗi), còn **LLaMA đạt 0%** ở các bảng tổng hợp. Duy nhất **ChatGPT-5** tạo ra bước nhảy rõ rệt khi đạt **100% ở cả ba cổng** biên dịch, thực thi và tính đúng ảnh.
>
> Một chi tiết nhỏ nhóm chủ động ghi chú dấu sao ở đây: khi đối chiếu lại bài báo gốc, Bảng III của tác giả in `40%` cho một số ô của Claude và LLaMA, nhưng đếm trực tiếp từng dấu tích trong Bảng I và II của chính bài báo đó lại là `3/5 = 60%`. Nhóm ghi song song cả hai số để đảm bảo tính minh bạch khi phản biện."

---

### Slide 12 — Lỗi thực tế ở ChatGPT-4, Claude & Đối chiếu ChatGPT-5 *(~1 phút 15 giây)*
`[Chuyển Slide 12 — chỉ trực tiếp vào từng khung code trắng]`

> "Để thấy rõ bản chất từng lỗi thay vì chỉ nói chung chung, nhóm đã đối chiếu thẳng vào **mã nguồn gốc** trong kho `distributed-cpp-ai` do chính tác giả công bố.
>
> `[Chỉ sang cột trái — ChatGPT-4]` Ở **ChatGPT-4**, có hai lỗi rất điển hình:
> - Thứ nhất là lỗi **phân tích dòng lệnh CLI** trong `openmp.cpp`: đoạn code viết `if (arg == "-t") threads = atoi(argv[++i]); else if (i == 1) width = ...`. Vì người dùng truyền `-t 8` ở vị trí `i = 1, 2` nên nhánh `i == 1` để đọc `width`, `height` bị bỏ qua hoàn toàn! Cả 4 bản chia sẻ của ChatGPT-4 đều dính lỗi chỉ nhận mỗi `-t`.
> - Thứ hai, nặng hơn nhiều, ở `parallel_algorithm.cpp`: ChatGPT-4 dùng `putenv("OMP_NUM_THREADS=...")` để chỉnh số luồng cho C++17 `std::execution::par`. Nhưng như Phần 2 vừa nêu, GCC dùng **Intel TBB** chứ không dùng OpenMP — nên dòng này vô tác dụng, chương trình chạy full 20 lõi!
>
> `[Chỉ sang cột phải — Claude & ChatGPT-5]` Sang **Claude**:
> - Ở C++20 `coroutines.cpp`, chương trình **treo vô hạn** ở vòng lặp `while (!tasks[i].done())`. Nguyên nhân nằm đúng ở 1 dòng code trên slide: Claude viết `final_suspend()` trả về **`std::suspend_never`**. Trong C++20, `handle.done()` chỉ trả về `true` khi coroutine tạm dừng ở điểm treo cuối; trả về `suspend_never` khiến frame tự hủy luôn nên vòng `done()` không bao giờ kết thúc! Chỉ cần đổi sang **`std::suspend_always`** là hết treo.
> - Còn ở `par_algo`, Claude viết hẳn một đoạn comment giải thích rất hay về việc cần đặt số luồng... nhưng **quên không viết dòng code nào để gọi API đặt luồng**!
> - Đối chiếu bên dưới là **ChatGPT-5**: parse đủ CLI, gọi đúng `tbb::global_control`, không mắc lỗi biên dịch hay thực thi nào trên cả 5 biến thể."

---

### Slide 13 — Chuỗi lỗi chồng chất ở LLaMA: Chia sẻ & MPI+OpenMP *(~1 phút 15 giây)*
`[Chuyển Slide 13 — chỉ cột trái rồi cột phải]`

> "Còn với **LLaMA** ở Slide 13, lỗi xuất hiện theo chuỗi chồng chất từ biên dịch tới thực thi ở cả hai mô hình bộ nhớ:
>
> `[Chỉ cột trái]` Ở **bộ nhớ chia sẻ**:
> - Trong `parallel_algorithm.cpp`, LLaMA **ảo giác ra thuộc tính không hề tồn tại** là `policy.execution_policy_tag::concurrency_hint`, đồng thời truyền sai kiểu `Pixel*` vào `std::distance(begin(pixels), &pixel)` làm không thể biên dịch.
> - Sang `coroutines.cpp`: lúc đầu không biên dịch được vì dùng `co_return` mà thiếu `return_void()`; sửa xong biên dịch được thì chạy lên lại nổ **Segmentation fault do double-free** — vì vừa để `final_suspend = suspend_never` tự hủy, vừa gọi hủy lần hai trong destructor!
> - Và sửa xong crash thì ảnh xuất ra lại **đen toàn phần**: do tính mảng màu 8-bit kiểu **P5** nhưng ghi header **P4** (1 bit/pixel) — chương trình vẫn thoát `exit 0` không hề báo lỗi!
>
> `[Chỉ cột phải]` Ở **MPI+OpenMP (`llama.cpp`)**, có tới ba lỗi rất hay gặp khi mới lập trình MPI:
> 1. **Tràn bộ nhớ heap khi chạy hơn 1 tiến trình:** mảng cục bộ chỉ cấp phát cho phần hàng của riêng rank, nhưng code lại ghi bằng chỉ số hàng toàn cục `pixels[row * width + col]`! Chạy 1 rank (`startRow = 0`) thì không sao, chạy từ 2 rank trở lên thì ghi tràn heap chết ngay với lỗi `free(): invalid pointer`.
> 2. **Segfault ở `MPI_Gather`:** khi chiều cao ảnh không chia hết cho số tiến trình, phải đổi sang **`MPI_Gatherv`** kèm `recvcounts` và `displs`.
> 3. **Đo sai hiệu năng:** đặt `MPI_Wtime()` kết thúc **trước `MPI_Gather`**, bỏ sót hoàn toàn thời gian truyền thông gom ảnh!"

---

### Slide 14 — Phân loại lỗi theo tầng & Hai lớp kiến thức *(~50 giây)*
`[Chuyển Slide 14]`

> "Tổng hợp toàn bộ các lỗi vừa mổ xẻ vào Bảng 8 trên Slide 14, nhóm phân tầng thành **6 nhóm lỗi cốt lõi** — từ lỗi cú pháp/API dễ phát hiện nhất lúc biên dịch, cho đến các lỗi ngày càng âm thầm và khó gỡ hơn như hệ sinh thái TBB, vòng đời frame coroutine, định dạng ảnh và vị trí đặt timer MPI.
>
> Từ đó rút ra mô hình **Hai lớp kiến thức** lý giải bản chất điểm mạnh – điểm yếu của LLM:
> - **Lớp 1 (Cú pháp & khung thuật toán):** vòng lặp Mandelbrot, khung `#pragma omp`, `MPI_Init/Finalize` — LLM làm cực tốt vì xuất hiện dày đặc trong dữ liệu huấn luyện tĩnh.
> - **Lớp 2 (Ngữ cảnh thực thi & vòng đời tài nguyên):** backend TBB của GCC, hợp đồng trạng thái `final_suspend`, bộ đệm `MPI_Gatherv`, quy ước bit P4/P5 — đây mới là **điểm yếu chí mạng của LLM**, dễ gây lỗi im lặng dù biên dịch 100%."

---

### Slide 15 — Kích thước mã (LOC) & Bảng 9 (MPI+OpenMP) *(~45 giây)*
`[Chuyển Slide 15 — chỉ Hình 3a thanh hai màu của LLaMA và Bảng 9 bên phải]`

> "Sang Slide 15 về kích thước mã nguồn đo bằng công cụ `cloc`: ở bộ nhớ chia sẻ (Hình 3), điểm nổi bật nhất là **thanh hai màu của LLaMA ở Hình 3a (Coroutines)** — từ khoảng 98 dòng mã gốc, con người phải vá thêm tới **37–39 dòng** mới chạy đúng được; tương tự ở MPI+OpenMP (Bảng 9), LLaMA phải sửa từ `71` lên `82` dòng.
>
> Ngược lại, hãy nhìn **Claude**: Claude viết dài nhất ở hầu hết các biến thể chia sẻ, nhiều dòng hơn cả ChatGPT-5, nhưng vẫn bị treo coroutine và quên gọi API luồng. Như vậy **độ dài mã không hề đảm bảo chất lượng mã song song**."

---

### Slide 16 — Đánh giá chất lượng – công sức (COCOMO) *(~45 giây)*
`[Chuyển Slide 16 — chỉ trục ngang/dọc và cụm đen vs điểm xám]`

> "Để lượng hóa tương đối công sức phát triển, tác giả dùng mô hình **COCOMO** qua công cụ `scc` như trên Hình 4. Trục ngang là công sức từ *Easy* sang *Difficult*, trục dọc là chất lượng từ *Poor* lên *Good* — tức càng nằm cao phía trên càng tốt.
>
> Ở hình bên trái (bộ nhớ chia sẻ), màu sắc đại diện cho từng LLM: cụm chấm **đen của ChatGPT-5** gom gọn ở góc trên `Good`, còn **hai điểm ngoại lai màu xám của LLaMA** rơi tuột xuống đáy `Poor` do chi phí sửa lỗi quá lớn. Ở hình bên phải (MPI+OpenMP), ChatGPT-5 (ký hiệu bích) vẫn đứng cao nhất, còn LLaMA (ngôi sao) tụt thấp nhất. Tuy nhiên nhóm cũng lưu ý rằng COCOMO vốn thiết kế cho mã tuần tự nên chỉ nên đọc như thước đo tương đối.
>
> `[Chuyền mic sang Như Bảo]` Vậy sau khi các lỗi vừa nêu đã được con người sửa tối thiểu, 20 chương trình này chạy nhanh đến đâu, có thực sự mở rộng lên 20 lõi hay 12 nút không, và thế hệ LLM mới nhất như **Gemini 4 Hydrogen** đã khắc phục được những điểm yếu này chưa? Em xin mời bạn Như Bảo trình bày Phần 4."

---

# PHẦN 4 — NGUYỄN NHƯ BẢO (`Slide 17 → Slide 21`, ~6,5 phút)

### Slide 17 — Khả năng mở rộng trên 1 nút (Hình 5, 1–20 lõi) *(~1 phút 15 giây)*
`[Nhận mic, chuyển Slide 17 — chỉ lần lượt 4 hình con (a), (b), (c), (d)]`

> "Cảm ơn bạn Dương. Em là Nguyễn Như Bảo, xin trình bày Phần 4 về **Hiệu năng mở rộng, đối chứng thực nghiệm Gemini 4 và các khuyến nghị thực hành**.
>
> Slide 17 chiếu toàn cỡ **Hình 5**: khả năng mở rộng trên 1 nút 20 lõi Xeon Gold 6148 theo đơn vị **`pixel updates per second`** — càng cao càng nhanh và càng dốc đều lên thì mở rộng càng tốt.
>
> Khi đọc Hình 5, có **một điểm cực kỳ quan trọng** cần chú ý để không bị đánh lừa bởi mắt thường — đó là **hai kiểu đường phẳng nằm ngang hoàn toàn trái ngược nhau**:
> - **Kiểu 1 — Đường phẳng nằm CAO**, như 3 đường ChatGPT-4, Claude và LLaMA ở Hình **(b) Parallel algorithms**, hay đường LLaMA ở Hình **(c) Coroutines**: đây là **LỖI bỏ qua cờ `-t`**, luôn dùng trọn 20 lõi ngay cả khi yêu cầu 1 lõi (chút nữa phần demo cuối bài sẽ tái hiện sống động đúng đường phẳng này!). Riêng ở hình (b), chỉ có **ChatGPT-5** dùng đúng `tbb::global_control` nên tăng tuyến tính, nhưng vẫn chậm hơn mã con người `Human` (trái tim xanh dương) hơn 2 lần.
> - **Kiểu 2 — Đường phẳng nằm SÁT TRỤC `0`**, như các đường ở Hình **(a) Async** và **(d) OpenMP**: đây **KHÔNG phải lỗi**, mà vì thang trục dọc của hình (a) và (d) là **`×10⁹`** — lớn gấp 100 lần thang `×10⁷` của (b) và (c) — nên các đường tăng đều ở mức `10⁷` bị nén sát xuống đáy! *(Nhóm cũng ghi chú một chi tiết đối chiếu: văn bản gốc nói ChatGPT-5 thắng ở OpenMP nhưng Hình 5d gốc lại vẽ ký hiệu ô vuông của ChatGPT-4 — nhiều khả năng là nhầm nhãn legend.)*"

---

### Slide 18 — Mở rộng phân tán (1–12 nút) & So sánh mã con người *(~1 phút 15 giây)*
`[Chuyển Slide 18 — chỉ vào đoạn gãy khúc 2→4 trên Hình 6 bên trái, rồi sang Bảng 10 bên phải]`

> "Bước sang **Hình 6** trên Slide 18 — mở rộng phân tán **MPI+OpenMP** từ 1 đến 12 nút trên ảnh cực lớn `12000 × 80000`, vẽ theo thang **$\log_2$** ở cả hai trục.
>
> Có ba điều rất đáng chú ý:
> 1. Sau khi sửa hết lỗi thực thi, cả 4 LLM đều mở rộng được — nhóm OpenAI (ChatGPT-4/5) nhanh hơn nhóm Claude/LLaMA khoảng 2 lần.
> 2. Tuy nhiên, **đường màu xanh dương có hình trái tim của mã con người (`Human [5]` — từ sách *Parallel C++*) dẫn đầu tuyệt đối** và tăng thẳng tắp đều đặn trên thang log-log.
> 3. Đặc biệt, thầy và các bạn nhìn vào đoạn **`2 → 4` nút**: **cả 4 đường LLM đều bị chững nằm ngang**, còn mã con người vẫn đi lên đẹp! Nguyên nhân toán học rất trực quan: tập Mandelbrot **đối xứng qua trục thực $y = 0$**. Khi chia tĩnh ảnh thành 2 dải trên/dưới cho 2 nút, tải hai nút bằng nhau tuyệt đối. Nhưng khi chia tĩnh thành **4 dải**, thì **2 dải giữa ôm gần trọn toàn bộ phần ruột tập nặng nhất**, còn 2 dải rìa rất nhẹ — khiến nút giữa trở thành cổ chai chặn toàn bộ hệ thống trước `MPI_Gather`!
>
> Tổng kết lại ở **Bảng 10** bên phải: LLM có thể ngang hoặc vượt mã sách giáo khoa ở các mẫu quen thuộc (Async, OpenMP), nhưng **thua rõ rệt ở các mô hình đòi hỏi điều phối tinh vi** như Intel TBB, C++20 coroutine và đặc biệt là phân vùng MPI."

---

### Slide 19 — Bổ sung thực nghiệm: Kiểm chứng Gemini 4 Hydrogen *(~1 phút 15 giây)*
`[Chuyển Slide 19 — chỉ Hình 7 bên trái và Bảng 11 bên phải]`

> "Vì chính tác giả bài báo gốc ở phần Outlook đã đề xuất cần kiểm chứng thêm dòng **Google Gemini**, nhóm em đã thực hiện một thực nghiệm đối chứng độc lập trên **Gemini 4 Hydrogen** (chế độ *Effort: High*) bằng **đúng nguyên văn 5 prompt P1–P3**, chấm thẳng **mã lần sinh đầu tiên với 0 dòng chỉnh sửa**.
>
> Nhóm tách biệt hoàn toàn bảng này khỏi Bảng 6 trên cụm `rostam` vì chạy trên máy cục bộ Windows 12 luồng với MinGW-W64 GCC.
>
> Kết quả ở Hình 7 và Bảng 11 cho thấy một **bước nhảy rất ấn tượng so với thế hệ 2025**:
> - Cả 4 biến thể bộ nhớ chia sẻ biên dịch **0 lỗi, 0 cảnh báo** (`-Wall -Wextra`) và xuất 4 ảnh P4 rõ biên fractal ngay lần đầu — hết sạch lỗi ảnh đen P4/P5.
> - **C++20 Coroutines:** tự xây `ThreadPool` bằng `std::jthread` kết hợp **`std::latch`**, triệt tiêu hoàn toàn lỗi treo `done()` của Claude và double-free của LLaMA, đạt tăng tốc **`10,50×`**.
> - **C++17 `par_algo`:** biết tự dùng `__has_include(<tbb/global_control.h>)` gọi đúng API TBB, tự in cảnh báo nếu thiếu TBB, và còn tự thêm cắt tỉa hình tim + bóng chu kỳ 2.
> - **MPI+OpenMP** (kiểm duyệt tĩnh): vượt qua đủ danh mục kiểm tra — dùng `MPI_THREAD_FUNNELED`, chia **block-cyclic** theo `-p` để tránh cú chững `2 → 4` nút, dùng `MPI_Gatherv` và đặt `MPI_Wtime()` sau khi gom."

---

### Slide 20 — Mở rộng 1 nút của Gemini 4 theo `pixel updates/s` *(~1 phút)*
`[Chuyển Slide 20 — chỉ Hình 8 và 3 hộp nhận xét bên dưới]`

> "Để đặt Gemini 4 về đúng hệ quy chiếu của bài báo gốc, Slide 20 vẽ Hình 8 theo **`×10⁷ pixel updates/s`** (trái) và **Speedup tương đối** (phải) trên 12 luồng, đối chiếu với mốc cục bộ `mandel_omp.cpp`.
>
> Có ba điểm sáng rất rõ:
> 1. **Cả 3 biến thể đa luồng đều mở rộng tuyến tính rất sạch:** OpenMP đạt **`11,23×`**, async **`10,56×`**, coroutine **`10,50×`** — ngang và nhỉnh hơn mốc `mandel_omp` (`10,55×`).
> 2. **Tầm quan trọng của quy đổi `px/s`:** nếu chỉ nhìn thời gian chạy bằng giây, `openmp.cpp` (`0,130s`) tưởng chậm hơn `coroutine` (`0,112s`); nhưng quy về thông lượng `px/s`, OpenMP lại dẫn đầu (`3,23×10⁷`) vì nó xử lý ảnh `2048×2048` — gấp đôi số điểm ảnh!
> 3. **Ảnh hưởng của khung tọa độ phức:** mốc `mandel_omp` (`5,36×10⁷`) nằm cao hơn không phải vì code Gemini 4 kém hơn, mà vì prompt P1/P2 không khóa tọa độ: `mandel_omp` quét diện tích mặt phẳng phức rộng **`16,0`** (nhiều điểm xa tập thoát rất sớm), còn `openmp.cpp` phủ **`9,0`** và `async.cpp` phóng sát vào ruột với diện tích chỉ **`5,06`**. Điều này càng khẳng định phải cố định tọa độ trong prompt khi benchmark!"

---

### Slide 21 — Kết luận, 5 khuyến nghị thực hành & Hướng phát triển *(~1 phút 10 giây)*
`[Chuyển Slide 21]`

> "Khép lại phần phân tích lý thuyết và số liệu, Slide 21 đúc kết thông điệp trung tâm: **LLM hiện đã là trợ lý sinh bản nháp HPC rất hiệu quả** — và các mô hình thế hệ 2026 như Gemini 4 đã tiến bộ vượt bậc — **nhưng vẫn chưa thể thay thế kỹ sư HPC** ở khâu kiểm duyệt ngữ cảnh thực thi, tài nguyên và tối ưu hiệu năng.
>
> Nhóm rút ra **5 khuyến nghị thực dụng** khi dùng LLM viết mã song song:
> 1. Luôn coi mã LLM là bản nháp: bật `-Wall -Wextra`, test dữ liệu nhỏ trước.
> 2. **Đo khả năng mở rộng thay vì tin vào sự tồn tại của cờ `-t`**, để xác minh đúng backend TBB hay OpenMP.
> 3. Soát kỹ **Coroutine** (`final_suspend`, quyền sở hữu frame) và **MPI** (`MPI_Gatherv`, đặt timer sau gather).
> 4. Luôn kiểm tra header và mở ảnh/dữ liệu đầu ra trực quan (tránh lỗi P4/P5 im lặng).
> 5. Viết prompt rõ ràng các ràng buộc phi chức năng: độ phân giải, miền tọa độ phức, chuẩn C++, loại trừ I/O và yêu cầu phân vùng việc.
>
> Về hướng phát triển tiếp theo: cần mở rộng đánh giá sang các bài toán có **truyền thông và phụ thuộc dữ liệu dày đặc** như stencil trao đổi halo, FFT song song hay phần tử hữu hạn (FEM); lặp nhiều lần sinh để đánh giá thống kê, cũng như khảo sát các quy trình **Agentic Coding** tự biên dịch – sửa lỗi trong các nghiên cứu mới năm 2026.
>
> `[Chuyền mic lại cho Quang Anh]` Và để kết thúc bài trình bày một cách trực quan nhất — kiểm chứng tận mắt ngay trên máy tính tại lớp cả tốc độ OpenMP, hiện tượng phân bố tải không đều `static` vs `dynamic`, lẫn đường phẳng kinh điển của lỗi bỏ qua `-t` — em xin mời bạn Quang Anh thực hiện **phần Demo trực tiếp** trước khi nhóm mở Hỏi – Đáp ạ!"

---

# PHẦN 5 — DEMO TRỰC TIẾP CHỐT BÀI & MỞ Q&A — NGUYỄN QUANG ANH + CẢ NHÓM (`Slide 22 → Slide 23`, ~3,5 phút)

### Slide 22 — Demo tương tác trực tiếp (`Demo/interactive.py`) *(~3 phút)*
`[Nhận mic, chuyển Slide 22 — Alt+Tab sang cửa sổ PowerShell đã mở sẵn tại thư mục Demo/]`

> "Cảm ơn bạn Bảo. Để khép lại bài báo cáo trước khi bước vào phần Hỏi – Đáp, em xin chạy trực tiếp chương trình demo tương tác `python interactive.py` ngay tại đây để thầy và các bạn kiểm chứng sống động 3 hiện tượng quan trọng nhất mà cả bốn phần vừa trình bày."

`[Chạy Menu 1 — Tuần tự vs OpenMP, nhấn Enter dùng mặc định 800×600, 300 vòng, -t 8]`

> `[Tương tác lớp]` "Đầu tiên là **Menu 1**: so sánh bản tuần tự và bản OpenMP dùng chung hàm tính trong `mandel.h`, đo lặp 3 lần lấy trung bình và đã loại trừ I/O. Đố các bạn chạy 8 luồng trên máy này nhanh hơn bản tuần tự khoảng mấy lần ạ? `[Chờ kết quả hiện ra]`... Vâng, chúng ta thấy speedup đạt khoảng *[đọc đúng con số thực tế trên màn hình]* lần, thời gian tính giảm rất rõ rệt!"

`[Nếu dư giờ, chạy nhanh Menu 5 — gõ omp để mở mandel_view.png rồi đóng ảnh]`

> "Em mở nhanh **Menu 5** để xác minh ảnh đầu ra: bản tuần tự và bản OpenMP cho ảnh Mandelbrot khớp nhau từng pixel."

`[Chạy Menu 3 — So sánh static / dynamic / guided, nhập 400 300 1000, chunk 0, 8 luồng]`

> "Tiếp theo là **Menu 3**, minh họa trực tiếp hiện tượng phân bố tải không đều mà Phần 1 và Phần 4 đã giải thích: cùng 8 luồng, cùng `1000` vòng lặp, đổi giữa 3 chiến lược lập lịch `static`, `dynamic` và `guided` của OpenMP. `[Chờ số hiện lên]` Thầy và các bạn thấy ngay: **`dynamic` và `guided` nhanh hơn hẳn `static`** vì các luồng ở vùng xa tập làm xong sớm tự động quay lại gánh tiếp các hàng nặng ở vùng sát biên và ruột tập thay vì ngồi chờ!"

`[Chạy Menu 4 — Chế độ LỖI --ignore-t]`

> "Và cuối cùng là khoảnh khắc chốt hạ — **Menu 4**: tái hiện đúng loại lỗi im lặng kinh điển trên Hình 5b và 5c của bài báo. Chương trình vẫn biên dịch sạch, vẫn nhận cờ `-t 1, 2, 4, 8, 12`, nhưng bên trong bật `--ignore-t` để **bỏ qua `-t`** và luôn chạy trọn 12 luồng.
>
> `[Chỉ vào biểu đồ speedup.png vừa bật lên]` Mọi người nhìn lên biểu đồ: đường màu xanh là bản đúng, tăng tốc đều theo `-t`; còn **đường đỏ của bản lỗi nằm phẳng ngang hoàn toàn** — giống hệt các đường phẳng ở Hình 5b của ChatGPT-4, Claude và LLaMA! Đây cũng là minh họa rõ nhất cho Khuyến nghị số 2 của nhóm: **đừng bao giờ tin vào sự tồn tại của cờ `-t` mà phải luôn đo khả năng mở rộng thực tế!**"

---

### Slide 23 — Cảm ơn & Mở Hỏi – Đáp (Q&A) *(~20 giây)*
`[Alt+Tab quay lại Slide, chuyển Slide 23 — cả 4 thành viên cùng đứng hướng về thầy và lớp]`

> "Trên đây là toàn bộ phần trình bày và demo trực tiếp của nhóm về đề tài đánh giá năng lực sinh mã C++ hiện đại và MPI+OpenMP của các mô hình LLM. Nhóm chúng em xin chân thành cảm ơn thầy và các bạn đã lắng nghe, và rất mong nhận được ý kiến góp ý cũng như các câu hỏi phản biện từ thầy và lớp ạ!"
