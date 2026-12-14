# s0024

Use the instance below.

```json
{"step":24,"tag":"24d48b3019841083985f0a65c9f822aa","width":7,"bits":229,"modulus":7,"order":2}
```

## Instance

Read integer `response_count` in each file `/app/op126-m9/s0001.json` through `/app/op126-m9/s0023.json` in order. These integers form the history. Use 0 as the incoming integer. Join the tag, the decimal step, the decimal incoming integer and the decimal history integers in order using colons. Use canonical decimal notation, with no signs or leading zeros. Encode the result as ASCII and call the bytes `B`. Read exactly `32*(3*(2*width+1)+order+5)` bytes from the SHAKE-256 digest of `B` in order, in words of 32 bytes each interpreted as an unsigned big-endian integer.

Set `p=2305843009213693951`, `W=width` and `q=modulus`. Consume the words as follows, in the stated order.

1. Let `N=2**(bits-1)+(word mod 2**(bits-1))`. Set the integer shift `h=(word mod (2*W-1))-W+1` from the next word, the offset `o=word mod q` from the next, and the slope `b=1+(word mod q)` from the next.
2. Read `order+1` coefficients `a[0],...,a[order]`, in order, each as `1+(word mod (p-1))`.
3. For each site `s=-W,...,W` in increasing order, read three weights `w[s,-1],w[s,0],w[s,1]` in that order, each as `1+(word mod (p-1))`.

Let `I` be the unsigned big-endian integer represented by `B`. Set `L=N*W**2+(W+abs(h))**2+1+I`.

Each instance consists of a vector of impulses `d=(d[1],...,d[N])` with entries in `{-1,0,1}` and an integer `U`. Put `s[0]=0` and `s[j]=s[j-1]+d[j]` for `1<=j<=N`. Require `-W<=s[j]<=W` at every time. Let `c=(o+b*s[N]) mod q` be the least nonnegative residue. Require `0<=U<=L` and `U≡c (mod q)`.

Let `A` be the `N` by `N` real tridiagonal matrix with diagonal 1 at coordinate 1 and 2 at every later coordinate. It has entry −1 on both diagonals immediately adjacent to the main diagonal and zero elsewhere. Let `e` be its last standard basis vector. Form the symmetric real matrix

```text
     [ A     d     e  ]
M =  [ d^T   U    -h  ] .
     [ e^T  -h     2  ]
```

If `M` is singular, discard this instance. Otherwise solve `M x = e[N+1]`, where `e[N+1]` is the standard basis vector of length `N+2` at one-based coordinate `N+1`. Count this instance if `x[N+2]>0`. In particular, a zero last coordinate does not count.

The instance weight is
`(product_(j=1,...,N) w[s[j-1],d[j]]) * (sum_(k=0,...,order) a[k]*binom((U-c)//q,k))`.
The binomial is zero when its nonnegative upper index is smaller than its lower index.

## Answer

Let `R` be the least nonnegative residue modulo `p` of the sum of weights of the counted instances. Set `H` to the last history integer if the history is nonempty, or to one plus the incoming integer if the history is empty. Write exactly one JSON object at `/app/op126-m9/s0024.json` with sole key `response_count` and JSON integer value `p*H+R`. The file may occupy at most 600 UTF-8 bytes.
