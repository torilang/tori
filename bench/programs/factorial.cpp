#include <cstdio>
typedef long long i64;

int main() {
    i64 f = 1;
    for (i64 i = 1; i < 100001; i++) {
        f = (f * i) % 1000000007;
    }
    printf("%s %lld\n", "factorial", f);
}
