#![allow(warnings)]
fn main() {
    let mut a = [0i64; 300];
    let mut b = [0i64; 300];
    let mut dp = [0i64; 90601];
    for i in (0) as i64..(300) as i64 {
        a[(i) as usize] = (i * 7) % 13;
        b[(i) as usize] = (i * 11) % 13;
    }
    for i in (1) as i64..(301) as i64 {
        for j in (1) as i64..(301) as i64 {
            if a[(i - 1) as usize] == b[(j - 1) as usize] {
                dp[(i * 301 + j) as usize] = dp[((i - 1) * 301 + j - 1) as usize] + 1;
            } else if dp[((i - 1) * 301 + j) as usize] > dp[(i * 301 + j - 1) as usize] {
                dp[(i * 301 + j) as usize] = dp[((i - 1) * 301 + j) as usize];
            } else {
                dp[(i * 301 + j) as usize] = dp[(i * 301 + j - 1) as usize];
            }
        }
    }
    println!("{} {}", "lcs", dp[(300 * 301 + 300) as usize]);
}
