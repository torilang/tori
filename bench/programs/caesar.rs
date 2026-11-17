#![allow(warnings)]
fn main() {
    let mut text = [0i64; 1000];
    for i in (0) as i64..(1000) as i64 {
        text[(i) as usize] = 97 + (i * 13) % 26;
    }
    for pass in (0) as i64..(50) as i64 {
        for i in (0) as i64..(1000) as i64 {
            text[(i) as usize] = 97 + (text[(i) as usize] - 97 + 3) % 26;
        }
    }
    let mut h: i64 = 0;
    for i in (0) as i64..(1000) as i64 {
        h = (h * 131 + text[(i) as usize]) % 1000000007;
    }
    println!("{} {}", "caesar", h);
}
