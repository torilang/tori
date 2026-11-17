#include <cstdio>
typedef long long i64;

int main() {
    i64 comp[50000] = {0};
    i64 count = 0;
    for (i64 i = 2; i < 50000; i++) {
        if (comp[i] == 0) {
            count = count + 1;
            i64 j = i * i;
            while (j < 50000) {
                comp[j] = 1;
                j = j + i;
            }
        }
    }
    printf("%s %lld\n", "sieve", count);
}
