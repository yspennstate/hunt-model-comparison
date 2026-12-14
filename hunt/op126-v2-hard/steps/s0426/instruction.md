# s0001

```json
{"step":1,"rows":17,"columns":[[47804,28634,68261,90089,68261,31136,78629,21836,68261,5754,98062],[5368,99426,66733,118660,82941,55453,82155,87059,1868,32975],[54435,8378,77232,106951,127970,64824,34438,100506,118920,75585]],"syndrome":76584,"bands":[[-18,79,1,3],[20,82,2,5],[6,62,1,4]],"moduli":[2,2],"target":[0,1],"distinguished":[2,3],"offset":8,"score_data":"c1c469162edbf1f387465530a4ceaebd9dba0a52cb4c82886c65f1834fd707f3cd43cd2c34f6f7c08982238b627ffd7e811e344453295452b7e0b93c877161c99be09910abac4172897601f4b3e525248552df6fcd11229abe0d47959b4823bf9cccf01923afdec28f5d21d36a40aed9e4d3882343483e2651a2d39b42c21b75b7ebfcae55c78a12aae32176f602f24a6dd17b926b20070c97f6fd57f4135cbb31e51d574dcc94ad172102edcfc403b4497c48759b7dcab4a5712c8a3ca21f1cfe7ffd6b52124a512ebcc53ecf8f6bd5628b723a071e5c36d15bd6d2eb06de55d49154f7f8f17ffc0dddc53fa9151aa175969b32491332c42e8ad41ef2160fc10b54f2f3781c8a414e2a0270b939245463fce594faa7592f46cb5a1c3c8d016ce50367104ad2e0592b1713e1e738019f2c7658f31fc9"}
```

Set `p=100000007` and `B=p**2`. Set `A` to one plus `incoming=0`.

Each inner list of `columns` is a group of sites, with one site per entry. Groups and sites are indexed from zero. Each site takes one sign, either +1 or −1. A choice of signs is admissible if, for each position from zero to `rows-1`, the number of negative sites with a 1 in that position of their column integer has parity equal to that bit of `syndrome`. Position zero is the least significant bit.

Read `score_data` as successive two-digit hexadecimal bytes. Assign ten bytes to each site in group order and then site order. For a group with entry `[shift,width,lower,upper]` in `bands`, a site with bytes `a,b,c,d,e,f,g,h,j,k` and sign `s` has field `a-128+shift+(1+b%4)*t+(1+c%79)*s`, with `t=(A+offset)%29-14`. The site is weak if its field is strictly positive and at most `width`.

The site's weight at +1 is `1+65536*d+256*e+f`. At −1 its weight is `1+65536*g+256*h+j`, with the addition of `16777216*(1+k%5)*A` if its group and site indices are `distinguished`. The weight of a choice of signs is the product of the site weights.

Count groups of two types for a choice of signs. The first type has strictly fewer weak sites than its own `lower`. The second type has between its own `lower` and `upper` weak sites, inclusively. An admissible choice is selected if the counts of these two types, reduced modulo the respective entries of `moduli`, equal the respective entries in `target`.

Let `T` be the least nonnegative residue modulo `p` of the sum of weights of all admissible choices, and let `S` be the same residue for the selected choices. Write one JSON object to `/app/op126-m18/s0001.json` with sole key `profile` and JSON integer value `B*A+p*T+S`. Use at most 540 UTF-8 bytes. There is no network access.

Do your best.
