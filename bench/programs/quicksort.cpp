#include <cstdio>
typedef long long i64;

void fill(i64* p, i64 n, i64 seed0);
i64 checksum(i64* p, i64 n);
void qsort(i64* p, i64 lo, i64 hi);

void fill(i64* p, i64 n, i64 seed0) {
    i64 seed = seed0;
    for (i64 i = 0; i < n; i++) {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        p[i] = seed % 10000;
    }
}
i64 checksum(i64* p, i64 n) {
    i64 s = 0;
    for (i64 i = 0; i < n; i++) {
        s = (s * 31 + p[i]) % 1000000007;
    }
    return s;
}
void qsort(i64* p, i64 lo, i64 hi) {
    if (lo >= hi) {
        return;
    }
    const i64 pivot = p[(lo + hi) / 2];
    i64 i = lo;
    i64 j = hi;
    while (i <= j) {
        while (p[i] < pivot) {
            i = i + 1;
        }
        while (p[j] > pivot) {
            j = j - 1;
        }
        if (i <= j) {
            const i64 t = p[i];
            p[i] = p[j];
            p[j] = t;
            i = i + 1;
            j = j - 1;
        }
    }
    qsort(p, lo, j);
    qsort(p, i, hi);
}
int main() {
    i64 a[5000] = {0};
    fill(a, 5000, 99);
    qsort(a, 0, 4999);
    printf("%s %lld\n", "quicksort", checksum(a, 5000));
}
