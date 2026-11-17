#![allow(warnings)]
fn gcd(a0: i64, b0: i64) -> i64 {
    let mut a: i64 = a0;
    let mut b: i64 = b0;
    while b != 0 {
        let t: i64 = a % b;
        a = b;
        b = t;
    }
    return a;
}
fn main() {
    let mut s: i64 = 0;
    for i in (1) as i64..(300) as i64 {
        for j in (1) as i64..(300) as i64 {
            s = s + gcd(i, j);
        }
    }
    println!("{} {}", "gcd", s);
}
