#include <cstdio>
typedef long long i64;

int main() {
    i64 a = 0;
    i64 b = 1;
    for (i64 i = 0; i < 100000; i++) {
        const i64 t = (a + b) % 1000000007;
        a = b;
        b = t;
    }
    printf("%s %lld\n", "fib_iter", a);
}
