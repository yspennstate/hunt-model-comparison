# s0002

```json
{"sites":[[692917,692917],[606940,308502],[789611,848840],[585490,149631],[231975,468333],[469639,233188],[669527,249316],[292647,720210],[542825,623689],[489473,239724],[440405,840382],[241155,241155],[367620,672742],[404648,890110],[174228,58192],[342186,469565],[233281,841073],[528967,748526],[38422,113725],[830510,528395],[38897,369621],[337435,74965],[702096,702096],[698706,770135],[660646,885212]],"edges":[[0,14,42400,23662,4],[0,15,35768,58748,7],[0,18,21258,44613,21],[0,20,59287,1648,21],[1,8,40182,26895,11],[1,12,45516,46074,27],[1,14,12827,36672,11],[1,17,6249,32617,16],[2,21,33944,44702,26],[2,22,13948,1980,17],[2,23,24646,16912,13],[3,8,56632,25463,14],[3,12,55457,29044,11],[3,19,4175,21707,30],[4,10,43949,22298,13],[4,11,36115,60306,21],[4,13,43340,57014,28],[4,20,2869,9343,18],[5,6,45888,48244,6],[5,9,50830,34093,11],[5,19,60836,39922,7],[6,12,62174,43075,2],[6,17,57696,62862,29],[7,8,59977,754,30],[7,11,64724,52066,31],[7,14,44393,46302,20],[7,16,9045,24238,8],[8,18,62094,18147,12],[9,15,8504,38194,31],[9,17,28529,1751,20],[9,18,46017,57367,2],[10,21,54723,56187,30],[10,24,52529,50448,7],[11,15,27985,17904,10],[11,17,16019,34728,18],[13,14,32082,47044,22],[13,16,267,11888,1],[13,22,48594,8322,11],[15,23,58285,29274,11],[16,21,19270,49518,15],[16,23,3282,51481,10],[18,19,13337,27640,11],[20,23,51173,37535,10],[20,24,33509,42602,19],[22,24,30504,50143,5]],"span":65536,"q":2,"target":0,"hub":[72132,409390]}
```

Use the integer `A` at key `value` in `/app/op126-m21/s0001.json`. Site labels are the indices of the `sites` list, starting at zero. Add `A` to the second entry of `hub`.

Choose a fair bit at each site and one fair bit $T$. Each edge record `[i,j,a,b,d]` has an integer mark chosen uniformly from zero through `span-1`, inclusive. All of these choices are mutually independent. The edge fires if its mark is less than `a` when the sum of $T$ and the bits at sites `i` and `j` is even, or less than `b` when the sum is odd. Give a firing edge the count `d`, and a nonfiring edge count zero. Let $N$ be the sum of the edge counts and $H$ the sum of the site bits.

Each site contributes the entry of its pair indexed by its bit. The list `hub` contributes the entry indexed by $T$. Let $W$ be the product of these contributions. For an event, its weighted mass is the expectation of the variable equal to $W$ on that event and zero elsewhere.

Find the weighted mass of each event in this order.

- No edge fires.
- $N$ is congruent to `target+A` modulo `q`.
- $N$ is congruent to `target+A` modulo `q` and $H$ is odd.

Use `p=998244353`. In order, let `u`, `v` and `s` be the least nonnegative residues of the three weighted masses modulo `p`. For a rational number, divide its numerator by its denominator in the field of residues modulo `p`. Write to `/app/op126-m21/s0002.json` one JSON object with exactly the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 760 UTF-8 bytes. Keep the earlier answer files at their given paths. There is no network access. The time limit is 220 seconds, with 4 CPUs and 8192 MB of memory.
