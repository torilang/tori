#![allow(warnings)]
fn main() {
    let mut a: i64 = 0;
    let mut b: i64 = 1;
    for i in (0) as i64..(100000) as i64 {
        let t: i64 = (a + b) % 1000000007;
        a = b;
        b = t;
    }
    println!("{} {}", "fib_iter", a);
}
