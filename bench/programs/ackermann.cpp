#include <cstdio>
typedef long long i64;

i64 ack(i64 m, i64 n);

i64 ack(i64 m, i64 n) {
    if (m == 0) {
        return n + 1;
    }
    if (n == 0) {
        return ack(m - 1, 1);
    }
    return ack(m - 1, ack(m, n - 1));
}
int main() {
    printf("%s %lld %lld\n", "ackermann", ack(2, 300), ack(3, 6));
}
