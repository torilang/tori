#![allow(warnings)]
fn matmul(a: &mut [i64], b: &mut [i64], c: &mut [i64], n: i64) {
    for i in (0) as i64..(n) as i64 {
        for j in (0) as i64..(n) as i64 {
            let mut s: i64 = 0;
            for k in (0) as i64..(n) as i64 {
                s = s + a[(i * n + k) as usize] * b[(k * n + j) as usize];
            }
            c[(i * n + j) as usize] = s;
        }
    }
}
fn main() {
    let mut a = [0i64; 2500];
    let mut b = [0i64; 2500];
    let mut c = [0i64; 2500];
    for i in (0) as i64..(2500) as i64 {
        a[(i) as usize] = i % 7;
        b[(i) as usize] = i % 5;
    }
    matmul(&mut a[..], &mut b[..], &mut c[..], 50);
    let mut tr: i64 = 0;
    for i in (0) as i64..(50) as i64 {
        tr = tr + c[(i * 51) as usize];
    }
    println!("{} {}", "matmul", tr);
}
