# s0017

Use the instance below.

```json
{"step":17,"tag":"613914872d9febfab8368784561159be","classes":6,"length":17,"offset":5}
```

Read the `replica_mass` integer from every file `/app/op126-m7/s0001.json` through `/app/op126-m7/s0016.json` in increasing order. These integers are the history. Set the incoming integer to 0. Join the `tag`, the decimal `step`, the decimal incoming integer, and the decimal history integers in order, with a colon between fields. Use ASCII and decimal integers without leading zeros. From SHAKE-256 of this string, take exactly `4*(classes*(length+5)+25)` bytes in digest order and read each group of four bytes as one unsigned big-endian word.

## Instance

Use `p = 257` and `g = 3`. Take the first `classes*(length+5)` words in `classes` consecutive rows of `length+5` words. Index rows from 0.

- In row `i`, let `w[i]` be 1 for row 0 and `offset + 2*i + (first word mod 2)` for all other rows. Consume the first word in every row.
- The next four words give `u[i,+1], u[i,-1], v[i,+1], v[i,-1]` in that order. Each weight is one plus the word modulo 11.
- Of the final `length` words in the row, reduce the first `length-1` modulo `p` and set the last to one plus its remainder modulo `p-1`. Interpret the resulting digits in base `p`, least significant digit first, to get `N[i]`.

For the population, take `N[i]` distinct labelled coordinates of each class `i`. A pair `(x,y)` consists of two assignments of signs in `{-1,+1}` to all these coordinates. At a coordinate `a` of class `i`, its factor in the pair weight is `u[i,x[a]] * v[i,y[a]]`. The pair weight `M(x,y)` is the product of these factors over coordinates. Count ordered pairs.

Put `W = sum_i N[i]*w[i]` and `C = sum_i N[i]*w[i]^2`. For a pair, let `D` be the sum of `w[i]` over the coordinates of class `i` at which the signs disagree, summed over all classes. Its signed overlap `S` is the sum over all coordinates `a` of the class weight of `a` times `x[a]*y[a]`.

## Answer

Take the next word after the rows and set `b = 1 + floor(W*(29+(word mod 63))/(p-1))`. Read the remaining words as 12 consecutive pairs. In pair `j` let `alpha[j]` be one plus the first word modulo `p-1`, and let `beta[j]` be four times the second word reduced modulo 64.

For each `j` in order let `R[j]` be the least nonnegative residue modulo `p` of this sum:
```text
sum over ordered (x,y) with abs(S) >= b:
    M(x,y) * g^((alpha[j]*(S^2-C) + beta[j]*D) mod (p-1))
```
The cutoff compares ordinary integers before any modular reduction. Exponents use their least nonnegative residue.

Start `H` at the last history integer, or at one plus the incoming integer if the history is empty. For each of the 12 residues in order, set `H = p*H + R[j]`. Write exactly one JSON object to `/app/op126-m7/s0017.json` whose sole key is `replica_mass` and whose value is the JSON integer `H`. The file may use at most 1024 UTF-8 bytes.
