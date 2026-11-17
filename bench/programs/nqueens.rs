#![allow(warnings)]
fn safe(q: &mut [i64], row: i64, col: i64) -> i64 {
    for r in (0) as i64..(row) as i64 {
        let c: i64 = q[(r) as usize];
        if c == col || c - col == row - r || col - c == row - r {
            return 0;
        }
    }
    return 1;
}
fn solve(q: &mut [i64], row: i64, n: i64) -> i64 {
    if row == n {
        return 1;
    }
    let mut total: i64 = 0;
    for col in (0) as i64..(n) as i64 {
        if safe(&mut q[..], row, col) == 1 {
            q[(row) as usize] = col;
            total = total + solve(&mut q[..], row + 1, n);
        }
    }
    return total;
}
fn main() {
    let mut q = [0i64; 16];
    println!("{} {}", "nqueens", solve(&mut q[..], 0, 8));
}
