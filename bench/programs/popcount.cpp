#include <cstdio>
typedef long long i64;

i64 bits(i64 x0);

i64 bits(i64 x0) {
    i64 x = x0;
    i64 c = 0;
    while (x != 0) {
        x = (x & (x - 1));
        c = c + 1;
    }
    return c;
}
int main() {
    i64 s = 0;
    for (i64 i = 0; i < 200000; i++) {
        s = s + bits(i);
    }
    printf("%s %lld\n", "popcount", s);
}
