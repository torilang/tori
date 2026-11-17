#![allow(warnings)]
fn bsearch(p: &mut [i64], n: i64, key: i64) -> i64 {
    let mut lo: i64 = 0;
    let mut hi: i64 = n - 1;
    while lo <= hi {
        let mid: i64 = (lo + hi) / 2;
        if p[(mid) as usize] == key {
            return mid;
        } else if p[(mid) as usize] < key {
            lo = mid + 1;
        } else {
            hi = mid - 1;
        }
    }
    return -1;
}
fn main() {
    let mut a = [0i64; 10000];
    for i in (0) as i64..(10000) as i64 {
        a[(i) as usize] = i * 3;
    }
    let mut found: i64 = 0;
    for k in (0) as i64..(30000) as i64 {
        if bsearch(&mut a[..], 10000, k) >= 0 {
            found = found + 1;
        }
    }
    println!("{} {}", "binary_search", found);
}
