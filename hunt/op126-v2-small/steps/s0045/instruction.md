# s0020

Use the instance below.

```json
{"step":20,"modulus":16,"band":0,"faces":[[[786433,786434,786435],[3955645,5658397,7028531],[1974541,1307076,1338779],[2,5,7]],[[786434,786436,786438],[1354623,4314215,2158113],[2965404,4198196,6861754],[5,6,7]],[[786435,786438,786441],[3196658,4928804,440730],[5055066,3230463,2653322],[5,7,1]],[[786436,786440,786444],[6059402,2134958,5121312],[6181541,1995070,5787728],[3,6,1]],[[786437,786442,786447],[1990922,3919011,1885195],[2661739,3808292,1086228],[1,3,1]],[[786438,786444,786450],[499899,1912168,2803574],[3492983,5976170,4524057],[6,4,7]]],"grammar":[[0,1,1,1],[6,1,2,1],[7,1,3,1],[8,1,4,1],[9,1,5,1],[5,13,0,9],[11,20,5,12],[12,27,5,15],[13,34,5,18],[14,41,5,21],[15,48,5,24],[10,1,16,1]],"upstream":null,"copies":3711916}
```

The prime is `p = 7340033`. Read `/app/op126-m2/s0019.json` and use the integers at `free`, `twisted`, `filtered`, in that order, as `(u,v,w)`. In face 0 add `u` to single weight 0, `v` to overlap weight 0, and `w` to overlap weight 1, reducing those three weights modulo `p`. Put `K = modulus` and `h = 2*((band + u + v + w) mod (K/2))`.

The face indices start at 0 and each initially names its one-letter word. Each row `[left,a,right,b]` of `grammar` defines the next word index, in order, as `a` concatenated copies of word `left` followed by `b` concatenated copies of word `right`. Call the final word `W`. Put `R=copies`. Arrange `R` copies of `W` in order around a ring of columns, with positions distinguished.

Each column has the face of its letter. A face is `[sizes,single,overlap,mask]`. Channel `i` consists of `sizes[i]` distinct labelled vertices. Add an undirected edge between every pair of vertices in different channels of the same column. For a column followed clockwise by another column, join every vertex in its channel `i` to every vertex in the next column's channel `j` when bit `j` of `mask[i]` in the first column is 1. Channel 0 uses the least significant bit. This rule includes the seam from the last column to the first. Let `G` be the resulting graph.

Let `A` have diagonal 1, entry -1 on edges of `G`, and entry 0 elsewhere. Let `b_i` be minus the degree of vertex `i`, and put `L = 1 + 2*sum_i degree(i)`. For a state `(s,x,y)` with `s` in `{-1,+1}` and `x,y` sign vectors on `G`, the update applies the sign function coordinatewise to

```
(L*s + b^T*x + b^T*y, b*s + A*y, b*s + A*x).
```

Restrict attention to states with `s = +1`. A two-cycle is an unordered pair of distinct states that map to one another. Rotation moves every column forward by one whole copy of `W`, preserving the within-copy position, channel, and vertex label. Keep only two-cycles for which a state has least positive rotation period `R` as an ordered sign state. Count rotation classes of the retained two-cycles once each. A class is **twisted** when rotating a state by `R/2` copies produces the other state of its two-cycle. All remaining classes are **free**.

In either state of any representative of a class, the weight at a vertex is 1 for `(-1,-1)`, the channel's single weight for opposite signs, and its overlap weight for `(+1,+1)`, using the two coordinates of `x,y` at that vertex. The class weight is the product over vertices. Let `H` be the number of vertices with opposite signs.

Write `/app/op126-m2/s0020.json` as a single JSON object with exactly the following keys. Encode each value as a JSON integer in `0,...,p-1` and keep the file at most 4096 bytes.

- `free`: the sum of class weights of all free classes, modulo `p`.
- `twisted`: the sum of class weights of all twisted classes, modulo `p`.
- `filtered`: the sum of class weights over both types with `H mod K = h`, modulo `p`.

Time limit is 120 s on 4 CPUs with 8 GB RAM and no network.
