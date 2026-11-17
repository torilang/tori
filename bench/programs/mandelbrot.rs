#![allow(warnings)]
fn main() {
    let mut inside: i64 = 0;
    for py in (0) as i64..(60) as i64 {
        for px in (0) as i64..(120) as i64 {
            let cx: i64 = px * 3000 / 120 - 2000;
            let cy: i64 = py * 2400 / 60 - 1200;
            let mut x: i64 = 0;
            let mut y: i64 = 0;
            let mut k: i64 = 0;
            while k < 100 && x * x + y * y < 4000000 {
                let nx: i64 = (x * x - y * y) / 1000 + cx;
                y = 2 * x * y / 1000 + cy;
                x = nx;
                k = k + 1;
            }
            if k == 100 {
                inside = inside + 1;
            }
        }
    }
    println!("{} {}", "mandelbrot", inside);
}
