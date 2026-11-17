#![allow(warnings)]
fn isqrt(n: i64) -> i64 {
    if n < 2 {
        return n;
    }
    let mut x: i64 = n;
    let mut y: i64 = (x + 1) / 2;
    while y < x {
        x = y;
        y = (x + n / x) / 2;
    }
    return x;
}
fn main() {
    let mut s: i64 = 0;
    for i in (0) as i64..(100000) as i64 {
        s = s + isqrt(i * 1000);
    }
    println!("{} {}", "isqrt", s);
}
