# 30 small programs in a tiny line-based DSL. gen.py turns each one into
# the same program in Tori, Rust and C++ (no dependencies beyond printf).
#
#   fn name(a, b, @arr) -> int   ...  end     @arr is an array parameter
#   var x = e / let x = e / arr name SIZE (zeroed i64 array)
#   set lhs = e / call f(...) / return [e] / break / continue
#   if e / elif e / else / end      while e / end      for i A .. B / end
#   print "label" $ e $ e
# Everything is i64. Bitwise operators are always parenthesized, since
# their precedence differs between the three languages.

lib sortlib
fn fill(@p, n, seed0)
  var seed = seed0
  for i 0 .. n
    set seed = (seed * 1103515245 + 12345) % 2147483648
    set p[i] = seed % 10000
  end
end
fn checksum(@p, n) -> int
  var s = 0
  for i 0 .. n
    set s = (s * 31 + p[i]) % 1000000007
  end
  return s
end

program fib_rec
fn fib(n) -> int
  if n < 2
    return n
  end
  return fib(n - 1) + fib(n - 2)
end
fn main
  var s = 0
  for i 0 .. 25
    set s = s + fib(i)
  end
  print "fib_rec" $ s
end

program fib_iter
fn main
  var a = 0
  var b = 1
  for i 0 .. 100000
    let t = (a + b) % 1000000007
    set a = b
    set b = t
  end
  print "fib_iter" $ a
end

program factorial
fn main
  var f = 1
  for i 1 .. 100001
    set f = (f * i) % 1000000007
  end
  print "factorial" $ f
end

program sieve
fn main
  arr comp 50000
  var count = 0
  for i 2 .. 50000
    if comp[i] == 0
      set count = count + 1
      var j = i * i
      while j < 50000
        set comp[j] = 1
        set j = j + i
      end
    end
  end
  print "sieve" $ count
end

program collatz
fn steps(n0) -> int
  var n = n0
  var s = 0
  while n != 1
    if n % 2 == 0
      set n = n / 2
    else
      set n = 3 * n + 1
    end
    set s = s + 1
  end
  return s
end
fn main
  var best = 0
  var arg = 0
  for i 1 .. 30000
    let s = steps(i)
    if s > best
      set best = s
      set arg = i
    end
  end
  print "collatz" $ arg $ best
end

program gcd
fn gcd(a0, b0) -> int
  var a = a0
  var b = b0
  while b != 0
    let t = a % b
    set a = b
    set b = t
  end
  return a
end
fn main
  var s = 0
  for i 1 .. 300
    for j 1 .. 300
      set s = s + gcd(i, j)
    end
  end
  print "gcd" $ s
end

program bubble_sort
use sortlib
fn main
  arr a 400
  call fill(@a, 400, 42)
  for i 0 .. 400
    for j 0 .. 399 - i
      if a[j] > a[j + 1]
        let t = a[j]
        set a[j] = a[j + 1]
        set a[j + 1] = t
      end
    end
  end
  print "bubble_sort" $ checksum(@a, 400)
end

program insertion_sort
use sortlib
fn main
  arr a 600
  call fill(@a, 600, 7)
  for i 1 .. 600
    let x = a[i]
    var j = i - 1
    while j >= 0 && a[j] > x
      set a[j + 1] = a[j]
      set j = j - 1
    end
    set a[j + 1] = x
  end
  print "insertion_sort" $ checksum(@a, 600)
end

program quicksort
use sortlib
fn qsort(@p, lo, hi)
  if lo >= hi
    return
  end
  let pivot = p[(lo + hi) / 2]
  var i = lo
  var j = hi
  while i <= j
    while p[i] < pivot
      set i = i + 1
    end
    while p[j] > pivot
      set j = j - 1
    end
    if i <= j
      let t = p[i]
      set p[i] = p[j]
      set p[j] = t
      set i = i + 1
      set j = j - 1
    end
  end
  call qsort(@p, lo, j)
  call qsort(@p, i, hi)
end
fn main
  arr a 5000
  call fill(@a, 5000, 99)
  call qsort(@a, 0, 4999)
  print "quicksort" $ checksum(@a, 5000)
end

program binary_search
fn bsearch(@p, n, key) -> int
  var lo = 0
  var hi = n - 1
  while lo <= hi
    let mid = (lo + hi) / 2
    if p[mid] == key
      return mid
    elif p[mid] < key
      set lo = mid + 1
    else
      set hi = mid - 1
    end
  end
  return -1
end
fn main
  arr a 10000
  for i 0 .. 10000
    set a[i] = i * 3
  end
  var found = 0
  for k 0 .. 30000
    if bsearch(@a, 10000, k) >= 0
      set found = found + 1
    end
  end
  print "binary_search" $ found
end

program matmul
fn matmul(@a, @b, @c, n)
  for i 0 .. n
    for j 0 .. n
      var s = 0
      for k 0 .. n
        set s = s + a[i * n + k] * b[k * n + j]
      end
      set c[i * n + j] = s
    end
  end
