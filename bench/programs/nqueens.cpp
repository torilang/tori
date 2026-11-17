#include <cstdio>
typedef long long i64;

i64 safe(i64* q, i64 row, i64 col);
i64 solve(i64* q, i64 row, i64 n);

i64 safe(i64* q, i64 row, i64 col) {
    for (i64 r = 0; r < row; r++) {
        const i64 c = q[r];
        if (c == col || c - col == row - r || col - c == row - r) {
            return 0;
        }
    }
    return 1;
}
i64 solve(i64* q, i64 row, i64 n) {
    if (row == n) {
        return 1;
    }
    i64 total = 0;
    for (i64 col = 0; col < n; col++) {
        if (safe(q, row, col) == 1) {
            q[row] = col;
            total = total + solve(q, row + 1, n);
        }
    }
    return total;
}
int main() {
    i64 q[16] = {0};
    printf("%s %lld\n", "nqueens", solve(q, 0, 8));
}
