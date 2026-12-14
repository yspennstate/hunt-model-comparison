# s0015

Use the instance below.

```json
{"step":15,"tag":"f940057d941906b951770be2915cd429","size":101,"rank":10,"groups":3,"modulus":4,"cycles":true,"edge_residue":false}
```

Set `p=998244353`, `iota=911660635` and `B=p**4`. Read the integer `cut_signature` in each of `/app/op126-m13/s0001.json` through `/app/op126-m13/s0014.json` in order. For consecutive integers `a,b`, require `b//B=a`. Let `A` be the last integer read.

## Instance

There are `size` pairs of vertices. Pair `j`, with `0<=j<size`, has vertex numbers `2*j` and `2*j+1`. Write `r=rank`, `g=groups` and `m=modulus`. Literal `xor` denotes addition modulo two on bits. All bit offsets below are zero-based, starting at the low bit.

Order the defect pair list as follows. First, for `a=0,...,r-1`, append `(g+a+1,1+(a mod g))`. If `cycles` is true, next consider `a=0,...,r-1`, and within each `a` consider `b=0,...,a-1`. Append `(g+a+1,g+b+1)` when `a mod g=b mod g`. Entries in this list are **pair indices**.

Join the tag, the decimal step and the unsigned decimal integer `A` with literal colons, without spaces, newline or leading zeroes in the two integers. Use the first `4*(1+size+size*(size-1)//2+L)` bytes of SHAKE-256 of that ASCII string, where `L` is the length of the defect pair list. Consume these as four-byte unsigned big-endian words.

1. The first word reduced modulo `m` is the required residue `R`.
2. Take one word `v` for each pair `j` in increasing order. The eligible bits of this pair satisfy `x[2*j+1]=x[2*j] xor (v bit 0)`. Also pin `x[2*j]` to bit 1 of `v` if `j=0` or `j=size-1`. For copy `k=0,1`, the unary phase coefficient is `(v>>(10+2*k)) mod 4` and the unary residue coefficient is `(v>>(2+2*k)) mod 4`. The two parity marks at this copy are bits `6+k` and `8+k` of `v`.
3. Take one word `v` for each pair of pair indices `j<k` in lexicographic order. Its comparison bit is `x[2*j+(v bit 0)] xor x[2*k+(v bit 1)] xor (v bit 2)`. Its phase coefficient is `(v>>3) mod 4`. Its residue coefficient is `(v>>5) mod 4` if `edge_residue` is true, and zero otherwise.
4. Take one word `v` for each defect pair `(j,k)` in the listed order. Its comparison bit is `x[2*j+(v bit 0)] xor x[2*k+(v bit 1)] xor (v bit 2)`. Put `a=2+((v>>3) mod 251)`. Its factor for comparison bit one is the residue `2*a/(1+a*a)` in the field of integers modulo `p`, using multiplicative inversion. Its factor for comparison bit zero is one.

## Answer

For an eligible assignment `x`, let `Q(x)` be the integer sum of the unary phase coefficients times their vertex bits and the phase coefficients from rule 3 times their comparison bits. Define `S(x)` by the same two sums with the residue coefficients. For `t=1,2`, let `M_t(x)` be the sum modulo 2 of the vertex bits times their corresponding parity marks. Define the weight `W(x)` as `iota**(Q(x) mod 4)` times the product of all defect factors, reduced modulo `p`.

Sum over the eligible assignments with `S(x) mod m=R`. Let `Z` be the sum of the weights `W(x)`; let `U` and `V` be the sums of `W(x)*(-1)**M_1(x)` and `W(x)*(-1)**M_2(x)`, respectively. Let `H` be the sum over all eligible assignments, with no residue restriction, of the product of their defect factors, with no phase multiplier. Reduce each of `Z,U,V,H` to its least nonnegative residue modulo `p`. An empty sum is zero. Count each assignment once.

Write exactly one JSON object in `/app/op126-m13/s0015.json` with the sole key `cut_signature` and the JSON integer value `B*A+((Z*p+U)*p+V)*p+H`. The file may occupy at most 1100 UTF-8 bytes.
