# s0025

```json
{"step":25,"height":26,"width":14,"moduli":[8,4],"target":[2,3],"holes":[54,55,80,81,128,129,254,255,276,277,280,281,362,363],"omitted":[[5,6],[7,8],[13,0],[31,32],[33,34],[39,40],[47,61],[61,62],[64,78],[67,68],[68,82],[83,70],[86,100],[96,110],[100,114],[110,124],[149,150],[157,171],[162,176],[163,164],[168,182],[173,187],[178,192],[189,203],[200,214],[213,227],[214,228],[217,231],[234,248],[269,283],[285,299],[289,290],[295,309],[330,344],[332,346],[333,347],[341,355],[347,348]],"distinguished":[224,238],"offset":29,"public_integer":241709825281674795797880247566670353590}
```

Set `p=998244353` and `B=p**2`. Read the integer at key `matching_profile` in each file from `/app/op126-m17/s0001.json` to `/app/op126-m17/s0024.json`, inclusive. For consecutive integers `u,v` in this order require `v//B=u`. Set `A` to the last integer.

The vertices are the integers from zero through `height*width-1` except those in `holes`. For a vertex `u=r*width+j` with `0<=j<width`, the candidate ordered pairs are `(u,r*width+(j+1)%width)` and `(u,u+width)`, in that order. Keep each pair whose second vertex exists and which is absent from `omitted`. Each kept pair denotes an undirected edge. The pair order is increasing first vertex, then the order of its two candidates.

Take nine bytes per kept pair from SHAKE-256 of the ASCII decimal expansion of `public_integer` with no leading zeros or whitespace. Assign the byte groups in the pair order above. For bytes `a,b,c,d,e,f,g,h,k`, the two scores of the edge are `a-128+(1+b%5)*t` and `c-128-(1+d%5)*t`, with `t=(A+offset)%41-20`. An edge is weak if the absolute score difference is at most `8+e%53`. It is negative if the first score is strictly less than the second. The edge weight is `1+65536*f+256*g+h`. Add `16777216*(1+k%5)*A` to the weight of the edge at the ordered pair `distinguished`.

A perfect matching is a set of edges incident to each vertex exactly once. Its weight is the product of its edge weights. In a selected perfect matching the counts of its weak and negative edges, reduced modulo the two respective entries of `moduli`, equal the respective entries of `target`.

Let `T` be the least nonnegative residue modulo `p` of the sum of weights of all perfect matchings, and `S` the same residue for the selected perfect matchings. Write exactly one JSON object to `/app/op126-m17/s0025.json` with sole key `matching_profile` and JSON integer value `B*A+p*T+S`. The file may use at most 1000 UTF-8 bytes. The task has no network access.
