#![allow(warnings)]
fn main() {
    let mut w = [0i64; 50];
    let mut v = [0i64; 50];
    let mut dp = [0i64; 1001];
    for i in (0) as i64..(50) as i64 {
        w[(i) as usize] = (i * 37) % 23 + 5;
        v[(i) as usize] = (i * 53) % 31 + 10;
    }
    for i in (0) as i64..(50) as i64 {
        let mut c: i64 = 1000;
        while c >= w[(i) as usize] {
            let cand: i64 = dp[(c - w[(i) as usize]) as usize] + v[(i) as usize];
            if cand > dp[(c) as usize] {
                dp[(c) as usize] = cand;
            }
            c = c - 1;
        }
    }
    println!("{} {}", "knapsack", dp[(1000) as usize]);
}