end
fn main
  arr a 2500
  arr b 2500
  arr c 2500
  for i 0 .. 2500
    set a[i] = i % 7
    set b[i] = i % 5
  end
  call matmul(@a, @b, @c, 50)
  var tr = 0
  for i 0 .. 50
    set tr = tr + c[i * 51]
  end
  print "matmul" $ tr
end

program hanoi
fn hanoi(n, src, dst, via) -> int
  if n == 0
    return 0
  end
  return hanoi(n - 1, src, via, dst) + 1 + hanoi(n - 1, via, dst, src)
end
fn main
  print "hanoi" $ hanoi(18, 1, 3, 2)
end

program nqueens
fn safe(@q, row, col) -> int
  for r 0 .. row
    let c = q[r]
    if c == col || c - col == row - r || col - c == row - r
      return 0
    end
  end
  return 1
end
fn solve(@q, row, n) -> int
  if row == n
    return 1
  end
  var total = 0
  for col 0 .. n
    if safe(@q, row, col) == 1
      set q[row] = col
      set total = total + solve(@q, row + 1, n)
    end
  end
  return total
end
fn main
  arr q 16
  print "nqueens" $ solve(@q, 0, 8)
end

program ackermann
fn ack(m, n) -> int
  if m == 0
    return n + 1
  end
  if n == 0
    return ack(m - 1, 1)
  end
  return ack(m - 1, ack(m, n - 1))
end
fn main
  print "ackermann" $ ack(2, 300) $ ack(3, 6)
end

program powmod
fn powmod(b0, e0, m) -> int
  var b = b0 % m
  var e = e0
  var r = 1
  while e > 0
    if (e & 1) == 1
      set r = (r * b) % m
    end
    set b = (b * b) % m
    set e = (e >> 1)
  end
  return r
end
fn main
  var s = 0
  for i 1 .. 2000
    set s = (s + powmod(i, 1000000, 1000000007)) % 1000000007
  end
  print "powmod" $ s
end

program popcount
fn bits(x0) -> int
  var x = x0
  var c = 0
  while x != 0
    set x = (x & (x - 1))
    set c = c + 1
  end
  return c
end
fn main
  var s = 0
  for i 0 .. 200000
    set s = s + bits(i)
  end
  print "popcount" $ s
end

program digit_sum
fn dsum(x0) -> int
  var x = x0
  var s = 0
  while x > 0
    set s = s + x % 10
    set x = x / 10
  end
  return s
end
fn main
  var t = 0
  for i 0 .. 200000
    set t = t + dsum(i)
  end
  print "digit_sum" $ t
end

program palindromes
fn rev(x0) -> int
  var x = x0
  var r = 0
  while x > 0
    set r = r * 10 + x % 10
    set x = x / 10
  end
  return r
end
fn main
  var c = 0
  for i 1 .. 100000
    if rev(i) == i
      set c = c + 1
    end
  end
  print "palindromes" $ c
end

program knapsack
fn main
  arr w 50
  arr v 50
  arr dp 1001
  for i 0 .. 50
    set w[i] = (i * 37) % 23 + 5
    set v[i] = (i * 53) % 31 + 10
  end
  for i 0 .. 50
    var c = 1000
    while c >= w[i]
      let cand = dp[c - w[i]] + v[i]
      if cand > dp[c]
        set dp[c] = cand
      end
      set c = c - 1
    end
  end
  print "knapsack" $ dp[1000]
end

program lcs
fn main
  arr a 300
  arr b 300
  arr dp 90601
  for i 0 .. 300
    set a[i] = (i * 7) % 13
    set b[i] = (i * 11) % 13
  end
  for i 1 .. 301
    for j 1 .. 301
      if a[i - 1] == b[j - 1]
        set dp[i * 301 + j] = dp[(i - 1) * 301 + j - 1] + 1
      elif dp[(i - 1) * 301 + j] > dp[i * 301 + j - 1]
        set dp[i * 301 + j] = dp[(i - 1) * 301 + j]
      else
        set dp[i * 301 + j] = dp[i * 301 + j - 1]
      end
    end
  end
  print "lcs" $ dp[300 * 301 + 300]
end

program game_of_life
fn main
  arr g 400
  arr nx 400
  set g[21] = 1
  set g[42] = 1
  set g[60] = 1
  set g[61] = 1
  set g[62] = 1
  for t 0 .. 60
    for y 0 .. 20
      for x 0 .. 20
        var c = 0
        for dy 0 .. 3
          for dx 0 .. 3
            if dy != 1 || dx != 1
              let yy = (y + dy + 19) % 20
              let xx = (x + dx + 19) % 20
              set c = c + g[yy * 20 + xx]
            end
          end
        end
        let alive = g[y * 20 + x]
        if c == 3 || (alive == 1 && c == 2)
          set nx[y * 20 + x] = 1
        else
          set nx[y * 20 + x] = 0
        end
      end
    end
    for i 0 .. 400
      set g[i] = nx[i]
    end
  end
  var pop = 0
  for i 0 .. 400
    set pop = pop + g[i]
  end
  print "game_of_life" $ pop
