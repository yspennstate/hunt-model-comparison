# s0025

Use the instance below.

```json
{"step":25,"tag":"44c164f8885af557708914d08bf89405","n":230,"width":4,"rank":5,"q":16}
```

Use the field of integers modulo the prime `p = 7340033`. Index coordinates from zero and do all matrix arithmetic in this field. Set the incoming integer to 0. Read the `indexed_minor` integer from each of `/app/op126-m6/s0001.json` through `/app/op126-m6/s0024.json`, in increasing order.

Build the ASCII string obtained by joining `tag`, the decimal `step`, the decimal incoming integer, and all decimal history integers in order, with a colon between consecutive fields. No decimal integer has leading zeros. From SHAKE-256 of this string read exactly `4*(n*(width+rank+4)+2)` bytes in digest order. Read successive groups of four bytes as unsigned big-endian integers.

## Instance

Take the first `n*(width+rank+4)` words as `n` consecutive rows of `width+rank+4` words each.

1. The first `width+1` words of row `i`, reduced modulo `p`, are the band entries `T[i,i+d] = T[i+d,i]` for offsets `d = 0,...,width`. Ignore offsets with `i+d >= n`. Other entries of `T` are zero.
2. Reduce the next `rank` words of row `i` modulo `p` to form row `i` of `U`. Put `A = T + U U^T`.
3. The last three words of row `i` give the probe entry `b[i]` (reduce modulo `p`), deletion weight `w[i]` (one plus the word reduced modulo `p-1`), and mark `a[i]` (reduce modulo `q`), respectively.

Reduce the penultimate word outside the rows modulo `q` to obtain `rho`. Set `k = floor(n/3) + (last word mod (1+floor(n/6)))`.

## Answer

For every subset `S` of coordinates of cardinality `k` with `sum(a[i] for i in S) congruent to rho modulo q`, let `R` be its complement, listed in increasing order, and give the subset weight `prod(w[i] for i in S)`. Compute the following sums over these subsets, each reduced to its least nonnegative residue.

- `D` is the weighted sum of `det(A[R,R])`.
- `B` is the weighted sum of `-det([[A[R,R], b[R]], [b[R]^T, 0]])`. In this block notation `b[R]` is a single column. Include every qualifying subset, even if its principal matrix is singular.

Let `H` be the last history integer, or one plus the incoming integer if the history is empty. Write exactly one JSON object to `/app/op126-m6/s0025.json` whose sole key is `indexed_minor` and whose value is the JSON integer `p^2*H+p*D+B`. The file may use at most 1024 UTF-8 bytes.
