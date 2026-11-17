#include <cstdio>
typedef long long i64;

i64 isqrt(i64 n);

i64 isqrt(i64 n) {
    if (n < 2) {
        return n;
    }
    i64 x = n;
    i64 y = (x + 1) / 2;
    while (y < x) {
        x = y;
        y = (x + n / x) / 2;
    }
    return x;
}
int main() {
    i64 s = 0;
    for (i64 i = 0; i < 100000; i++) {
        s = s + isqrt(i * 1000);
    }
    printf("%s %lld\n", "isqrt", s);
}
