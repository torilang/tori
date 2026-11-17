#![allow(warnings)]
fn main() {
    let mut a = [0i64; 5000];
    let mut seed: i64 = 3;
    for i in (0) as i64..(5000) as i64 {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        a[(i) as usize] = seed % 201 - 100;
    }
    let mut best: i64 = a[(0) as usize];
    let mut cur: i64 = 0;
    for i in (0) as i64..(5000) as i64 {
        cur = cur + a[(i) as usize];
        if cur > best {
            best = cur;
        }
        if cur < 0 {
            cur = 0;
        }
    }
    println!("{} {}", "kadane", best);
}
