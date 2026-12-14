# s0014

Use the instance below.

```json
{"step":14,"tag":"ef8376a6f68722dffa863c069dd1e4e2","width":10,"height":5,"modulus":3,"band":2,"chords":true,"fans":false}
```

## Instance

Let `p=2147483647`, `K=1048576`, and `B=2*K*p*p`. Read `support_signature` from every file `/app/op126-m12/s0001.json` through `/app/op126-m12/s0013.json` in that order, and let `A` be the last integer. For each adjacent pair of integers `(a,b)` require `b//B=a`, where `B` is given below. Write `w=width`, `l=height`, and `q=modulus`. Both rows and columns are numbered from zero. Every vertex `(r,i)` with `0<=r<l`, `0<=i<w` has support bit `x[r,i]`.

Form ASCII text by joining the literal tag, the decimal step, and the unsigned decimal integer `A` with colons. Use decimal encodings without leading zeroes. Take the first `4*(l*(4*w+w*(w-1)//2)+(l-1)*5*w)` bytes of SHAKE-256 of that text, and consume them in consecutive four-byte, unsigned big-endian words. The remainder `v mod m` is always in `[0,m)`.

1. For each row `r` in increasing order, take four words `h,d,s,b` per vertex in increasing column order. Its field is `h mod 13` and its label is `1+(s mod (p-1))`. Its residue mark is `1` when `r=0` and `1<=i<q`, and `d mod q` otherwise. The required total residue is `b mod q` from vertex `(0,0)`. Pin the support bits at `(0,0)` and `(l-1,w-1)` to one, and at `(l-1,0)` to zero.
2. After the vertex words of a row, take one word `z` per pair `i<j`, in lexicographic order. Include the pair edge if `j-i<=band` or if `chords` is true and `z mod 5=0`. Its coefficient is `2*(((z//8) mod 15)-7)`. Vertices with no edge have no pair term.
3. After all rows are read, process each interface from row `r` to `r+1` in increasing order of `r`. Start a permutation `pi` with `pi[i]=i`. For each column `i` in order, take five words `s,c,a,b,k` and swap positions `i` and `s mod (i+1)` in `pi`. Set `u=c mod 14`, then set `C[i]=2*(u-7)` if `u<7` and `C[i]=2*(u-6)` otherwise. Set `alpha[i]=2*((a mod 9)-4)` and `beta[i]=2*((b mod 9)-4)`. Set `g=k mod w` using only the last column's word `k`. Set `t=pi[g]` using the **final** permutation. Reinitialize the permutation for the next interface.

## Answer

A support is admissible when its pinned bits agree and the sum of its selected residue marks equals the required residue modulo `q`. Its score is the sum of these terms.

- Subtract the field for each selected vertex.
- Within each row add a pair coefficient if both endpoints of its edge are selected.
- Across an interface add `C[i]*x[r,i]*x[r+1,pi[i]]` for every column `i`.
- If `fans` is true, add `x[r,g]*sum_(j!=t) alpha[j]*x[r+1,j]` and `x[r+1,t]*sum_(i!=g) beta[i]*x[r,i]` across the same interface. Both sums exclude their indicated hub column. The matching term at the hubs still applies once.

Let `F` be the maximum score over admissible supports. Let `N` be the number of distinct admissible supports attaining `F`, reduced modulo `p`. Let `M` be the sum over those same supports of the sum of their selected vertex labels, also reduced modulo `p`. Each support contributes once, with no choices of ordering or representation.

Write exactly one JSON object to `/app/op126-m12/s0014.json` with sole key `support_signature`. Its value must be the JSON integer `B*A+((F+K)*p+N)*p+M`. The file may occupy at most 900 UTF-8 bytes.
