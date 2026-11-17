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
    i64 a[600] = {0};
    fill(a, 600, 7);
    for (i64 i = 1; i < 600; i++) {
        const i64 x = a[i];
        i64 j = i - 1;
        while (j >= 0 && a[j] > x) {
            a[j + 1] = a[j];
            j = j - 1;
        }
        a[j + 1] = x;
    }
    printf("%s %lld\n", "insertion_sort", checksum(a, 600));
}
