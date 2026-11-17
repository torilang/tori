#![allow(warnings)]
fn hanoi(n: i64, src: i64, dst: i64, via: i64) -> i64 {
    if n == 0 {
        return 0;
    }
    return hanoi(n - 1, src, via, dst) + 1 + hanoi(n - 1, via, dst, src);
}
fn main() {
    println!("{} {}", "hanoi", hanoi(18, 1, 3, 2));
}
