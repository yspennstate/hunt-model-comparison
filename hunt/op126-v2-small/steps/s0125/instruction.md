# s0025

Use the instance below.

```json
{"step":25,"tag":"89560524ac31f84437a70a11bcd2db5f","width":10,"classes":10,"size":104}
```

Use `p = 167772161`, `d = width`, `g = classes` and `k = size`. A mask is an integer in `[0, 2^d)`. Its bit at index 0 is the least significant bit. Mask addition is bitwise XOR.

## Instance

Set the incoming integer to zero. Read `indexed_mass` from `/app/op126-m5/s0001.json` through `/app/op126-m5/s0024.json`, in step order. Take the ASCII string formed by the fields `step`, `tag`, incoming integer and all earlier indexed masses, with colons between consecutive fields and no other separators. Integers use ordinary decimal without leading zeros. Read `g*(d+16)+6` bytes from SHAKE-256 applied to this string, in digest order. Byte values are in `[0,255]`.

Divide the first `g*(d+16)` bytes into consecutive class rows indexed by `j = 0,...,g-1`. Index bytes within each row starting at zero. For class `j`, construct the following quantities.

1. Order bit positions `0,...,d-1` by the corresponding first `d` row bytes, breaking ties by smaller position. For `j = 0` use rank `r = d`. For other classes put `r = max(1, d-3-I-(byte[d] mod 2))` with `I = 1` if `j < 3` and `I = 0` otherwise. The first `r` ordered positions are the pivots and the remaining ordered positions are the tail.
2. For each pivot with index `i` starting at 0, form a basis mask with that pivot bit set. For each tail position with index `t` starting at 0, also set the bit at that position if bit `(t+i) mod 8` of `byte[d+1]` equals 1. All other bits of the basis mask are zero.
3. For the remaining 14 row bytes use local indices `0,...,13`. The offset is the unsigned big-endian integer from bytes 0 and 1, reduced modulo `2^d`. The multiplicity is `10^15` plus the unsigned big-endian integer from bytes 2 through 9 inclusive. The field is `h = 1 + (byte[10] mod 31)`. The three positive weights are `5^h*(1+byte[11])`, `5^h*(1+byte[12])`, `5^h*(1+byte[13])`, in that order.
4. Each XOR of the offset with a subset of the `r` basis masks gives one mask of the class. Each resulting mask has the specified multiplicity of distinct labelled vertices. Vertices from different classes are distinct even if they carry the same mask.

Parse the last six digest bytes as three successive unsigned big-endian two-byte integers `e`, `a`, `b`. Define `E = e mod 2^d`, `L = a mod 2^d` and `R = L XOR (1 + (b mod (2^d-1)))`.

## Answer

For each ordered pair of distinct subsets `(U,V)` of the full labelled population with `|U union V| = k`, multiply one factor per vertex in the union. Its factor is the first, second or third weight of its class if it is only in `U`, only in `V` or in both. For a subset its aggregate mask is the XOR of all its vertices' masks, with the empty aggregate equal to zero.

Let `A` be the sum of those products for which the two aggregate masks are `(E,E)`, reduced to the least nonnegative residue modulo `p`. Let `B` be the corresponding residue for `(L,R)`. Let `H` be the immediately preceding indexed mass, or one plus the incoming integer if there is no preceding indexed mass.

Write one JSON object to `/app/op126-m5/s0025.json` with exactly the key `indexed_mass`. Its value is the JSON integer `H*p^2 + A*p + B`. Use at most 1024 UTF-8 bytes for the file.
