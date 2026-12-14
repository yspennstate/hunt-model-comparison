# s0017

The covariance matrices and determinants are over the field of integers modulo `p=10000019`. Use ordinary integer arithmetic for byte decoding and for the stated remainders.

```json
{"step":17,"n":10240,"r":6,"k":3,"data_salt":"5f767921093ce69b99cae7b84b775c24","upstream":null}
```

Read `/app/op126-m1/s0016.json`. Take its integers in the order `diagonal`, `field`, `response` to obtain the triple `(a,b,c)`.

## Instance

Join `M1` and `data_salt` with a vertical bar, in ASCII. Take the first `4*n*(r+2*k)` bytes of SHAKE-256 of this string. Interpret each successive four bytes as an unsigned little-endian word. Arrange the words in an `n` by `(r+2*k)` array in row-major order and split its columns into blocks of widths `r,k,k`. Reduce the first two blocks modulo `p`, giving `V,U`. In the last block replace each word `x` by `1+(x mod (p-1))`, giving `T`. Set `lambda=1+((a+p*b+p**2*c) mod (p-1))`. Multiply `U` by `lambda` and `T` by `lambda**2` in the field.

Join `M1`, `data_salt` and `a,b,c` with vertical bars, using three separate decimal fields for `a,b,c`. Take the first `4*n*k` bytes of SHAKE-256 of that ASCII string and use the same word order and reduction modulo `p` to form an `n` by `k` array. Replace its first three entries in row-major order by `a,b,c` added respectively to the first three words of the first SHAKE-256 output before reduction, reducing modulo `p`. Call the result `Z`.

Let `G` be symmetric with centered coordinates in the upper triangle. Start with variance 2 for each diagonal coordinate, variance 1 for each off-diagonal coordinate, and zero cross-covariance between distinct upper-triangle coordinates. Use the covariance law conditioned on `G V=0`. Conditioning in this field means replacing each linear observable by its residual modulo the span of the conditioning observables, chosen to have zero covariance with that span. The covariances of the residuals give the conditional law.

Let `D` be the covariance matrix of the diagonal entries in this law. Let `M` be the covariance matrix of the entries of `G U` after additionally conditioning on the diagonal entries being zero, with `T` added entry by entry to the covariance diagonal. Use row-major order for the entries of `G U`, `T` and `Z`. Let `z` be the resulting column vector from `Z`.

## Answer

Write `/app/op126-m1/s0017.json` as one JSON object with exactly the following keys. Each value is the least nonnegative residue of the specified field element, encoded as a JSON integer.

- `diagonal` is the determinant of `D`.
- `field` is the determinant of `M`.
- `response` is the determinant of `M+zz^t` minus the determinant of `M`, with `t` denoting transpose.

Time limit is 240 s on 4 CPUs with 8 GB RAM and no network.
