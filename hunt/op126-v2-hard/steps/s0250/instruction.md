# s0025

Use the instance below.

```json
{"step":25,"tag":"51d58d745d32f45db41b0db58308d68c","bits":217,"degree":4,"q":11,"incoming":0}
```

## Instance

Read the integer `strip_count` in every file `/app/op126-m10/s0001.json` through `/app/op126-m10/s0024.json` in that order. These integers form the history. Join the tag, step, incoming integer, and history integers, in order, with colons. Use canonical unsigned decimal for each integer, including zero, and the literal tag. Encode the joined text as ASCII bytes `B`, and let `O` be the unsigned big-endian integer represented by `B`.

Use `p=2305843009213693951` and `S=2**bits`. In order, take the first `32*(11+(degree+1)*(degree+2)//2)` bytes of SHAKE-256 on `B` as consecutive 32-byte unsigned big-endian words. Consume words as follows. Every modulus returns the least nonnegative residue.

1. Set `N=S+(word mod S)` using the first word. Use one word each for `t=word mod 4` and `r=word mod q`.
2. For `lane=0,1`, in that order, consume four words `z0,z1,z2,z3`. Set
   - `b=S+(z0 mod S)`;
   - `a=11*b+((1+6*lane)*b)//10+(z1 mod (b//5))`;
   - `m=7*N*b-(N//2)*a+(z2 mod (b*max(1,N//64)))`;
   - `R=b*(N//16+1)+(z3 mod (b*(N//16+1)))`.
   Define this field to be `b*y-a*u`. Its lower boundary is `m-R`, and its upper boundary is `m+R`. Use a strict lower comparison when bit 254 of `z3` is set, and a strict upper comparison when bit 255 is set. Use weak comparison at each remaining boundary. Bit zero is the least significant bit.
3. For every `i=0,...,degree` and, within that loop, `j=0,...,degree-i`, take one word. Set `c[i,j]=1+((word+O) mod (p-1))` for `(i,j)=(0,0)` and `c[i,j]=1+(word mod (p-1))` for every other pair.

## Answer

A configuration is an integer pair `(x,y)`. Put `u=x-O` and require `0<=u<N` and `y≡t*u+r (mod q)`. For a qualifying pair set `v=(y-t*u-r)//q`. Keep the configuration exactly when both fields satisfy their specified lower and upper comparisons. Give it weight `sum c[i,j]*u**i*v**j` with the convention `0**0=1`. Sum the weights over all kept pairs and let `C` be the least nonnegative residue modulo `p` of the sum.

Let `H` be the last history integer when the history is nonempty, or `1+incoming` when it is empty. Write exactly one JSON object with sole key `strip_count` and JSON integer value `p*H+C` to `/app/op126-m10/s0025.json`. The file may occupy at most 550 UTF-8 bytes.

Do your best.
