# s0017

Use the instance below.

```json
{"step":17,"tag":"ff84e6790e3db090719a3cbc758716b6","bits":118,"groups":5,"fields":5,"modulus":3,"divisor":2,"incoming":0}
```

## Instance

Read the integer `flip_profile` in every file `/app/op126-m11/s0001.json` through `/app/op126-m11/s0016.json` in that order. These integers form the history. Join the tag, step, incoming integer, and history integers, in order, with colons. Use the literal tag and canonical unsigned decimal for each integer. Let `B` be the ASCII bytes of the joined text and `O` its unsigned big-endian integer. Use `q=modulus`, `g=groups`, `f=fields`, `S=2**bits`, and `p=2147483647`. Take the first `32*(2+g*(3+3*f))` bytes of SHAKE-256 on `B` as consecutive 32-byte unsigned big-endian words. The notation `z mod m` always means the least nonnegative remainder, including for negative `z`.

1. From the first two words `w0,w1`, set `L=S+(w0 mod S)` and `J=w1 mod q`.
2. For each block `i=0,...,g-1`, take the next three words `w0,w1,w2`. Set `left_i=-3*L-(w0 mod L)`, `right_i=3*L+(w1 mod L)` and `c_i=1` when `i=0`. Otherwise set `c_i=1+(w2 mod max(1,q-1))`.
3. Within that block, for each gate `j=0,...,f-1`, take the next three words `z0,z1,z2`. Assign the gate the values `a=(z0 mod 15)-7`, `b=-a*(L//2)+(z1 mod (4*L+1))-2*L`, `d=1+(z2 mod divisor)`, and `e=(z2//256) mod 2`. The gate is red if `i+j` is even, and blue otherwise. At relative time `t` and integer mark `u_i`, the gate flips when the truth value of `d*u_i < a*t+b` differs from `e`. Equality makes the comparison false.

Let `R` be the number of red gates with `e=1`, and `U` the number of blue gates with `e=1`.

## Answer

A configuration is an integer tuple `(T,u_0,...,u_(g-1))`, where `O<=T<O+L`, `left_i<=u_i<right_i` for each block, and `t=T-O`. All gates in a block see its same mark `u_i`. Keep a configuration if it gives exactly `R` red flips, exactly `U` blue flips, and `(sum_i c_i*u_i) mod q = J`. Let `C` be the least nonnegative residue modulo `p` of the number kept. Let `M` be the least nonnegative residue modulo `p` of the sum of `T+1` over all configurations kept.

Let `H` be the last history integer when the history is nonempty, or `1+incoming` when it is empty. Write exactly one JSON object with sole key `flip_profile` and JSON integer value `p**2*H+p*M+C` to `/app/op126-m11/s0017.json`. The file may occupy at most 1024 UTF-8 bytes.
