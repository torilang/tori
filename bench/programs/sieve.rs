#![allow(warnings)]
fn main() {
    let mut comp = [0i64; 50000];
    let mut count: i64 = 0;
    for i in (2) as i64..(50000) as i64 {
        if comp[(i) as usize] == 0 {
            count = count + 1;
            let mut j: i64 = i * i;
            while j < 50000 {
                comp[(j) as usize] = 1;
                j = j + i;
            }
        }
    }
    println!("{} {}", "sieve", count);
}
