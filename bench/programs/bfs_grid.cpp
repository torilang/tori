#include <cstdio>
typedef long long i64;

int main() {
    i64 wall[1600] = {0};
    i64 dist[1600] = {0};
    i64 queue[1600] = {0};
    for (i64 i = 0; i < 1600; i++) {
        dist[i] = -1;
        if ((i * 7919) % 11 == 0 && i != 0 && i != 1599) {
            wall[i] = 1;
        }
    }
    i64 head = 0;
    i64 tail = 0;
    queue[tail] = 0;
    tail = tail + 1;
    dist[0] = 0;
    while (head < tail) {
        const i64 cur = queue[head];
        head = head + 1;
        const i64 cx = cur % 40;
        const i64 cy = cur / 40;
        for (i64 d = 0; d < 4; d++) {
            i64 nx = cx;
            i64 ny = cy;
            if (d == 0) {
                nx = cx + 1;
            } else if (d == 1) {
                nx = cx - 1;
            } else if (d == 2) {
                ny = cy + 1;
            } else {
                ny = cy - 1;
            }
            if (nx >= 0 && nx < 40 && ny >= 0 && ny < 40) {
                const i64 nb = ny * 40 + nx;
                if (wall[nb] == 0 && dist[nb] < 0) {
                    dist[nb] = dist[cur] + 1;
                    queue[tail] = nb;
                    tail = tail + 1;
                }
            }
        }
    }
    printf("%s %lld %lld\n", "bfs_grid", dist[1599], tail);
}
