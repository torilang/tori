#![allow(warnings)]
fn powmod(b0: i64, e0: i64, m: i64) -> i64 {
    let mut b: i64 = b0 % m;
    let mut e: i64 = e0;
    let mut r: i64 = 1;
    while e > 0 {
        if (e & 1) == 1 {
            r = (r * b) % m;
        }
        b = (b * b) % m;
        e = (e >> 1);
    }
    return r;
}
fn main() {
    let mut s: i64 = 0;
    for i in (1) as i64..(2000) as i64 {
        s = (s + powmod(i, 1000000, 1000000007)) % 1000000007;
    }
    println!("{} {}", "powmod", s);
}
