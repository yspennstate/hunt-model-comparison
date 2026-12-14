# s0022

Use the instance below.

```json
{"step":22,"population":36495839,"slices":[[12,12,12,12,12],[12,11,10,12,13],[12,13,12,12,12],[11,11,12,11,13],[10,10,12,12,13],[12,13,10,12,10],[13,12,11,10,12],[11,12,12,13,10]],"orders":[20,20,20,21,20,21,20,21],"offsets":[859942302,453134321,46212798,298556798,576658556,602482099,570234859,918418102],"twists":[[[1,0,3,2,4],[24,62,43,5,11],[[1,1591222],[2,677833],[3,332212],[4,301946],[5,295650],[7,207058],[11,139331],[12,108213],[17,56174],[23,71839],[22978423,1]]],[[1,2,0,4,3],[35,61,75,59,53],[[1,754856],[2,795407],[3,344174],[4,173738],[5,122670],[7,100856],[11,92571],[12,118094],[17,58037],[23,31321],[26960932,1]]]],"upstream":null}
```

## Instance

Use the prime `p = 998244353`. Set the incoming integer to 0. Read `/app/op126-m3/s0001.json` through `/app/op126-m3/s0021.json` in increasing step order. From each object take its integers in the order `ordinary`, `alpha`, `beta`. Form the string `F` by writing the incoming integer followed by all those earlier integers in base ten, with a single comma between consecutive integers and with no spaces or trailing comma. For step 1, `F` consists of the incoming integer alone.

Rows and colors are indexed from 0. Let `g` be the length of the first row in `slices`, and let `L` be the number of rows. For row `j`, compute the 32 bytes of SHA-256 of the ASCII string formed by concatenating `F`, `/sizes/`, and the ordinary base-ten representation of `j`. Add the remainder of byte `c` modulo 3 to entry `c` of the row, using byte 0 for every color in row 0. Denote the resulting sizes by `k[j,c]`.

For each row `j`, compute the SHA-256 of the ASCII string formed by concatenating `F`, `/offset/`, and the ordinary base-ten representation of `j`. Interpret the 32 bytes as an unsigned big-endian integer. Add `offsets[j]` and reduce modulo `p`. Denote the resulting integer by `t[j]`. Put `r[j] = orders[j]`.

The vertex set is the disjoint union of `g` colors. Each color consists of `population` vertices labelled from 0 through `population - 1`. For each unordered two-element vertex set `{u,v}` let `W[u,v] = W[v,u]` be a standard normal, independently over the edges. Set the diagonal to zero. Use the centered Gaussian law of the edges conditioned on all row sums `sum_(v != u) W[u,v]` being zero, meaning the Gaussian regression law at that observation. Let `X[S]` be the sum of `W[u,v]` over the unordered edges inside `S`.

For row `j`, let `G` be an independent standard normal and put `Z[S] = X[S] + sqrt(t[j])*G` for all subsets. Within this one kernel the same `G` is used for both arguments. For positive variance, `H_m` is the unique monic polynomial of degree `m` orthogonal to lower-degree polynomials for the centered Gaussian law of `Z`. For zero variance take `H_m(Z)=Z**m`.

Let `A[j]` consist of all subsets containing exactly `k[j,c]` vertices of every color `c`. Put `A[L] = A[0]`. Define the matrix `M[j]`, with rows indexed by `A[j]` and columns by `A[j+1]`, to have entry
`E[H_r[j](Z[S]) H_r[j](Z[T])]` at row `S`, column `T`, with both Hermite degrees equal to `r[j]`. Their product `B = M[0] M[1] ... M[L-1]` has rows and columns on `A[0]`.

## Answer

Each entry in `twists` is `[images,powers,inventory]`. On the labels of one color, define a permutation `Q` using `inventory`. Process each pair `[ell,count]` in the listed order, making `count` cycles of length `ell` from consecutive unused labels in increasing order. Each cycle sends each label to its successor and sends its last label to its first. Define `pi(c,x) = (images[c], Q^powers[c](x))`. Apply `pi` to each vertex of a set to define `pi(S)`. The two entries in `twists`, in order, give `pi_alpha` and `pi_beta`.

Write `/app/op126-m3/s0022.json` as one JSON object with exactly the three keys below. Use JSON integers from 0 through `p-1` and at most 4096 bytes. To reduce a rational result modulo `p`, multiply its numerator by the modular inverse of its denominator. All reduced denominators are invertible.

- `ordinary`: the sum of `B[S,S]` over `S` in `A[0]`, reduced modulo `p`.
- `alpha`: the sum of `B[S,pi_alpha(S)]` over `S` in `A[0]`, reduced modulo `p`.
- `beta`: the sum of `B[S,pi_beta(S)]` over `S` in `A[0]`, reduced modulo `p`.

Time limit is 120 seconds on 4 CPUs with 8 GB RAM and no network.
