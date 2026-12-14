# s0016

Use the instance below.

```json
{"step":16,"population":24302175,"slices":[[10,10,10,10],[8,9,8,8],[11,10,11,9],[8,10,9,8],[10,10,8,9],[11,8,9,11]],"orders":[14,14,13,13,13,14],"offsets":[835154418,702732903,350763414,207462815,277509805,341331069],"twists":[[[1,0,2,3],[100,6,60,30],[[1,1128116],[2,238879],[3,138309],[4,254354],[5,83237],[7,157617],[11,71359],[12,56944],[17,33772],[23,46147],[16640672,1]]],[[2,0,1,3],[78,13,42,18],[[1,889442],[2,391529],[3,193824],[4,205867],[5,187895],[7,129213],[11,53362],[12,61751],[17,35871],[23,32313],[16699769,1]]]],"upstream":null}
```

## Instance

Use the prime `p = 998244353`. Set the incoming integer to 0. Read `/app/op126-m3/s0001.json` through `/app/op126-m3/s0015.json` in increasing step order. From each object take its integers in the order `ordinary`, `alpha`, `beta`. Form the string `F` by writing the incoming integer followed by all those earlier integers in base ten, with a single comma between consecutive integers and with no spaces or trailing comma. For step 1, `F` consists of the incoming integer alone.

Rows and colors are indexed from 0. Let `g` be the length of the first row in `slices`, and let `L` be the number of rows. For row `j`, compute the 32 bytes of SHA-256 of the ASCII string formed by concatenating `F`, `/sizes/`, and the ordinary base-ten representation of `j`. Add the remainder of byte `c` modulo 3 to entry `c` of the row, using byte 0 for every color in row 0. Denote the resulting sizes by `k[j,c]`.

For each row `j`, compute the SHA-256 of the ASCII string formed by concatenating `F`, `/offset/`, and the ordinary base-ten representation of `j`. Interpret the 32 bytes as an unsigned big-endian integer. Add `offsets[j]` and reduce modulo `p`. Denote the resulting integer by `t[j]`. Put `r[j] = orders[j]`.

The vertex set is the disjoint union of `g` colors. Each color consists of `population` vertices labelled from 0 through `population - 1`. For each unordered two-element vertex set `{u,v}` let `W[u,v] = W[v,u]` be a standard normal, independently over the edges. Set the diagonal to zero. Use the centered Gaussian law of the edges conditioned on all row sums `sum_(v != u) W[u,v]` being zero, meaning the Gaussian regression law at that observation. Let `X[S]` be the sum of `W[u,v]` over the unordered edges inside `S`.

For row `j`, let `G` be an independent standard normal and put `Z[S] = X[S] + sqrt(t[j])*G` for all subsets. Within this one kernel the same `G` is used for both arguments. For positive variance, `H_m` is the unique monic polynomial of degree `m` orthogonal to lower-degree polynomials for the centered Gaussian law of `Z`. For zero variance take `H_m(Z)=Z**m`.

Let `A[j]` consist of all subsets containing exactly `k[j,c]` vertices of every color `c`. Put `A[L] = A[0]`. Define the matrix `M[j]`, with rows indexed by `A[j]` and columns by `A[j+1]`, to have entry
`E[H_r[j](Z[S]) H_r[j](Z[T])]` at row `S`, column `T`, with both Hermite degrees equal to `r[j]`. Their product `B = M[0] M[1] ... M[L-1]` has rows and columns on `A[0]`.

## Answer

Each entry in `twists` is `[images,powers,inventory]`. On the labels of one color, define a permutation `Q` using `inventory`. Process each pair `[ell,count]` in the listed order, making `count` cycles of length `ell` from consecutive unused labels in increasing order. Each cycle sends each label to its successor and sends its last label to its first. Define `pi(c,x) = (images[c], Q^powers[c](x))`. Apply `pi` to each vertex of a set to define `pi(S)`. The two entries in `twists`, in order, give `pi_alpha` and `pi_beta`.

Write `/app/op126-m3/s0016.json` as one JSON object with exactly the three keys below. Use JSON integers from 0 through `p-1` and at most 4096 bytes. To reduce a rational result modulo `p`, multiply its numerator by the modular inverse of its denominator. All reduced denominators are invertible.

- `ordinary`: the sum of `B[S,S]` over `S` in `A[0]`, reduced modulo `p`.
- `alpha`: the sum of `B[S,pi_alpha(S)]` over `S` in `A[0]`, reduced modulo `p`.
- `beta`: the sum of `B[S,pi_beta(S)]` over `S` in `A[0]`, reduced modulo `p`.

Time limit is 240 seconds on 4 CPUs with 8 GB RAM and no network.
