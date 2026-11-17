#include <cstdio>
typedef long long i64;

int main() {
    i64 inside = 0;
    for (i64 py = 0; py < 60; py++) {
        for (i64 px = 0; px < 120; px++) {
            const i64 cx = px * 3000 / 120 - 2000;
            const i64 cy = py * 2400 / 60 - 1200;
            i64 x = 0;
            i64 y = 0;
            i64 k = 0;
            while (k < 100 && x * x + y * y < 4000000) {
                const i64 nx = (x * x - y * y) / 1000 + cx;
                y = 2 * x * y / 1000 + cy;
                x = nx;
                k = k + 1;
            }
            if (k == 100) {
                inside = inside + 1;
            }
        }
    }
    printf("%s %lld\n", "mandelbrot", inside);
}
