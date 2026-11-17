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
    let mut a = [0i64; 600];
    fill(&mut a[..], 600, 7);
    for i in (1) as i64..(600) as i64 {
        let x: i64 = a[(i) as usize];
        let mut j: i64 = i - 1;
        while j >= 0 && a[(j) as usize] > x {
            a[(j + 1) as usize] = a[(j) as usize];
            j = j - 1;
        }
        a[(j + 1) as usize] = x;
    }
    println!("{} {}", "insertion_sort", checksum(&mut a[..], 600));
}
