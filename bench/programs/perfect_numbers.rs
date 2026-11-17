#![allow(warnings)]
fn main() {
    let mut found: i64 = 0;
    let mut total: i64 = 0;
    for n in (2) as i64..(10000) as i64 {
        let mut s: i64 = 1;
        let mut d: i64 = 2;
        while d * d <= n {
            if n % d == 0 {
                s = s + d;
                if d * d != n {
                    s = s + n / d;
                }
            }
            d = d + 1;
        }
        if s == n {
            found = found + 1;
            total = total + n;
        }
    }
    println!("{} {} {}", "perfect_numbers", found, total);
}
