#![allow(warnings)]
fn dsum(x0: i64) -> i64 {
    let mut x: i64 = x0;
    let mut s: i64 = 0;
    while x > 0 {
        s = s + x % 10;
        x = x / 10;
    }
    return s;
}
fn main() {
    let mut t: i64 = 0;
    for i in (0) as i64..(200000) as i64 {
        t = t + dsum(i);
    }
    println!("{} {}", "digit_sum", t);
}