end

program mandelbrot
fn main
  var inside = 0
  for py 0 .. 60
    for px 0 .. 120
      let cx = px * 3000 / 120 - 2000
      let cy = py * 2400 / 60 - 1200
      var x = 0
      var y = 0
      var k = 0
      while k < 100 && x * x + y * y < 4000000
        let nx = (x * x - y * y) / 1000 + cx
        set y = 2 * x * y / 1000 + cy
        set x = nx
        set k = k + 1
      end
      if k == 100
        set inside = inside + 1
      end
    end
  end
  print "mandelbrot" $ inside
end

program perfect_numbers
fn main
  var found = 0
  var total = 0
  for n 2 .. 10000
    var s = 1
    var d = 2
    while d * d <= n
      if n % d == 0
        set s = s + d
        if d * d != n
          set s = s + n / d
        end
      end
      set d = d + 1
    end
    if s == n
      set found = found + 1
      set total = total + n
    end
  end
  print "perfect_numbers" $ found $ total
end

program rpn_stack
fn main
  arr st 64
  var sp = 0
  var acc = 0
  var seed = 1
  for i 0 .. 20000
    set seed = (seed * 1103515245 + 12345) % 2147483648
    let op = seed % 4
    if op == 0 || sp < 2
      set st[sp] = seed % 100
      set sp = sp + 1
    elif op == 1
      set st[sp - 2] = (st[sp - 2] + st[sp - 1]) % 1000003
      set sp = sp - 1
    elif op == 2
      set st[sp - 2] = (st[sp - 2] * st[sp - 1]) % 1000003
      set sp = sp - 1
    else
      set acc = (acc + st[sp - 1]) % 1000003
      set sp = sp - 1
    end
    if sp >= 60
      set sp = 0
    end
  end
  print "rpn_stack" $ acc $ sp
end

program bfs_grid
fn main
  arr wall 1600
  arr dist 1600
  arr queue 1600
  for i 0 .. 1600
    set dist[i] = -1
    if (i * 7919) % 11 == 0 && i != 0 && i != 1599
      set wall[i] = 1
    end
  end
  var head = 0
  var tail = 0
  set queue[tail] = 0
  set tail = tail + 1
  set dist[0] = 0
  while head < tail
    let cur = queue[head]
    set head = head + 1
    let cx = cur % 40
    let cy = cur / 40
    for d 0 .. 4
      var nx = cx
      var ny = cy
      if d == 0
        set nx = cx + 1
      elif d == 1
        set nx = cx - 1
      elif d == 2
        set ny = cy + 1
      else
        set ny = cy - 1
      end
      if nx >= 0 && nx < 40 && ny >= 0 && ny < 40
        let nb = ny * 40 + nx
        if wall[nb] == 0 && dist[nb] < 0
          set dist[nb] = dist[cur] + 1
          set queue[tail] = nb
          set tail = tail + 1
        end
      end
    end
  end
  print "bfs_grid" $ dist[1599] $ tail
end

program kadane
fn main
  arr a 5000
  var seed = 3
  for i 0 .. 5000
    set seed = (seed * 1103515245 + 12345) % 2147483648
    set a[i] = seed % 201 - 100
  end
  var best = a[0]
  var cur = 0
  for i 0 .. 5000
    set cur = cur + a[i]
    if cur > best
      set best = cur
    end
    if cur < 0
      set cur = 0
    end
  end
  print "kadane" $ best
end

program pascal
fn main
  arr row 501
  set row[0] = 1
  for n 1 .. 501
    var k = n
    while k > 0
      set row[k] = (row[k] + row[k - 1]) % 1000000007
      set k = k - 1
    end
  end
  print "pascal" $ row[250]
end

program isqrt
fn isqrt(n) -> int
  if n < 2
    return n
  end
  var x = n
  var y = (x + 1) / 2
  while y < x
    set x = y
    set y = (x + n / x) / 2
  end
  return x
end
fn main
  var s = 0
  for i 0 .. 100000
    set s = s + isqrt(i * 1000)
  end
  print "isqrt" $ s
end

program caesar
fn main
  arr text 1000
  for i 0 .. 1000
    set text[i] = 97 + (i * 13) % 26
  end
  for pass 0 .. 50
    for i 0 .. 1000
      set text[i] = 97 + (text[i] - 97 + 3) % 26
    end
  end
  var h = 0
  for i 0 .. 1000
    set h = (h * 131 + text[i]) % 1000000007
  end
  print "caesar" $ h
end

program triangle_divisors
fn ndiv(n) -> int
  var c = 0
  var d = 1
  while d * d <= n
    if n % d == 0
      if d * d == n
        set c = c + 1
      else
        set c = c + 2
      end
    end
    set d = d + 1
  end
  return c
end
fn main
  var t = 1
  var i = 1
  while ndiv(t) <= 150
    set i = i + 1
    set t = t + i
  end
  print "triangle_divisors" $ t
end
