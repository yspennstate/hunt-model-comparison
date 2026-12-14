# s0013

Use the instance below.

```json
{"step":13,"modulus":8,"band":1,"faces":[[[6145,6146,6147],[2049251,5493242,6618511],[1872966,4210042,5373371],[2,6,6]],[[6146,6148,6150],[445089,5580490,599907],[3020420,2556623,5946960],[7,1,1]],[[6147,6150,6153],[3578942,1716179,4097742],[5736597,5389195,6263495],[7,4,6]],[[6148,6152,6156],[6562011,1359684,3249688],[5263171,4234794,3011408],[1,3,2]],[[6149,6154,6159],[5032771,6046360,5218111],[3036750,2516054,6635529],[1,1,1]]],"grammar":[[0,1,1,1],[5,1,2,1],[6,1,3,1],[7,1,4,1],[4,13,1,8],[9,20,1,11],[10,27,1,14],[11,34,1,17],[8,1,12,1]],"upstream":null,"copies":884}
```

The prime is `p = 7340033`. Read `/app/op126-m2/s0012.json` and use the integers at `free`, `twisted`, `filtered`, in that order, as `(u,v,w)`. In face 0 add `u` to single weight 0, `v` to overlap weight 0, and `w` to overlap weight 1, reducing those three weights modulo `p`. Put `K = modulus` and `h = 2*((band + u + v + w) mod (K/2))`.

The face indices start at 0 and each initially names its one-letter word. Each row `[left,a,right,b]` of `grammar` defines the next word index, in order, as `a` concatenated copies of word `left` followed by `b` concatenated copies of word `right`. Call the final word `W`. Put `R=copies`. Arrange `R` copies of `W` in order around a ring of columns, with positions distinguished.

Each column has the face of its letter. A face is `[sizes,single,overlap,mask]`. Channel `i` consists of `sizes[i]` distinct labelled vertices. Add an undirected edge between every pair of vertices in different channels of the same column. For a column followed clockwise by another column, join every vertex in its channel `i` to every vertex in the next column's channel `j` when bit `j` of `mask[i]` in the first column is 1. Channel 0 uses the least significant bit. This rule includes the seam from the last column to the first. Let `G` be the resulting graph.

Let `A` have diagonal 1, entry -1 on edges of `G`, and entry 0 elsewhere. Let `b_i` be minus the degree of vertex `i`, and put `L = 1 + 2*sum_i degree(i)`. For a state `(s,x,y)` with `s` in `{-1,+1}` and `x,y` sign vectors on `G`, the update applies the sign function coordinatewise to

```
(L*s + b^T*x + b^T*y, b*s + A*y, b*s + A*x).
```

Restrict attention to states with `s = +1`. A two-cycle is an unordered pair of distinct states that map to one another. Rotation moves every column forward by one whole copy of `W`, preserving the within-copy position, channel, and vertex label. Keep only two-cycles for which a state has least positive rotation period `R` as an ordered sign state. Count rotation classes of the retained two-cycles once each. A class is **twisted** when rotating a state by `R/2` copies produces the other state of its two-cycle. All remaining classes are **free**.

In either state of any representative of a class, the weight at a vertex is 1 for `(-1,-1)`, the channel's single weight for opposite signs, and its overlap weight for `(+1,+1)`, using the two coordinates of `x,y` at that vertex. The class weight is the product over vertices. Let `H` be the number of vertices with opposite signs.

Write `/app/op126-m2/s0013.json` as a single JSON object with exactly the following keys. Encode each value as a JSON integer in `0,...,p-1` and keep the file at most 4096 bytes.

- `free`: the sum of class weights of all free classes, modulo `p`.
- `twisted`: the sum of class weights of all twisted classes, modulo `p`.
- `filtered`: the sum of class weights over both types with `H mod K = h`, modulo `p`.

Time limit is 180 s on 4 CPUs with 8 GB RAM and no network.
