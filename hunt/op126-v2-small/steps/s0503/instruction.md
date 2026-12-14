# s0003

```json
{"sites":[[102485,102485],[39081,229189],[762717,69460],[640140,892478],[423626,709429],[811991,449451],[494961,236696],[328498,427164],[579401,137852],[352759,727808],[626771,455457],[8781,8781],[414247,196817],[850125,864203],[699780,86468],[242926,764781],[881910,706674],[472756,49867],[656438,376307],[114951,653509],[862255,855215],[543069,758183],[536522,536522],[452224,266776],[527479,706352],[733067,607438],[203222,192961],[123270,700364],[475934,598816],[816080,747002]],"edges":[[0,2,18159,53431,6],[0,9,55927,4455,17],[0,17,38676,22376,27],[1,13,55793,20517,31],[1,20,63143,58696,18],[1,24,10160,34324,8],[1,26,29330,22616,29],[2,21,21735,44328,21],[2,23,8337,58511,11],[3,6,39355,62182,23],[3,10,55066,40180,18],[3,12,21422,46368,9],[3,28,30880,49931,3],[4,7,1935,59407,24],[4,14,26892,17496,4],[4,25,8601,28495,23],[5,7,34256,24892,12],[5,11,51119,37880,1],[5,24,38604,30746,13],[5,27,46194,5528,6],[6,13,9976,17260,27],[6,18,17087,1419,12],[6,19,47424,55484,17],[7,13,34380,51635,14],[7,22,21202,46926,23],[8,9,38162,32082,8],[8,18,54469,48549,31],[8,21,65119,55074,23],[9,12,21204,37654,1],[10,11,31539,8757,21],[10,15,29767,28340,23],[10,26,30544,12820,7],[11,13,33978,41046,10],[11,28,59061,54293,27],[12,16,48764,7697,10],[12,18,53085,37113,18],[14,22,25670,2994,11],[14,29,11634,8038,4],[15,22,24096,60948,6],[15,24,32854,55133,7],[15,29,33701,40130,1],[16,17,53988,13910,21],[16,21,20332,37828,15],[16,28,22712,7517,11],[17,20,24295,51227,1],[17,23,64494,36102,2],[18,23,50760,29570,12],[19,20,25861,13796,6],[19,23,35762,20196,15],[19,26,52091,16600,10],[20,28,16364,5134,7],[22,26,24605,35086,13],[24,25,19162,51401,27],[25,27,4163,61789,28],[27,29,37499,51419,12]],"span":65536,"q":2,"target":1,"hub":[44066,705815]}
```

Use the integer `A` at key `value` in `/app/op126-m21/s0002.json`. Site labels are the indices of the `sites` list, starting at zero. Add `A` to the second entry of `hub`.

Choose a fair bit at each site and one fair bit $T$. Each edge record `[i,j,a,b,d]` has an integer mark chosen uniformly from zero through `span-1`, inclusive. All of these choices are mutually independent. The edge fires if its mark is less than `a` when the sum of $T$ and the bits at sites `i` and `j` is even, or less than `b` when the sum is odd. Give a firing edge the count `d`, and a nonfiring edge count zero. Let $N$ be the sum of the edge counts and $H$ the sum of the site bits.

Each site contributes the entry of its pair indexed by its bit. The list `hub` contributes the entry indexed by $T$. Let $W$ be the product of these contributions. For an event, its weighted mass is the expectation of the variable equal to $W$ on that event and zero elsewhere.

Find the weighted mass of each event in this order.

- No edge fires.
- $N$ is congruent to `target+A` modulo `q`.
- $N$ is congruent to `target+A` modulo `q` and $H$ is odd.

Use `p=998244353`. In order, let `u`, `v` and `s` be the least nonnegative residues of the three weighted masses modulo `p`. For a rational number, divide its numerator by its denominator in the field of residues modulo `p`. Write to `/app/op126-m21/s0003.json` one JSON object with exactly the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 760 UTF-8 bytes. Keep the earlier answer files at their given paths. There is no network access. The time limit is 220 seconds, with 4 CPUs and 8192 MB of memory.
