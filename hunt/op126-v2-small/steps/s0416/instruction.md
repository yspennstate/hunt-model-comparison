# s0016

```json
{"step":16,"height":14,"width":12,"moduli":[8,4],"target":[7,3],"holes":[12,13,54,55,108,109,160,161],"omitted":[[19,20],[80,92],[83,95],[90,102],[102,114],[126,138],[133,145],[140,152],[167,156]],"distinguished":[144,156],"offset":7,"public_integer":234656228298603010045494320136357028648}
```

Set `p=998244353` and `B=p**2`. Read the integer at key `matching_profile` in each file from `/app/op126-m17/s0001.json` to `/app/op126-m17/s0015.json`, inclusive. For consecutive integers `u,v` in this order require `v//B=u`. Set `A` to the last integer.

The vertices are the integers from zero through `height*width-1` except those in `holes`. For a vertex `u=r*width+j` with `0<=j<width`, the candidate ordered pairs are `(u,r*width+(j+1)%width)` and `(u,u+width)`, in that order. Keep each pair whose second vertex exists and which is absent from `omitted`. Each kept pair denotes an undirected edge. The pair order is increasing first vertex, then the order of its two candidates.

Take nine bytes per kept pair from SHAKE-256 of the ASCII decimal expansion of `public_integer` with no leading zeros or whitespace. Assign the byte groups in the pair order above. For bytes `a,b,c,d,e,f,g,h,k`, the two scores of the edge are `a-128+(1+b%5)*t` and `c-128-(1+d%5)*t`, with `t=(A+offset)%41-20`. An edge is weak if the absolute score difference is at most `8+e%53`. It is negative if the first score is strictly less than the second. The edge weight is `1+65536*f+256*g+h`. Add `16777216*(1+k%5)*A` to the weight of the edge at the ordered pair `distinguished`.

A perfect matching is a set of edges incident to each vertex exactly once. Its weight is the product of its edge weights. In a selected perfect matching the counts of its weak and negative edges, reduced modulo the two respective entries of `moduli`, equal the respective entries of `target`.

Let `T` be the least nonnegative residue modulo `p` of the sum of weights of all perfect matchings, and `S` the same residue for the selected perfect matchings. Write exactly one JSON object to `/app/op126-m17/s0016.json` with sole key `matching_profile` and JSON integer value `B*A+p*T+S`. The file may use at most 1000 UTF-8 bytes. The task has no network access.
