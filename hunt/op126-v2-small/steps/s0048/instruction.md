# s0023

Use the instance below.

```json
{"step":23,"modulus":16,"band":0,"faces":[[[6291457,6291458,6291459],[7108536,1666805,878140],[6279184,2037419,5369920],[7,2,7]],[[6291458,6291460,6291462],[435368,7095159,944779],[1937403,6190863,3227480],[7,2,3]],[[6291459,6291462,6291465],[3168755,2144480,1632606],[5254592,4510390,4830019],[1,7,6]],[[6291460,6291464,6291468],[4525688,6709147,5926482],[38133,4513918,5383328],[7,6,2]],[[6291461,6291466,6291471],[5954650,2621873,4373989],[2765,877718,4131986],[7,1,1]],[[6291462,6291468,6291474],[4649508,6789134,3259793],[3470847,6733362,3817920],[2,7,7]]],"grammar":[[0,1,1,1],[6,1,2,1],[7,1,3,1],[8,1,4,1],[9,1,5,1],[5,13,3,9],[11,20,2,12],[12,27,1,15],[13,34,0,18],[14,41,13,21],[15,48,13,24],[16,55,13,27],[17,62,13,30],[10,1,18,1]],"upstream":null,"copies":85374068}
```

The prime is `p = 7340033`. Read `/app/op126-m2/s0022.json` and use the integers at `free`, `twisted`, `filtered`, in that order, as `(u,v,w)`. In face 0 add `u` to single weight 0, `v` to overlap weight 0, and `w` to overlap weight 1, reducing those three weights modulo `p`. Put `K = modulus` and `h = 2*((band + u + v + w) mod (K/2))`.

The face indices start at 0 and each initially names its one-letter word. Each row `[left,a,right,b]` of `grammar` defines the next word index, in order, as `a` concatenated copies of word `left` followed by `b` concatenated copies of word `right`. Call the final word `W`. Put `R=copies`. Arrange `R` copies of `W` in order around a ring of columns, with positions distinguished.

Each column has the face of its letter. A face is `[sizes,single,overlap,mask]`. Channel `i` consists of `sizes[i]` distinct labelled vertices. Add an undirected edge between every pair of vertices in different channels of the same column. For a column followed clockwise by another column, join every vertex in its channel `i` to every vertex in the next column's channel `j` when bit `j` of `mask[i]` in the first column is 1. Channel 0 uses the least significant bit. This rule includes the seam from the last column to the first. Let `G` be the resulting graph.

Let `A` have diagonal 1, entry -1 on edges of `G`, and entry 0 elsewhere. Let `b_i` be minus the degree of vertex `i`, and put `L = 1 + 2*sum_i degree(i)`. For a state `(s,x,y)` with `s` in `{-1,+1}` and `x,y` sign vectors on `G`, the update applies the sign function coordinatewise to

```
(L*s + b^T*x + b^T*y, b*s + A*y, b*s + A*x).
```

Restrict attention to states with `s = +1`. A two-cycle is an unordered pair of distinct states that map to one another. Rotation moves every column forward by one whole copy of `W`, preserving the within-copy position, channel, and vertex label. Keep only two-cycles for which a state has least positive rotation period `R` as an ordered sign state. Count rotation classes of the retained two-cycles once each. A class is **twisted** when rotating a state by `R/2` copies produces the other state of its two-cycle. All remaining classes are **free**.

In either state of any representative of a class, the weight at a vertex is 1 for `(-1,-1)`, the channel's single weight for opposite signs, and its overlap weight for `(+1,+1)`, using the two coordinates of `x,y` at that vertex. The class weight is the product over vertices. Let `H` be the number of vertices with opposite signs.

Write `/app/op126-m2/s0023.json` as a single JSON object with exactly the following keys. Encode each value as a JSON integer in `0,...,p-1` and keep the file at most 4096 bytes.

- `free`: the sum of class weights of all free classes, modulo `p`.
- `twisted`: the sum of class weights of all twisted classes, modulo `p`.
- `filtered`: the sum of class weights over both types with `H mod K = h`, modulo `p`.

Time limit is 120 s on 4 CPUs with 8 GB RAM and no network.
