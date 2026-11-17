#![allow(warnings)]
fn main() {
    let mut st = [0i64; 64];
    let mut sp: i64 = 0;
    let mut acc: i64 = 0;
    let mut seed: i64 = 1;
    for i in (0) as i64..(20000) as i64 {
        seed = (seed * 1103515245 + 12345) % 2147483648;
        let op: i64 = seed % 4;
        if op == 0 || sp < 2 {
            st[(sp) as usize] = seed % 100;
            sp = sp + 1;
        } else if op == 1 {
            st[(sp - 2) as usize] = (st[(sp - 2) as usize] + st[(sp - 1) as usize]) % 1000003;
            sp = sp - 1;
        } else if op == 2 {
            st[(sp - 2) as usize] = (st[(sp - 2) as usize] * st[(sp - 1) as usize]) % 1000003;
            sp = sp - 1;
        } else {
            acc = (acc + st[(sp - 1) as usize]) % 1000003;
            sp = sp - 1;
        }
        if sp >= 60 {
            sp = 0;
        }
    }
    println!("{} {} {}", "rpn_stack", acc, sp);
}
