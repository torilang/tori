#include <cstdio>
typedef long long i64;

i64 bsearch(i64* p, i64 n, i64 key);

i64 bsearch(i64* p, i64 n, i64 key) {
    i64 lo = 0;
    i64 hi = n - 1;
    while (lo <= hi) {
        const i64 mid = (lo + hi) / 2;
        if (p[mid] == key) {
            return mid;
        } else if (p[mid] < key) {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return -1;
}
int main() {
    i64 a[10000] = {0};
    for (i64 i = 0; i < 10000; i++) {
        a[i] = i * 3;
    }
    i64 found = 0;
    for (i64 k = 0; k < 30000; k++) {
        if (bsearch(a, 10000, k) >= 0) {
            found = found + 1;
        }
    }
    printf("%s %lld\n", "binary_search", found);
}
