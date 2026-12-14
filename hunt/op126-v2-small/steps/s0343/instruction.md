# s0018

Use the instance below.

```json
{"step":18,"phases":3,"moduli":[2,3],"public_integer":203530472573977902644315153616667468902,"N":226483899079852038}
```

Use the prime `p=1999957` and set `B=p**4`. Read the integer `affinity_signature` from every file `/app/op126-m14/s0001.json` through `/app/op126-m14/s0017.json` in order. Require `v//B=u` for every consecutive pair of integers `u,v`. Let `A` be the last integer read.

## Instance

Let `L=phases`. Join the base-ten representations of `public_integer` and `A` with one colon, using no spaces, newline or leading zeros. Take the first `4*L+18` bytes of SHAKE-256 of this ASCII string. Read each byte as an unsigned integer.

- Fill `L` matrices `W[0],...,W[L-1]` of size 2 by 2 in increasing phase order and row-major order. Set each entry to one plus the next byte modulo 23, then add `23*A` to `W[0][0][0]`.
- Write `moduli=[m0,m1]`. For each `j=0,1` in order, fill the eight entries `g[j][0],...,g[j][7]` with the next bytes reduced modulo `mj`.
- Read the final two bytes modulo `m0` and `m1`, respectively, to obtain targets `h0,h1`. When `moduli=[4,3]`, replace `h0` by `2*(h0//2)` and `h1` by zero.

The observation word `x` has `N*L` binary entries, arranged in `N` consecutive cells of size `L`. Index `x` cyclically. Put
`w(x)=product for j=0,...,N*L-1 of W[j mod L][x[j]][x[j+1]]`.
A label word `y` has one bit per cell and also uses cyclic indexing. Write `x^y` for the observation obtained by adding `y[i]` modulo two to every bit in cell `i`.

Use `F(y)=sum over all x of w(x)*w(x^y)`.

Keep a label word when, for both `j=0,1`, the sum of `g[j][4*y[i-1]+2*y[i]+y[i+1]]` over all `i=0,...,N-1` is congruent to `hj` modulo `mj`.

A rotation by `k` sends index `i` to `i+k` modulo `N`. Call a word primitive if the only rotation fixing it is the zero shift. The complement of a word flips all its bits.

## Answer

Let `Z=F(y)` for the all-zero label word. Let `T` be the sum of `F(y)` over kept label words, `U` the sum over kept primitive label words, and `V` the sum over kept primitive label words for which no rotation takes the word to its complement. Count every indexed word once, including each distinct rotation. Empty sums give zero. Reduce `Z,T,U,V` separately to the least nonnegative residues modulo `p`.

Write one JSON object in `/app/op126-m14/s0018.json` with exactly the key `affinity_signature` and the JSON integer value `B*A+((Z*p+T)*p+U)*p+V`. The file may occupy at most 3000 UTF-8 bytes.
