#include <cstdio>
typedef long long i64;

int main() {
    i64 text[1000] = {0};
    for (i64 i = 0; i < 1000; i++) {
        text[i] = 97 + (i * 13) % 26;
    }
    for (i64 pass = 0; pass < 50; pass++) {
        for (i64 i = 0; i < 1000; i++) {
            text[i] = 97 + (text[i] - 97 + 3) % 26;
        }
    }
    i64 h = 0;
    for (i64 i = 0; i < 1000; i++) {
        h = (h * 131 + text[i]) % 1000000007;
    }
    printf("%s %lld\n", "caesar", h);
}
