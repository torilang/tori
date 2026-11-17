#include <cstdio>
typedef long long i64;

int main() {
    i64 row[501] = {0};
    row[0] = 1;
    for (i64 n = 1; n < 501; n++) {
        i64 k = n;
        while (k > 0) {
            row[k] = (row[k] + row[k - 1]) % 1000000007;
            k = k - 1;
        }
    }
    printf("%s %lld\n", "pascal", row[250]);
}
