# s0015

A binary edge label contributes its value to the degree of each endpoint.

```json
{"step":15,"tag":"648394be28fb518a8cb12b4e656ff9fc","gates":22,"span":2,"chords":false,"kinds":2,"core":11,"bits":124,"mark":1}
```

Read the integer `deletion_mass` from each file `/app/op126-m8/s0001.json` through `/app/op126-m8/s0014.json` in order. These integers form the history. Use 0 as the incoming integer. Join the tag, the decimal step, the decimal incoming integer, and the history integers in order using colons. Encode this string in ASCII. Read words from its SHAKE-256 digest in order, with 32 bytes per unsigned big-endian word. If `E` is the number of gate pairs defined below, take exactly `32*(5*gates+11*kinds+3*E+1)` bytes. Let `p=65521`. Every weight is one plus the corresponding word modulo `p-1`. Every private leaf count is `2**(bits-1) + (word mod 2**(bits-1))`.

## Instance

1. Make gates labelled `0,...,gates-1`. Form the set of unordered gate pairs by pairing each gate `a` with `(a+d) mod gates` for each `d=1,...,span`. If `chords` is true, also include `(a,a+4)` for every nonnegative multiple of 5 with `a+4<gates`. Write each pair in increasing order, remove repeats, and sort the resulting list lexicographically. Gate 0 and gate `gates-1` are the two readout gates.
2. For each gate in increasing order consume five words. From the first word take `q=3+(word mod 2)` except that each readout gate uses `q=4` and still consumes the word. Set the target to the second word modulo `q` and consume the third as a private leaf count. The next two words give the weights for labels 0 and 1 on each of those leaf edges, in that order. All leaves are distinct and unconstrained.
3. For each kind `j=0,...,kinds-1` consume 11 words. The clique of this kind has `core-2*j` vertices. For every vertex in it the target is the first word modulo 3, and the private leaf count comes from the second word. Use the next eight words as four weight pairs, each in the order 0 then 1. These are the weights for a private leaf edge, for an edge within the clique, for an edge from a clique vertex to the smaller gate in its pair, and for an edge from a clique vertex to the larger gate in its pair. The last word gives a weight applied once per copy of the clique.
4. For each gate pair in sorted order consume three words. The first word modulo `kinds` selects a kind. Add a fresh copy of its clique, with every clique vertex joined to both gates. Add one direct edge between the two gates, with its weights for 0 and 1 given by the remaining two words. The vertices and all leaves of a new copy are distinct from those of all other copies.
5. Reduce the final word modulo `mark` to get the residue target. For a pair `(a,b)` let `M[a,b]` count its direct edge and the edges internal to its clique that carry a 1. Edges from the clique to the two gates and private leaf edges do not contribute. If `mark>1`, the residue is the sum below modulo `mark`.
   `sum_(a,b) (1+((a+b) mod (mark-1)))*M[a,b]`. If `mark=1`, the checksum is 0.

## Answer

The weight of an assignment is the product of its edge weights and the one weight for each clique copy. Every clique vertex must have degree congruent to its target modulo 3. Every gate except the two readout gates must have degree congruent to its target modulo its own `q`. At the readout gates ignore the two targets. The residue must equal its target.

For `r,s=0,1,2,3`, let `D[r,s]` be the least nonnegative residue modulo `p` of the total weight of all assignments that satisfy the constraints and have degrees congruent to `r` at gate 0 and `s` at gate `gates-1`, both modulo 4. The degrees include the private leaf edges and the direct gate edges.

Start `H` at the last history integer, or at one plus the incoming integer if the history is empty. In order of increasing `r` and then increasing `s`, set `H = p*H + D[r,s]` once for each entry. Write exactly one JSON object at `/app/op126-m8/s0015.json` with sole key `deletion_mass` and JSON integer value `H`. The file may occupy at most 2048 UTF-8 bytes.
