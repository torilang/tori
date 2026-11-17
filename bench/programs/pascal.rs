#![allow(warnings)]
fn main() {
    let mut row = [0i64; 501];
    row[(0) as usize] = 1;
    for n in (1) as i64..(501) as i64 {
        let mut k: i64 = n;
        while k > 0 {
            row[(k) as usize] = (row[(k) as usize] + row[(k - 1) as usize]) % 1000000007;
            k = k - 1;
        }
    }
    println!("{} {}", "pascal", row[(250) as usize]);
}
