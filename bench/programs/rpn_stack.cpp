#include <cstdio>
typedef long long i64;

int main() {
    i64 st[64] = {0};
    i64 sp = 0;
    i64 acc = 0;
    i64 seed = 1;
    for (i64 i = 0; i < 20000; i++) {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        const i64 op = seed % 4;
        if (op == 0 || sp < 2) {
            st[sp] = seed % 100;
            sp = sp + 1;
        } else if (op == 1) {
            st[sp - 2] = (st[sp - 2] + st[sp - 1]) % 1000003;
            sp = sp - 1;
        } else if (op == 2) {
            st[sp - 2] = (st[sp - 2] * st[sp - 1]) % 1000003;
            sp = sp - 1;
        } else {
            acc = (acc + st[sp - 1]) % 1000003;
            sp = sp - 1;
        }
        if (sp >= 60) {
            sp = 0;
        }
    }
    printf("%s %lld %lld\n", "rpn_stack", acc, sp);
}
