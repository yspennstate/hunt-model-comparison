# s0025

Use the instance below.

```json
{"step":25,"tag":"tb8a379e81d6fdba3e17249601f289d15","width":10,"length":55,"radius":183,"drift":16,"gates":[3,2,2,2,1],"upstream":null}
```

Use the integers `p = 998244353`, `Q = 100000000000`, `T = 10^24`, `B = 10^26`. Set the incoming integer to 0. Read the answers from `/app/op126-m4/s0001.json` through `/app/op126-m4/s0024.json`, in that order. Take each triple in the order `switch`, `mass`, `slack`.
Form the ASCII string `<step>:<tag>:<incoming>`, followed for each earlier triple by `/<switch>,<mass>,<slack>`. All integer renderings are ordinary signed decimal with a minus sign only for negative integers, with no leading zeros or spaces. Use the bytes of the SHAKE-256 digest of this string, in standard digest order. Read exactly `length*(width + width*(width-1)/2) + (length-1)*6*width` bytes.

Define an origin `O`. At step 1 it is `B*incoming`. Otherwise take the immediately preceding answer, with values `u,v,w` in the stated key order, and put `O = B*((u*p+v)*p+w)`. The integer grid runs from `O-T` through `O+T`, inclusive.

## Instance

The core has `length` columns of `width` vertices each. Column and lane numbers start at 0. Write `N = length*width`.

1. Process the columns in increasing order. For a column, first draw one byte `b` per lane in increasing order and give that vertex a mark `a_i = 2*(b mod 41) - 40 + drift`. Then draw a byte `b` for each unordered lane pair `i < j` in lexicographic order and give its bond weight `b mod 61 - 30`.
2. Process consecutive column pairs in increasing order of the left column. Draw one byte per left lane and then one byte per right lane, each time in increasing lane order. Sort the lanes of each side by its drawn byte, breaking ties by lane number. Divide both lists into consecutive groups of sizes given by `gates` in its listed order. For each matching pair of groups, take each left lane in list order and then each right lane in list order. Draw one byte `b` per such bond. Put `v = b mod 30 - 15`. Its weight is `v` if `v < 0` and `v+1` otherwise.
3. All other core bonds have weight zero. A bond is unordered and appears once in the energy sum.

A core vector `x` assigns a sign from {−1,+1} to each core vertex and is feasible if its number `k(x)` of minus signs is at most `radius`. The additional cavity sign `s` is +1 or −1 and does not use the radius. At grid integer `g`, let

- `H_s(x,g) = s*(Q*sum_i(a_i*x_i) + (g-O)*sum_i(x_i))`;
- `E_s(x,g) = Q*sum_(unordered bonds {i,j})(weight_ij*x_i*x_j) + H_s(x,g)`;
- `F_s(g) = max_x E_s(x,g)` over feasible core vectors.

Let `D(g) = F_+(g)-F_-(g)` and let `M(g)` be all pairs `(s,x)` that reach the larger of the two branch maxima. Include all optimizing core vectors and both signs when the branches tie.

## Answer

Write a JSON object to `/app/op126-m4/s0025.json` with exactly these three JSON integer keys.

- `switch` is the least grid integer `g` satisfying `D(g) >= 0`. Use the absolute grid integer and do not reduce it.
- `mass` is the least nonnegative residue modulo `p` of the sum of `(g-O+T+1)*(1+k(x))` over every grid integer and every pair `(s,x)` in `M(g)`.
- `slack` is the least nonnegative residue modulo `p` of the sum of `(g-O+T+1)*(2*H_s(x,g)-abs(D(g)))` over the same grid integers and pairs.
