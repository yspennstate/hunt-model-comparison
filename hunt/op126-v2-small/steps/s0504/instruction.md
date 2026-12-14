# s0004

```json
{"sites":[[825998,825998],[807324,454700],[326482,232639],[481032,380743],[824627,735105],[559089,790716],[206276,627133],[549033,863720],[295990,592467],[779493,731322],[794624,120253],[140798,140798],[269972,379377],[98885,451088],[155563,486605],[654297,206947],[625045,570984],[792478,745633],[763857,768212],[100269,546392],[751703,190672],[740286,47481],[648667,648667],[419019,279664],[48644,60552],[231633,611701],[821897,259927],[662655,157543],[650062,167414],[579870,689087]],"edges":[[0,11,57925,28426,27],[0,21,41943,47902,18],[0,27,29178,8151,7],[1,8,344,62558,11],[1,15,57837,26252,3],[1,20,60656,45618,5],[2,3,26932,18541,26],[2,10,10997,49050,22],[2,20,51040,2681,2],[3,15,23148,2735,21],[3,24,338,21682,18],[4,10,55198,65299,2],[4,17,34579,1744,15],[4,23,33272,62042,14],[4,26,48276,52808,1],[5,6,61908,30006,7],[5,7,19290,6017,1],[5,9,49313,19728,25],[5,28,36638,63346,18],[6,16,35937,41942,8],[6,18,26472,54419,31],[6,27,2123,53180,3],[7,11,35042,62016,23],[7,19,59659,48861,6],[7,29,52293,23335,19],[8,22,37758,34937,19],[8,24,19905,58606,8],[8,26,27181,34682,8],[9,19,59574,58891,8],[9,27,34356,49608,14],[10,14,58813,4369,20],[10,22,10564,19918,13],[11,16,6120,56837,17],[11,17,43736,30114,18],[12,18,52375,47150,5],[12,24,62883,29265,29],[12,25,23848,62077,17],[12,26,3837,29553,22],[13,16,59033,19376,7],[13,18,41046,16161,10],[13,26,12873,41599,27],[13,29,38372,29340,30],[14,15,1504,12403,11],[14,23,59923,62267,17],[14,24,43830,6373,10],[16,21,49908,44037,12],[17,28,35520,48193,15],[17,29,65269,56153,17],[18,28,52834,21847,3],[19,21,60812,61958,12],[20,22,45089,47326,1],[22,25,30080,58059,23],[23,25,31742,51940,11],[23,28,24489,33922,28],[25,29,909,30544,10]],"span":65536,"q":2,"target":1,"hub":[530196,746625]}
```

Use the integer `A` at key `value` in `/app/op126-m21/s0003.json`. Site labels are the indices of the `sites` list, starting at zero. Add `A` to the second entry of `hub`.

Choose a fair bit at each site and one fair bit $T$. Each edge record `[i,j,a,b,d]` has an integer mark chosen uniformly from zero through `span-1`, inclusive. All of these choices are mutually independent. The edge fires if its mark is less than `a` when the sum of $T$ and the bits at sites `i` and `j` is even, or less than `b` when the sum is odd. Give a firing edge the count `d`, and a nonfiring edge count zero. Let $N$ be the sum of the edge counts and $H$ the sum of the site bits.

Each site contributes the entry of its pair indexed by its bit. The list `hub` contributes the entry indexed by $T$. Let $W$ be the product of these contributions. For an event, its weighted mass is the expectation of the variable equal to $W$ on that event and zero elsewhere.

Find the weighted mass of each event in this order.

- No edge fires.
- $N$ is congruent to `target+A` modulo `q`.
- $N$ is congruent to `target+A` modulo `q` and $H$ is odd.

Use `p=998244353`. In order, let `u`, `v` and `s` be the least nonnegative residues of the three weighted masses modulo `p`. For a rational number, divide its numerator by its denominator in the field of residues modulo `p`. Write to `/app/op126-m21/s0004.json` one JSON object with exactly the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 760 UTF-8 bytes. Keep the earlier answer files at their given paths. There is no network access. The time limit is 220 seconds, with 4 CPUs and 8192 MB of memory.
