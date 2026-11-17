#include <cstdio>
typedef long long i64;

i64 ndiv(i64 n);

i64 ndiv(i64 n) {
    i64 c = 0;
    i64 d = 1;
    while (d * d <= n) {
        if (n % d == 0) {
            if (d * d == n) {
                c = c + 1;
            } else {
                c = c + 2;
            }
        }
        d = d + 1;
    }
    return c;
}
int main() {
    i64 t = 1;
    i64 i = 1;
    while (ndiv(t) <= 150) {
        i = i + 1;
        t = t + i;
    }
    printf("%s %lld\n", "triangle_divisors", t);
}
