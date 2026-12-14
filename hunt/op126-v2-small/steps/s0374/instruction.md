# s0024

Use the instance below.

```json
{"step":24,"cells":200994478048819062,"phases":6,"rotation":16,"colors":3,"orders":[12,10,10],"public_integer":172255331877391617610676395820086542927}
```

Set `p=786433` and `B=p**3`. Read the integer `moment_signature` from all files `/app/op126-m15/s0001.json` through `/app/op126-m15/s0023.json` in order. For every consecutive pair of read integers `u,v`, require `v//B=u`. Let `A` be the last integer read.

## Instance

Write `m=rotation`, `h=phases`, and `l=colors`. Take the first `6*h+6*m+5+3*l` bytes of SHAKE-256 of the ASCII string consisting of the decimal expansion of `public_integer`, one colon, and the decimal expansion of `A`, with no whitespace or leading zeros. Consume bytes from left to right as follows.

1. For each of the `h` phases from 0 upward and each of the bit transitions `00,01,10` in that order, take two bytes `u,v`. Give the transition the mark `(u mod m, v mod 2)`.
2. For each type index `r=0,...,2*m-1` and component `j=0,1,2` in that order, set `f[j](r)=(next byte mod 3)-1`.
3. Set `c0,...,c4` to one plus the next five bytes, individually reduced modulo 29 before adding one.
4. For each color index `k=0,...,l-1`, in order, take three bytes `u,v,w`, and set `t=3+(u mod 59)` and `qk=(1+(v mod (t-1)))/t`. Set `sk=1+w`, and add `(p-1)*A` to `s0`.

The vertices are all indexed binary strings with `cells*h+1` bits, first and last bit zero, and no consecutive ones. The successive transitions are indexed from zero and have phases repeating from 0 to `h-1`. The type of a vertex is the ordered product of all its transition marks, starting at `(0,0)`. Multiply marks by
`(a,e)*(b,f)=((a+(-1)**e*b) mod m,(e+f) mod 2)`. The index of type `(a,e)` is `r=2*a+e`.

Use the complete simple graph on these vertices. Distinct vertices of the same type are still joined by an edge. For endpoints of types `(a,e),(b,f)`, let `d=min(abs(a-b),m-abs(a-b))`. Their edge color is
`(c0*(a+b)**2+c1*(e+f)+c2*e*f+c3*d**2+c4*a*b) mod l`.
For each unordered edge of color `k`, draw its own independent Bernoulli variable `J` with probability `qk` of one, and use the centered entry `X=sk*(J-qk)`. The two ordered entries for that edge use the same draw. Set every diagonal entry to zero.

For `j=0,1,2`, define `Yj=sum over vertices x of f[j](type index of x) times (sum over vertices y distinct from x of f[(j+1) mod 3](type index of y) times X of the edge {x,y})`.

## Answer

Let `(a,b,c)=orders`. Compute the three values below.

- `V` is the sum of `(r+1)**3` over all vertices with their type indices `r`.
- `K` is the joint cumulant with `a` copies of `Y0`, `b` copies of `Y1`, and `c` copies of `Y2`.
- `M=E[Y0**a * Y1**b * Y2**c]`. A zeroth power is one even at zero.

Reduce each value to its least nonnegative residue modulo `p`. For rational values, reduce numerator times inverse denominator modulo `p`. All probability denominators divide powers of integers below `p`,.

Write exactly one JSON object at `/app/op126-m15/s0024.json`, with the sole key `moment_signature` and JSON integer value `B*A+(V*p+K)*p+M`. The file may occupy at most 1200 UTF-8 bytes.
