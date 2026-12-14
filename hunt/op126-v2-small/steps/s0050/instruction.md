# s0025

Use the instance below.

```json
{"step":25,"modulus":32,"band":6,"faces":[[[25165825,25165826,25165827],[6824314,295367,1012833],[926735,1558102,3860750],[5,5,4]],[[25165826,25165828,25165830],[108732,1626688,629893],[3901623,4994922,3745221],[6,3,1]],[[25165827,25165830,25165833],[5147198,1485364,2155738],[3119377,797274,2497215],[7,5,2]],[[25165828,25165832,25165836],[2526915,4999925,447963],[6777708,1797514,7022945],[7,7,7]],[[25165829,25165834,25165839],[6380347,3154514,2653673],[1060399,386203,90268],[7,3,5]],[[25165830,25165836,25165842],[6013785,193467,6390820],[149796,2104155,1427296],[1,4,1]]],"grammar":[[0,1,1,1],[6,1,2,1],[7,1,3,1],[8,1,4,1],[9,1,5,1],[5,13,0,8],[11,20,4,11],[12,27,3,14],[13,34,2,17],[14,41,1,20],[15,48,0,23],[16,55,15,26],[17,62,15,29],[18,69,15,32],[10,1,19,1]],"upstream":null,"copies":2475847972}
```

The prime is `p = 7340033`. Read `/app/op126-m2/s0024.json` and use the integers at `free`, `twisted`, `filtered`, in that order, as `(u,v,w)`. In face 0 add `u` to single weight 0, `v` to overlap weight 0, and `w` to overlap weight 1, reducing those three weights modulo `p`. Put `K = modulus` and `h = 2*((band + u + v + w) mod (K/2))`.

The face indices start at 0 and each initially names its one-letter word. Each row `[left,a,right,b]` of `grammar` defines the next word index, in order, as `a` concatenated copies of word `left` followed by `b` concatenated copies of word `right`. Call the final word `W`. Put `R=copies`. Arrange `R` copies of `W` in order around a ring of columns, with positions distinguished.

Each column has the face of its letter. A face is `[sizes,single,overlap,mask]`. Channel `i` consists of `sizes[i]` distinct labelled vertices. Add an undirected edge between every pair of vertices in different channels of the same column. For a column followed clockwise by another column, join every vertex in its channel `i` to every vertex in the next column's channel `j` when bit `j` of `mask[i]` in the first column is 1. Channel 0 uses the least significant bit. This rule includes the seam from the last column to the first. Let `G` be the resulting graph.

Let `A` have diagonal 1, entry -1 on edges of `G`, and entry 0 elsewhere. Let `b_i` be minus the degree of vertex `i`, and put `L = 1 + 2*sum_i degree(i)`. For a state `(s,x,y)` with `s` in `{-1,+1}` and `x,y` sign vectors on `G`, the update applies the sign function coordinatewise to

```
(L*s + b^T*x + b^T*y, b*s + A*y, b*s + A*x).
```

Restrict attention to states with `s = +1`. A two-cycle is an unordered pair of distinct states that map to one another. Rotation moves every column forward by one whole copy of `W`, preserving the within-copy position, channel, and vertex label. Keep only two-cycles for which a state has least positive rotation period `R` as an ordered sign state. Count rotation classes of the retained two-cycles once each. A class is **twisted** when rotating a state by `R/2` copies produces the other state of its two-cycle. All remaining classes are **free**.

In either state of any representative of a class, the weight at a vertex is 1 for `(-1,-1)`, the channel's single weight for opposite signs, and its overlap weight for `(+1,+1)`, using the two coordinates of `x,y` at that vertex. The class weight is the product over vertices. Let `H` be the number of vertices with opposite signs.

Write `/app/op126-m2/s0025.json` as a single JSON object with exactly the following keys. Encode each value as a JSON integer in `0,...,p-1` and keep the file at most 4096 bytes.

- `free`: the sum of class weights of all free classes, modulo `p`.
- `twisted`: the sum of class weights of all twisted classes, modulo `p`.
- `filtered`: the sum of class weights over both types with `H mod K = h`, modulo `p`.

Time limit is 120 s on 4 CPUs with 8 GB RAM and no network.
