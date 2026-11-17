#![allow(warnings)]
fn fib(n: i64) -> i64 {
    if n < 2 {
        return n;
    }
    return fib(n - 1) + fib(n - 2);
}
fn main() {
    let mut s: i64 = 0;
    for i in (0) as i64..(25) as i64 {
        s = s + fib(i);
    }
    println!("{} {}", "fib_rec", s);
}
