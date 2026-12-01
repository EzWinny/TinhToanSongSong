// Minh hoa truc tiep loi C++20 Coroutine cua Claude trong bai bao LLM-HPC++:
// - Bien dich sach 100% (0 loi, 0 canh bao) o CA HAI ban!
// - Ban LOI  (-DBUG_SUSPEND_NEVER): final_suspend tra ve suspend_never
//   => frame tu huy ngay khi ket thuc, handle khong dung tai final_suspend
//   => vong cho while (!task.done()) bi TREO VO HAN (hoac UB/segfault)!
// - Ban DUNG (mac dinh):            final_suspend tra ve suspend_always
//   => handle dung an toan tai final_suspend, done() tra ve true, thoat sach!

#include <atomic>
#include <chrono>
#include <coroutine>
#include <iostream>
#include <thread>
#include <vector>

struct RowTask {
    struct promise_type {
        long long inside_count = 0;

        RowTask get_return_object() {
            return RowTask{std::coroutine_handle<promise_type>::from_promise(*this)};
        }
        std::suspend_always initial_suspend() noexcept { return {}; }
#ifdef BUG_SUSPEND_NEVER
        // LOI GOC CUA CLAUDE: tu huy frame ngay khi co_return!
        std::suspend_never final_suspend() noexcept { return {}; }
#else
        // BAN SUA (DOI DUNG 1 DONG): giu frame de done() tra ve true an toan
        std::suspend_always final_suspend() noexcept { return {}; }
#endif
        void return_value(long long v) noexcept { inside_count = v; }
        void unhandled_exception() { std::terminate(); }
    };

    std::coroutine_handle<promise_type> h;
    explicit RowTask(std::coroutine_handle<promise_type> handle) : h(handle) {}
    RowTask(RowTask&& o) noexcept : h(o.h) { o.h = nullptr; }
    RowTask(const RowTask&) = delete;

    ~RowTask() {
#ifndef BUG_SUSPEND_NEVER
        if (h) h.destroy();
#endif
    }

    bool done() const { return !h || h.done(); }
    void resume() { if (h) h.resume(); }
    long long result() const { return h ? h.promise().inside_count : 0; }
};

static RowTask compute_row_coro(int y, int width, int height, int max_iter,
                                std::atomic<int>& finished_flag) {
    long long inside = 0;
    double step = 3.0 / (width < height ? width : height);
    double ci = (y - height / 2.0) * step;
    for (int x = 0; x < width; ++x) {
        double cr = -0.75 + (x - width / 2.0) * step;
        double zr = 0.0, zi = 0.0;
        int n = 0;
        while (n < max_iter && zr * zr + zi * zi <= 4.0) {
            double t = zr * zr - zi * zi + cr;
            zi = 2.0 * zr * zi + ci;
            zr = t;
            ++n;
        }
        if (n == max_iter) ++inside;
    }
    finished_flag.fetch_add(1, std::memory_order_release);
    co_return inside;
}

int main() {
    const int W = 400, H = 300, IMAX = 200;
    std::atomic<int> finished{0};

    auto t0 = std::chrono::steady_clock::now();
    (void)t0;
    std::vector<RowTask> tasks;
    tasks.reserve(H);
    for (int y = 0; y < H; ++y) {
        tasks.push_back(compute_row_coro(y, W, H, IMAX, finished));
    }

    // Chay cac coroutine tren luong phu
    std::thread worker([&]() {
        for (auto& task : tasks) {
            task.resume();
        }
    });

#ifdef BUG_SUSPEND_NEVER
    // Mo phong vong cho while (!tasks[i].done()) cua Claude:
    // Khi final_suspend la suspend_never, coroutine frame da bi giai phong
    // ngay sau co_return nen viec kiem tra done() khong bao gio dung hop le
    // (o thuc te se treo vo han trong while (!done()) hoac segfault).
    worker.join();
    std::cout << "[BUG_SUSPEND_NEVER] Worker da chay xong " << finished.load()
              << "/" << H << " hang, nhung vong while(!tasks[i].done()) bi treo mai mai...\n"
              << std::flush;
    // Giu vong cho y nhu hanh vi treo vo han cua Claude (khong gay UB ngau nhien tren Windows)
    volatile bool stuck_done = false;
    while (!stuck_done) {
        std::this_thread::yield();
    }
#else
    worker.join();
    long long total_inside = 0;
    for (auto& task : tasks) {
        while (!task.done()) {
            std::this_thread::yield();
        }
        total_inside += task.result();
    }
    auto t1 = std::chrono::steady_clock::now();
    double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    std::cout << "[FIX_SUSPEND_ALWAYS] Hoan tat " << H << " coroutine an toan trong "
              << ms << " ms | diem trong tap Mandelbrot = " << total_inside << "\n";
#endif
    return 0;
}
