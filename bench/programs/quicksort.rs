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
fn qsort(p: &mut [i64], lo: i64, hi: i64) {
    if lo >= hi {
        return;
    }
    let pivot: i64 = p[((lo + hi) / 2) as usize];
    let mut i: i64 = lo;
    let mut j: i64 = hi;
    while i <= j {
        while p[(i) as usize] < pivot {
            i = i + 1;
        }
        while p[(j) as usize] > pivot {
            j = j - 1;
        }
        if i <= j {
            let t: i64 = p[(i) as usize];
            p[(i) as usize] = p[(j) as usize];
            p[(j) as usize] = t;
            i = i + 1;
            j = j - 1;
        }
    }
    qsort(&mut p[..], lo, j);
    qsort(&mut p[..], i, hi);
}
fn main() {
    let mut a = [0i64; 5000];
    fill(&mut a[..], 5000, 99);
    qsort(&mut a[..], 0, 4999);
    println!("{} {}", "quicksort", checksum(&mut a[..], 5000));
}
