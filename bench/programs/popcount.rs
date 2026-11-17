#![allow(warnings)]
fn bits(x0: i64) -> i64 {
    let mut x: i64 = x0;
    let mut c: i64 = 0;
    while x != 0 {
        x = (x & (x - 1));
        c = c + 1;
    }
    return c;
}
fn main() {
    let mut s: i64 = 0;
    for i in (0) as i64..(200000) as i64 {
        s = s + bits(i);
    }
    println!("{} {}", "popcount", s);
}
