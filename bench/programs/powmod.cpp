#include <cstdio>
typedef long long i64;

i64 powmod(i64 b0, i64 e0, i64 m);

i64 powmod(i64 b0, i64 e0, i64 m) {
    i64 b = b0 % m;
    i64 e = e0;
    i64 r = 1;
    while (e > 0) {
        if ((e & 1) == 1) {
            r = (r * b) % m;
        }
        b = (b * b) % m;
        e = (e >> 1);
    }
    return r;
}
int main() {
    i64 s = 0;
    for (i64 i = 1; i < 2000; i++) {
        s = (s + powmod(i, 1000000, 1000000007)) % 1000000007;
    }
    printf("%s %lld\n", "powmod", s);
}
