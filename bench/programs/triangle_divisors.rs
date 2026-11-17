#![allow(warnings)]
fn ndiv(n: i64) -> i64 {
    let mut c: i64 = 0;
    let mut d: i64 = 1;
    while d * d <= n {
        if n % d == 0 {
            if d * d == n {
                c = c + 1;
            } else {
                c = c + 2;
            }
        }
        d = d + 1;
    }
    return c;
}
fn main() {
    let mut t: i64 = 1;
    let mut i: i64 = 1;
    while ndiv(t) <= 150 {
        i = i + 1;
        t = t + i;
    }
    println!("{} {}", "triangle_divisors", t);
}
