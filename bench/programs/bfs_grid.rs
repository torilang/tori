#![allow(warnings)]
fn main() {
    let mut wall = [0i64; 1600];
    let mut dist = [0i64; 1600];
    let mut queue = [0i64; 1600];
    for i in (0) as i64..(1600) as i64 {
        dist[(i) as usize] = -1;
        if (i * 7919) % 11 == 0 && i != 0 && i != 1599 {
            wall[(i) as usize] = 1;
        }
    }
    let mut head: i64 = 0;
    let mut tail: i64 = 0;
    queue[(tail) as usize] = 0;
    tail = tail + 1;
    dist[(0) as usize] = 0;
    while head < tail {
        let cur: i64 = queue[(head) as usize];
        head = head + 1;
        let cx: i64 = cur % 40;
        let cy: i64 = cur / 40;
        for d in (0) as i64..(4) as i64 {
            let mut nx: i64 = cx;
            let mut ny: i64 = cy;
            if d == 0 {
                nx = cx + 1;
            } else if d == 1 {
                nx = cx - 1;
            } else if d == 2 {
                ny = cy + 1;
            } else {
                ny = cy - 1;
            }
            if nx >= 0 && nx < 40 && ny >= 0 && ny < 40 {
                let nb: i64 = ny * 40 + nx;
                if wall[(nb) as usize] == 0 && dist[(nb) as usize] < 0 {
                    dist[(nb) as usize] = dist[(cur) as usize] + 1;
                    queue[(tail) as usize] = nb;
                    tail = tail + 1;
                }
            }
        }
    }
    println!("{} {} {}", "bfs_grid", dist[(1599) as usize], tail);
}
