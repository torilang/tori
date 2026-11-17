#include <cstdio>
typedef long long i64;

int main() {
    i64 a[300] = {0};
    i64 b[300] = {0};
    i64 dp[90601] = {0};
    for (i64 i = 0; i < 300; i++) {
        a[i] = (i * 7) % 13;
        b[i] = (i * 11) % 13;
    }
    for (i64 i = 1; i < 301; i++) {
        for (i64 j = 1; j < 301; j++) {
            if (a[i - 1] == b[j - 1]) {
                dp[i * 301 + j] = dp[(i - 1) * 301 + j - 1] + 1;
            } else if (dp[(i - 1) * 301 + j] > dp[i * 301 + j - 1]) {
                dp[i * 301 + j] = dp[(i - 1) * 301 + j];
            } else {
                dp[i * 301 + j] = dp[i * 301 + j - 1];
            }
        }
    }
    printf("%s %lld\n", "lcs", dp[300 * 301 + 300]);
}
