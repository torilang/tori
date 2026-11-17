#include <cstdio>
typedef long long i64;

i64 fib(i64 n);

i64 fib(i64 n) {
    if (n < 2) {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}
int main() {
    i64 s = 0;
    for (i64 i = 0; i < 25; i++) {
        s = s + fib(i);
    }
    printf("%s %lld\n", "fib_rec", s);
}
