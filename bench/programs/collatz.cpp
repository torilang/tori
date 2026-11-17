#include <cstdio>
typedef long long i64;

i64 steps(i64 n0);

i64 steps(i64 n0) {
    i64 n = n0;
    i64 s = 0;
    while (n != 1) {
        if (n % 2 == 0) {
            n = n / 2;
        } else {
            n = 3 * n + 1;
        }
        s = s + 1;
    }
    return s;
}
int main() {
    i64 best = 0;
    i64 arg = 0;
    for (i64 i = 1; i < 30000; i++) {
        const i64 s = steps(i);
        if (s > best) {
            best = s;
            arg = i;
        }
    }
    printf("%s %lld %lld\n", "collatz", arg, best);
}
