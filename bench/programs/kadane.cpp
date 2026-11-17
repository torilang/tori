#include <cstdio>
typedef long long i64;

int main() {
    i64 a[5000] = {0};
    i64 seed = 3;
    for (i64 i = 0; i < 5000; i++) {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        a[i] = seed % 201 - 100;
    }
    i64 best = a[0];
    i64 cur = 0;
    for (i64 i = 0; i < 5000; i++) {
        cur = cur + a[i];
        if (cur > best) {
            best = cur;
        }
        if (cur < 0) {
            cur = 0;
        }
    }
    printf("%s %lld\n", "kadane", best);
}
