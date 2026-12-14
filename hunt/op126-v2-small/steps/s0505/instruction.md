# s0005

```json
{"sites":[[358169,358169],[693375,577487],[740281,20055],[378256,865788],[441503,549413],[254047,351003],[282085,267246],[109055,236355],[81229,353579],[593050,281924],[345076,798683],[257957,257957],[665477,375348],[191017,642610],[824362,338298],[759871,369105],[688465,131917],[386036,468634],[359470,803772],[49677,525271],[28756,24485],[313697,603703],[56489,56489],[668413,411213],[62908,628117],[519522,439228],[471418,490183],[258890,78496],[643906,238197],[396090,454286],[186490,795654],[615755,428896],[225613,844474],[803841,803841],[618425,51201]],"edges":[[0,8,23569,63601,6],[0,15,1959,40813,19],[0,34,20283,4064,29],[1,11,15477,47436,27],[1,24,6264,45402,21],[1,28,22494,2875,9],[1,30,59678,32347,15],[2,6,10981,48211,8],[2,24,37183,46334,6],[2,26,27558,19723,21],[2,29,44219,62673,25],[3,6,26435,47038,2],[3,10,1035,44321,19],[3,11,62555,46188,22],[3,17,37749,14521,7],[4,10,57042,58673,9],[4,14,32803,46725,5],[4,17,31871,9255,21],[4,25,5506,39902,16],[5,13,31049,31431,26],[5,16,25971,42437,25],[5,19,6539,16461,11],[5,20,17979,14021,24],[6,9,57492,43118,26],[6,28,31577,16429,15],[7,17,15938,5181,7],[7,21,48936,11175,10],[7,26,29739,21804,9],[7,34,55528,20270,19],[8,14,34998,48783,22],[8,21,43812,48376,22],[9,13,24656,34781,6],[9,20,11779,57430,18],[9,29,55582,35280,2],[10,24,22730,28901,30],[10,26,1162,39114,1],[11,12,6493,21923,18],[11,34,32937,38024,30],[12,14,45790,14707,24],[12,26,11611,11346,9],[12,28,8405,49189,9],[13,27,27384,3582,18],[13,31,10578,4606,22],[14,34,30077,9498,1],[15,17,53277,49720,12],[15,25,21212,31038,8],[16,18,50300,58099,19],[16,22,53802,9997,11],[16,33,6282,24407,29],[18,27,64436,32532,22],[18,32,45929,52520,18],[19,23,42546,1305,27],[19,27,55317,59498,19],[20,22,10354,6237,18],[20,24,10585,35110,4],[21,25,15461,44142,30],[22,28,34660,1535,23],[22,30,35365,52498,23],[23,31,55264,52331,8],[23,32,57440,21613,26],[29,30,57234,48516,1],[29,31,33338,55829,25],[30,33,49078,63740,30],[31,33,40476,63604,17],[32,33,1298,36870,10]],"span":65536,"q":2,"target":0,"hub":[569655,125228]}
```

Use the integer `A` at key `value` in `/app/op126-m21/s0004.json`. Site labels are the indices of the `sites` list, starting at zero. Add `A` to the second entry of `hub`.

Choose a fair bit at each site and one fair bit $T$. Each edge record `[i,j,a,b,d]` has an integer mark chosen uniformly from zero through `span-1`, inclusive. All of these choices are mutually independent. The edge fires if its mark is less than `a` when the sum of $T$ and the bits at sites `i` and `j` is even, or less than `b` when the sum is odd. Give a firing edge the count `d`, and a nonfiring edge count zero. Let $N$ be the sum of the edge counts and $H$ the sum of the site bits.

Each site contributes the entry of its pair indexed by its bit. The list `hub` contributes the entry indexed by $T$. Let $W$ be the product of these contributions. For an event, its weighted mass is the expectation of the variable equal to $W$ on that event and zero elsewhere.

Find the weighted mass of each event in this order.

- No edge fires.
- $N$ is congruent to `target+A` modulo `q`.
- $N$ is congruent to `target+A` modulo `q` and $H$ is odd.

Use `p=998244353`. In order, let `u`, `v` and `s` be the least nonnegative residues of the three weighted masses modulo `p`. For a rational number, divide its numerator by its denominator in the field of residues modulo `p`. Write to `/app/op126-m21/s0005.json` one JSON object with exactly the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 760 UTF-8 bytes. Keep the earlier answer files at their given paths. There is no network access. The time limit is 220 seconds, with 4 CPUs and 8192 MB of memory.
