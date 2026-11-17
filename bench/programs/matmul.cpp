#include <cstdio>
typedef long long i64;

void matmul(i64* a, i64* b, i64* c, i64 n);

void matmul(i64* a, i64* b, i64* c, i64 n) {
    for (i64 i = 0; i < n; i++) {
        for (i64 j = 0; j < n; j++) {
            i64 s = 0;
            for (i64 k = 0; k < n; k++) {
                s = s + a[i * n + k] * b[k * n + j];
            }
            c[i * n + j] = s;
        }
    }
}
int main() {
    i64 a[2500] = {0};
    i64 b[2500] = {0};
    i64 c[2500] = {0};
    for (i64 i = 0; i < 2500; i++) {
        a[i] = i % 7;
        b[i] = i % 5;
    }
    matmul(a, b, c, 50);
    i64 tr = 0;
    for (i64 i = 0; i < 50; i++) {
        tr = tr + c[i * 51];
    }
    printf("%s %lld\n", "matmul", tr);
}
