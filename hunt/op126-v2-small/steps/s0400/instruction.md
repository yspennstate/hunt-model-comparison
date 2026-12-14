# s0025

```json
{"step":25,"counts":[12,11,10],"levels":6,"modulus":4,"components":4,"public_integer":139377298905410479036900268732120819386}
```

## Instance

Set `p=786433` and `B=p**3`. Read the integers at key `graph_profile` from files `/app/op126-m16/s0001.json` through `/app/op126-m16/s0024.json` in that order. For each consecutive pair `u,v`, require `v//B=u`. Let `A` be the last integer read. Let `L=levels` and `q=modulus`.
Join the decimal expansions of `public_integer` and `A` with one colon and use ASCII with no leading zeros or whitespace. Take the first `15*L+1` bytes of SHAKE-256 of this string.

- In increasing order of `h=0,...,L-1` and then `i=0,1,2`, set `w[h,i]` to one plus the next byte modulo 29. Add `29*A` to `w[0,0]`.
- In increasing order of `h=0,...,L-1` and then of the pairs `(i,j)` with `0<=i<=j<=2` in lexicographic order, take two bytes. Set `u[h,i,j]` and `v[h,i,j]` respectively to one plus each byte modulo 11.
- Let `r` be the final byte modulo `q`.

Take `counts[i]` distinct labelled vertices of type `i` for each `i=0,1,2`. A mark assignment gives every vertex an integer in `0,...,L-1`. Its weight is the product of `w[h,i]` over vertices with their assigned marks `h` and types `i`.

For each unordered pair of distinct vertices with sorted types `i,j`, independently draw an integer `X`. Its probabilities at `h+2` and `-h-2` are `u[h,i,j]/400` and `v[h,i,j]/400` for each `h=0,...,L-1`. Assign the remaining probability to zero.

Consider all simple undirected graphs on the full labelled vertex set in which each present edge is labelled `+1` or `-1`. For a graph and a mark assignment, take the event that every present edge has its prescribed sign for `X` and satisfies `abs(X)>m+1` at both endpoints, where `m` is the endpoint's mark. The graph's weight is the sum over mark assignments of their weights times these event probabilities. Keep a graph exactly when the sum of its edge labels is congruent to `r` modulo `q`.

## Answer

Let `T` be the sum of weights of all kept graphs, `C` the sum for the kept connected graphs, and `S` the sum for kept graphs with exactly `components` connected components. Count isolated vertices as connected components. Reduce each sum to its least nonnegative residue modulo `p`, using the modular inverse of its denominator for rational values.

Write exactly one JSON object to `/app/op126-m16/s0025.json`, with sole key `graph_profile` and JSON integer value `B*A+(T*p+C)*p+S`. The file may use at most 1000 UTF-8 bytes. The task has no network access.
