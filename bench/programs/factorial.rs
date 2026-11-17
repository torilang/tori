#![allow(warnings)]
fn main() {
    let mut f: i64 = 1;
    for i in (1) as i64..(100001) as i64 {
        f = (f * i) % 1000000007;
    }
    println!("{} {}", "factorial", f);
}
