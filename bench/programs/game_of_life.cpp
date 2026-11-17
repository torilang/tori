#include <cstdio>
typedef long long i64;

int main() {
    i64 g[400] = {0};
    i64 nx[400] = {0};
    g[21] = 1;
    g[42] = 1;
    g[60] = 1;
    g[61] = 1;
    g[62] = 1;
    for (i64 t = 0; t < 60; t++) {
        for (i64 y = 0; y < 20; y++) {
            for (i64 x = 0; x < 20; x++) {
                i64 c = 0;
                for (i64 dy = 0; dy < 3; dy++) {
                    for (i64 dx = 0; dx < 3; dx++) {
                        if (dy != 1 || dx != 1) {
                            const i64 yy = (y + dy + 19) % 20;
                            const i64 xx = (x + dx + 19) % 20;
                            c = c + g[yy * 20 + xx];
                        }
                    }
                }
                const i64 alive = g[y * 20 + x];
                if (c == 3 || (alive == 1 && c == 2)) {
                    nx[y * 20 + x] = 1;
                } else {
                    nx[y * 20 + x] = 0;
                }
            }
        }
        for (i64 i = 0; i < 400; i++) {
            g[i] = nx[i];
        }
    }
    i64 pop = 0;
    for (i64 i = 0; i < 400; i++) {
        pop = pop + g[i];
    }
    printf("%s %lld\n", "game_of_life", pop);
}
