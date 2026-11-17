#include <cstdio>
typedef long long i64;

i64 gcd(i64 a0, i64 b0);

i64 gcd(i64 a0, i64 b0) {
    i64 a = a0;
    i64 b = b0;
    while (b != 0) {
        const i64 t = a % b;
        a = b;
        b = t;
    }
    return a;
}
int main() {
    i64 s = 0;
    for (i64 i = 1; i < 300; i++) {
        for (i64 j = 1; j < 300; j++) {
            s = s + gcd(i, j);
        }
    }
    printf("%s %lld\n", "gcd", s);
}
