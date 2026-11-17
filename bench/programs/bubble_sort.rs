#![allow(warnings)]
fn fill(p: &mut [i64], n: i64, seed0: i64) {
    let mut seed: i64 = seed0;
    for i in (0) as i64..(n) as i64 {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        p[(i) as usize] = seed % 10000;
    }
}
fn checksum(p: &mut [i64], n: i64) -> i64 {
    let mut s: i64 = 0;
    for i in (0) as i64..(n) as i64 {
        s = (s * 31 + p[(i) as usize]) % 1000000007;
    }
    return s;
}
fn main() {
    let mut a = [0i64; 400];
    fill(&mut a[..], 400, 42);
    for i in (0) as i64..(400) as i64 {
        for j in (0) as i64..(399 - i) as i64 {
            if a[(j) as usize] > a[(j + 1) as usize] {
                let t: i64 = a[(j) as usize];
                a[(j) as usize] = a[(j + 1) as usize];
                a[(j + 1) as usize] = t;
            }
        }
    }
    println!("{} {}", "bubble_sort", checksum(&mut a[..], 400));
}
