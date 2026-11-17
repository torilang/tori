#include <cstdio>
typedef long long i64;

int main() {
    i64 w[50] = {0};
    i64 v[50] = {0};
    i64 dp[1001] = {0};
    for (i64 i = 0; i < 50; i++) {
        w[i] = (i * 37) % 23 + 5;
        v[i] = (i * 53) % 31 + 10;
    }
    for (i64 i = 0; i < 50; i++) {
        i64 c = 1000;
        while (c >= w[i]) {
            const i64 cand = dp[c - w[i]] + v[i];
            if (cand > dp[c]) {
                dp[c] = cand;
            }
            c = c - 1;
        }
    }
    printf("%s %lld\n", "knapsack", dp[1000]);
}
