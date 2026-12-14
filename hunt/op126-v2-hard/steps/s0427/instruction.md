# s0002

```json
{"step":2,"rows":19,"columns":[[197347,490237,14083,336026,82568,467987,380131,6668,27169,18222,327238,332885],[294807,285427,138468,310446,120056,188168,294722,137144,498022,368691,196729],[331062,282903,464603,198016,150680,212081,470801,456553,523325,155728,282924,33881]],"syndrome":273668,"bands":[[3,102,2,4],[5,89,2,5],[28,59,3,5]],"moduli":[2,2],"target":[0,0],"distinguished":[2,4],"offset":24,"score_data":"a3ded3741ee9f984d452686b0c745a87bb0ecccdeb64197ed0bc716ea89e2a0b5725754d6405766e8526b7cb8f833147eca93a8f900f756c7148efcd3b113acd9c200a4d3cef29848fe3278e7ecbd9b7f9ae3eb916aa5451d85dcb291860e3e08b1d3ceb5952c8e956ac06829a01093a1587faadb1382fe701cbd12e3080ec45ceb19b409de608b297d7b4a166925ea37bade744222312205ab2b7af20f29211d6101f059973a400ec632ba771f7ac1caca6d9a7506ac31fa6729510ccc4a03884c68a5ac205b3a82faf92523ee996f73734003495a734c212c18c2f62e26d4eb0bb262f0216f0e56e2ddeb936d14edb132385e02c90607124c40f1b6797f27421b8e7d4c4cc9c0b79dbbf8e2f1b2ebad5c3ba3cb33151834caffb9ec9b594e8d603fd8f50a6bc412b91e36288be7dcea1fac4d86ec1425c262f5d0fbc05b48b41ea9e35fd9f30c3278423eac560043fe7e958ce0a03db0714d0c15f2040"}
```

Set `p=100000007` and `B=p**2`. Read `A` from key `profile` in `/app/op126-m18/s0001.json`.

Each inner list of `columns` is a group of sites, with one site per entry. Groups and sites are indexed from zero. Each site takes one sign, either +1 or −1. A choice of signs is admissible if, for each position from zero to `rows-1`, the number of negative sites with a 1 in that position of their column integer has parity equal to that bit of `syndrome`. Position zero is the least significant bit.

Read `score_data` as successive two-digit hexadecimal bytes. Assign ten bytes to each site in group order and then site order. For a group with entry `[shift,width,lower,upper]` in `bands`, a site with bytes `a,b,c,d,e,f,g,h,j,k` and sign `s` has field `a-128+shift+(1+b%4)*t+(1+c%79)*s`, with `t=(A+offset)%29-14`. The site is weak if its field is strictly positive and at most `width`.

The site's weight at +1 is `1+65536*d+256*e+f`. At −1 its weight is `1+65536*g+256*h+j`, with the addition of `16777216*(1+k%5)*A` if its group and site indices are `distinguished`. The weight of a choice of signs is the product of the site weights.

Count groups of two types for a choice of signs. The first type has strictly fewer weak sites than its own `lower`. The second type has between its own `lower` and `upper` weak sites, inclusively. An admissible choice is selected if the counts of these two types, reduced modulo the respective entries of `moduli`, equal the respective entries in `target`.

Let `T` be the least nonnegative residue modulo `p` of the sum of weights of all admissible choices, and let `S` be the same residue for the selected choices. Write one JSON object to `/app/op126-m18/s0002.json` with sole key `profile` and JSON integer value `B*A+p*T+S`. Use at most 540 UTF-8 bytes. There is no network access.

Do your best.
