#include <cstdio>
typedef long long i64;

i64 rev(i64 x0);

i64 rev(i64 x0) {
    i64 x = x0;
    i64 r = 0;
    while (x > 0) {
        r = r * 10 + x % 10;
        x = x / 10;
    }
    return r;
}
int main() {
    i64 c = 0;
    for (i64 i = 1; i < 100000; i++) {
        if (rev(i) == i) {
            c = c + 1;
        }
    }
    printf("%s %lld\n", "palindromes", c);
}
