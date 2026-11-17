#include <cstdio>
typedef long long i64;

i64 dsum(i64 x0);

i64 dsum(i64 x0) {
    i64 x = x0;
    i64 s = 0;
    while (x > 0) {
        s = s + x % 10;
        x = x / 10;
    }
    return s;
}
int main() {
    i64 t = 0;
    for (i64 i = 0; i < 200000; i++) {
        t = t + dsum(i);
    }
    printf("%s %lld\n", "digit_sum", t);
}
