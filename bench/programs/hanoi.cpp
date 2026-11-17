#include <cstdio>
typedef long long i64;

i64 hanoi(i64 n, i64 src, i64 dst, i64 via);

i64 hanoi(i64 n, i64 src, i64 dst, i64 via) {
    if (n == 0) {
        return 0;
    }
    return hanoi(n - 1, src, via, dst) + 1 + hanoi(n - 1, via, dst, src);
}
int main() {
    printf("%s %lld\n", "hanoi", hanoi(18, 1, 3, 2));
}
