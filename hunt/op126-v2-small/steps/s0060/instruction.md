# s0010

Use the instance below.

```json
{"step":10,"population":18368245,"slices":[[8,8,8],[8,8,7],[9,7,7],[8,9,7]],"orders":[9,8,8,9],"offsets":[528972700,418914276,7726417,715138947],"twists":[[[0,1,2],[49,81,19],[[1,679699],[2,396889],[3,240601],[4,198294],[5,80636],[7,105109],[11,59576],[12,50043],[17,18430],[23,26016],[12073316,1]]],[[2,0,1],[64,24,99],[[1,716854],[2,384180],[3,204169],[4,117003],[5,121178],[7,62895],[11,33736],[12,44652],[17,32207],[23,20355],[12833753,1]]]],"upstream":null}
```

## Instance

Use the prime `p = 998244353`. Set the incoming integer to 0. Read `/app/op126-m3/s0001.json` through `/app/op126-m3/s0009.json` in increasing step order. From each object take its integers in the order `ordinary`, `alpha`, `beta`. Form the string `F` by writing the incoming integer followed by all those earlier integers in base ten, with a single comma between consecutive integers and with no spaces or trailing comma. For step 1, `F` consists of the incoming integer alone.

Rows and colors are indexed from 0. Let `g` be the length of the first row in `slices`, and let `L` be the number of rows. For row `j`, compute the 32 bytes of SHA-256 of the ASCII string formed by concatenating `F`, `/sizes/`, and the ordinary base-ten representation of `j`. Add the remainder of byte `c` modulo 3 to entry `c` of the row, using byte 0 for every color in row 0. Denote the resulting sizes by `k[j,c]`.

For each row `j`, compute the SHA-256 of the ASCII string formed by concatenating `F`, `/offset/`, and the ordinary base-ten representation of `j`. Interpret the 32 bytes as an unsigned big-endian integer. Add `offsets[j]` and reduce modulo `p`. Denote the resulting integer by `t[j]`. Put `r[j] = orders[j]`.

The vertex set is the disjoint union of `g` colors. Each color consists of `population` vertices labelled from 0 through `population - 1`. For each unordered two-element vertex set `{u,v}` let `W[u,v] = W[v,u]` be a standard normal, independently over the edges. Set the diagonal to zero. Use the centered Gaussian law of the edges conditioned on all row sums `sum_(v != u) W[u,v]` being zero, meaning the Gaussian regression law at that observation. Let `X[S]` be the sum of `W[u,v]` over the unordered edges inside `S`.

For row `j`, let `G` be an independent standard normal and put `Z[S] = X[S] + sqrt(t[j])*G` for all subsets. Within this one kernel the same `G` is used for both arguments. For positive variance, `H_m` is the unique monic polynomial of degree `m` orthogonal to lower-degree polynomials for the centered Gaussian law of `Z`. For zero variance take `H_m(Z)=Z**m`.

Let `A[j]` consist of all subsets containing exactly `k[j,c]` vertices of every color `c`. Put `A[L] = A[0]`. Define the matrix `M[j]`, with rows indexed by `A[j]` and columns by `A[j+1]`, to have entry
`E[H_r[j](Z[S]) H_r[j](Z[T])]` at row `S`, column `T`, with both Hermite degrees equal to `r[j]`. Their product `B = M[0] M[1] ... M[L-1]` has rows and columns on `A[0]`.

## Answer

Each entry in `twists` is `[images,powers,inventory]`. On the labels of one color, define a permutation `Q` using `inventory`. Process each pair `[ell,count]` in the listed order, making `count` cycles of length `ell` from consecutive unused labels in increasing order. Each cycle sends each label to its successor and sends its last label to its first. Define `pi(c,x) = (images[c], Q^powers[c](x))`. Apply `pi` to each vertex of a set to define `pi(S)`. The two entries in `twists`, in order, give `pi_alpha` and `pi_beta`.

Write `/app/op126-m3/s0010.json` as one JSON object with exactly the three keys below. Use JSON integers from 0 through `p-1` and at most 4096 bytes. To reduce a rational result modulo `p`, multiply its numerator by the modular inverse of its denominator. All reduced denominators are invertible.

- `ordinary`: the sum of `B[S,S]` over `S` in `A[0]`, reduced modulo `p`.
- `alpha`: the sum of `B[S,pi_alpha(S)]` over `S` in `A[0]`, reduced modulo `p`.
- `beta`: the sum of `B[S,pi_beta(S)]` over `S` in `A[0]`, reduced modulo `p`.

Time limit is 240 seconds on 4 CPUs with 8 GB RAM and no network.
