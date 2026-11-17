#![allow(warnings)]
fn steps(n0: i64) -> i64 {
    let mut n: i64 = n0;
    let mut s: i64 = 0;
    while n != 1 {
        if n % 2 == 0 {
            n = n / 2;
        } else {
            n = 3 * n + 1;
        }
        s = s + 1;
    }
    return s;
}
fn main() {
    let mut best: i64 = 0;
    let mut arg: i64 = 0;
    for i in (1) as i64..(30000) as i64 {
        let s: i64 = steps(i);
        if s > best {
            best = s;
            arg = i;
        }
    }
    println!("{} {} {}", "collatz", arg, best);
}
