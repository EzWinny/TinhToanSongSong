# Demo v2 — Bản trình diễn thử nghiệm bám sát 4 cổng kiểm định `LLM-HPC++`

Thư mục này **hoàn toàn độc lập** với `Demo/` ban đầu để nhóm chạy thử và so sánh trước khi chốt phương án thuyết trình.

## Cách chạy nhanh (PowerShell)

```powershell
cd Demo_v2
deactivate          # nếu đang ở trong (.venv)
python showcase.py
```

*(Hoặc chạy không cần gõ menu để test toàn bộ: `python showcase.py --run 1 2 3 4 5 --no-open`.)*

## So sánh nhanh `Demo/` (bản 1) vs `Demo_v2/` (bản 2)

| Tiêu chí | `Demo/` (Bản 1 — hiện tại) | `Demo_v2/` (Bản 2 — thử nghiệm) |
|---|---|---|
| Trọng tâm | Tuần tự vs OpenMP, `static/dynamic/guided`, lỗi `--ignore-t` | **Bám đúng 4 cổng bài báo:** lỗi `-t`, lỗi ảnh `P4/P5`, lỗi treo `C++20 Coroutine`, và **chạy live mã LLM thật (Gemini 4)** |
| Thao tác trên bục | Nhập lại kích thước/vòng lặp nhiều bước; phải tự mở `speedup.png` | **1 phím bấm là chạy** + **tự động mở biểu đồ/ảnh** lên màn chiếu |
| Hệ quy chiếu đồ thị | Chỉ vẽ `Speedup` | Vẽ song song **`×10⁷ pixel updates/s`** (đúng Hình 5 & Hình 8) + **`Speedup`** |
| Mã LLM thật | Chưa chạy trực tiếp trong menu | Biên dịch & chạy live **3 bản nguyên bản** của Gemini 4 (`async`, `coroutine`, `openmp`) |
| Rủi ro mạng / khóa ảnh | 0% mạng, chống `Errno 22` | 0% mạng, chống `Errno 22`, không sửa bất kỳ tệp nào trong `Demo/` |
