#include <cstdio>
typedef long long i64;

int main() {
    i64 found = 0;
    i64 total = 0;
    for (i64 n = 2; n < 10000; n++) {
        i64 s = 1;
        i64 d = 2;
        while (d * d <= n) {
            if (n % d == 0) {
                s = s + d;
                if (d * d != n) {
                    s = s + n / d;
                }
            }
            d = d + 1;
        }
        if (s == n) {
            found = found + 1;
            total = total + n;
        }
    }
    printf("%s %lld %lld\n", "perfect_numbers", found, total);
}
