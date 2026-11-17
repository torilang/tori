#![allow(warnings)]
fn main() {
    let mut g = [0i64; 400];
    let mut nx = [0i64; 400];
    g[(21) as usize] = 1;
    g[(42) as usize] = 1;
    g[(60) as usize] = 1;
    g[(61) as usize] = 1;
    g[(62) as usize] = 1;
    for t in (0) as i64..(60) as i64 {
        for y in (0) as i64..(20) as i64 {
            for x in (0) as i64..(20) as i64 {
                let mut c: i64 = 0;
                for dy in (0) as i64..(3) as i64 {
                    for dx in (0) as i64..(3) as i64 {
                        if dy != 1 || dx != 1 {
                            let yy: i64 = (y + dy + 19) % 20;
                            let xx: i64 = (x + dx + 19) % 20;
                            c = c + g[(yy * 20 + xx) as usize];
                        }
                    }
                }
                let alive: i64 = g[(y * 20 + x) as usize];
                if c == 3 || (alive == 1 && c == 2) {
                    nx[(y * 20 + x) as usize] = 1;
                } else {
                    nx[(y * 20 + x) as usize] = 0;
                }
            }
        }
        for i in (0) as i64..(400) as i64 {
            g[(i) as usize] = nx[(i) as usize];
        }
    }
    let mut pop: i64 = 0;
    for i in (0) as i64..(400) as i64 {
        pop = pop + g[(i) as usize];
    }
    println!("{} {}", "game_of_life", pop);
}
