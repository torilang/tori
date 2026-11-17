#![allow(warnings)]
fn rev(x0: i64) -> i64 {
    let mut x: i64 = x0;
    let mut r: i64 = 0;
    while x > 0 {
        r = r * 10 + x % 10;
        x = x / 10;
    }
    return r;
}
fn main() {
    let mut c: i64 = 0;
    for i in (1) as i64..(100000) as i64 {
        if rev(i) == i {
            c = c + 1;
        }
    }
    println!("{} {}", "palindromes", c);
}
