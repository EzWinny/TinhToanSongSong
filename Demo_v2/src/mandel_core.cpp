#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <omp.h>
#include <string>
#include <vector>

struct Config {
    int width = 1000;
    int height = 750;
    int max_iter = 400;
    int threads = 1;
    double center = -0.75;
    double scale = 3.0;
    std::string schedule = "dynamic";
    int chunk = 4;
    bool ignore_t = false;
    bool bad_p4 = false;
    std::string out_path = "";
};

static Config parse_args(int argc, char** argv) {
    Config c;
    for (int i = 1; i < argc; ++i) {
        std::string a = argv[i];
        if (a == "--ignore-t") { c.ignore_t = true; continue; }
        if (a == "--bad-p4")   { c.bad_p4 = true; continue; }
        if (i + 1 >= argc) break;
        std::string v = argv[++i];
        if (a == "-t") c.threads = std::stoi(v);
        else if (a == "-w") c.width = std::stoi(v);
        else if (a == "-h") c.height = std::stoi(v);
        else if (a == "-i") c.max_iter = std::stoi(v);
        else if (a == "-s") c.schedule = v;
        else if (a == "-b") c.chunk = std::stoi(v);
        else if (a == "-o") c.out_path = v;
    }
    if (c.threads < 1) c.threads = 1;
    if (c.width < 1) c.width = 1;
    if (c.height < 1) c.height = 1;
    if (c.max_iter < 1) c.max_iter = 1;
    if (c.chunk < 0) c.chunk = 0;
    return c;
}

static inline int escape_iter(double cr, double ci, int max_iter) {
    double zr = 0.0, zi = 0.0;
    int n = 0;
    while (n < max_iter && zr * zr + zi * zi <= 4.0) {
        double t = zr * zr - zi * zi + cr;
        zi = 2.0 * zr * zi + ci;
        zr = t;
        ++n;
    }
    return n;
}

int main(int argc, char** argv) {
    Config c = parse_args(argc, argv);

    int actual_threads = c.ignore_t ? omp_get_num_procs() : c.threads;
    omp_set_num_threads(actual_threads);

    omp_sched_t sched = omp_sched_dynamic;
    if (c.schedule == "static") sched = omp_sched_static;
    else if (c.schedule == "guided") sched = omp_sched_guided;
    omp_set_schedule(sched, c.chunk);

    std::vector<uint8_t> img(static_cast<size_t>(c.width) * c.height);
    const double step = c.scale / std::min(c.width, c.height);

    auto t0 = std::chrono::steady_clock::now();
    #pragma omp parallel for schedule(runtime)
    for (int y = 0; y < c.height; ++y) {
        double ci = (y - c.height / 2.0) * step;
        for (int x = 0; x < c.width; ++x) {
            double cr = c.center + (x - c.width / 2.0) * step;
            int it = escape_iter(cr, ci, c.max_iter);
            // Nen trang (255), ruot tap Mandelbrot den (0) de de nhin
            img[static_cast<size_t>(y) * c.width + x] =
                static_cast<uint8_t>(255 - (255 * it) / c.max_iter);
        }
    }
    auto t1 = std::chrono::steady_clock::now();
    double sec = std::chrono::duration<double>(t1 - t0).count();

    if (!c.out_path.empty()) {
        std::ofstream out(c.out_path, std::ios::binary);
        if (c.bad_p4) {
            // Tai hien dung loi LLaMA: tinh mang muc xam 8-bit kieu P5
            // nhung lai ghi nham header P4 (PBM nhi phan 1 bit/pixel)!
            out << "P4\n" << c.width << " " << c.height << "\n";
        } else {
            out << "P5\n" << c.width << " " << c.height << "\n255\n";
        }
        out.write(reinterpret_cast<const char*>(img.data()),
                  static_cast<std::streamsize>(img.size()));
    }

    double pixels = static_cast<double>(c.width) * c.height;
    double throughput = (sec > 0.0) ? (pixels / sec) : 0.0;
    std::cout << std::fixed << std::setprecision(6)
              << "req=" << c.threads
              << " threads=" << omp_get_max_threads()
              << " time=" << sec
              << " throughput=" << throughput
              << " format=" << (c.bad_p4 ? "P4_BUG" : "P5_OK")
              << "\n";
    return 0;
}
