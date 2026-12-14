# s0001

```json
{"sites":[[349535,349535],[615680,796701],[118260,55956],[355551,571095],[838759,330535],[892547,315935],[333308,192767],[487020,42419],[817192,16139],[415403,502996],[317314,402473],[197716,197716],[524935,100779],[475175,499405],[119473,134399],[731853,323283],[46372,459693],[203862,294205],[785322,864761],[202104,346841],[169620,296067],[99125,848292],[534026,534026],[775055,744455],[868858,551814]],"edges":[[0,2,26190,62789,7],[0,11,11451,6343,19],[0,23,590,59239,13],[1,2,36772,5634,23],[1,5,8146,37617,10],[1,9,25482,63486,18],[2,6,35750,27499,16],[3,13,58888,1379,1],[3,18,39522,59828,18],[3,21,2717,33577,11],[4,12,43001,21607,23],[4,13,26613,1031,10],[4,19,58127,35860,31],[4,21,59915,61731,1],[5,8,12012,21417,22],[5,16,42010,60961,27],[5,20,2201,50229,5],[6,8,9733,28623,26],[6,10,12096,6548,20],[6,11,15569,11624,7],[7,10,11259,33505,17],[7,12,57835,44950,6],[7,15,55313,8843,30],[7,18,19761,21671,1],[8,19,24572,9695,20],[8,23,2963,7128,9],[9,16,48369,1955,17],[9,23,21853,30305,22],[10,20,8721,18761,20],[10,22,38595,4193,31],[11,16,49997,33709,28],[11,22,28628,15713,4],[12,14,58951,39934,18],[12,20,51159,53268,11],[13,15,45031,37684,13],[13,22,48235,56017,3],[14,17,43333,23123,21],[14,18,11690,28455,5],[15,17,20515,14687,17],[15,24,47644,30273,20],[16,24,27016,61185,29],[17,21,62867,65322,27],[19,22,6176,33405,2],[19,24,11781,35899,4],[20,24,55202,2346,30]],"span":65536,"q":2,"target":0,"hub":[54604,589401]}
```

Use the integer `A=201356538`. Site labels are the indices of the `sites` list, starting at zero. Add `A` to the second entry of `hub`.

Choose a fair bit at each site and one fair bit $T$. Each edge record `[i,j,a,b,d]` has an integer mark chosen uniformly from zero through `span-1`, inclusive. All of these choices are mutually independent. The edge fires if its mark is less than `a` when the sum of $T$ and the bits at sites `i` and `j` is even, or less than `b` when the sum is odd. Give a firing edge the count `d`, and a nonfiring edge count zero. Let $N$ be the sum of the edge counts and $H$ the sum of the site bits.

Each site contributes the entry of its pair indexed by its bit. The list `hub` contributes the entry indexed by $T$. Let $W$ be the product of these contributions. For an event, its weighted mass is the expectation of the variable equal to $W$ on that event and zero elsewhere.

Find the weighted mass of each event in this order.

- No edge fires.
- $N$ is congruent to `target+A` modulo `q`.
- $N$ is congruent to `target+A` modulo `q` and $H$ is odd.

Use `p=998244353`. In order, let `u`, `v` and `s` be the least nonnegative residues of the three weighted masses modulo `p`. For a rational number, divide its numerator by its denominator in the field of residues modulo `p`. Write to `/app/op126-m21/s0001.json` one JSON object with exactly the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 760 UTF-8 bytes. Keep the earlier answer files at their given paths. There is no network access. The time limit is 220 seconds, with 4 CPUs and 8192 MB of memory.
