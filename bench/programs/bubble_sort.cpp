#include <cstdio>
typedef long long i64;

void fill(i64* p, i64 n, i64 seed0);
i64 checksum(i64* p, i64 n);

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
int main() {
    i64 a[400] = {0};
    fill(a, 400, 42);
    for (i64 i = 0; i < 400; i++) {
        for (i64 j = 0; j < 399 - i; j++) {
            if (a[j] > a[j + 1]) {
                const i64 t = a[j];
                a[j] = a[j + 1];
                a[j + 1] = t;
            }
        }
    }
    printf("%s %lld\n", "bubble_sort", checksum(a, 400));
}
