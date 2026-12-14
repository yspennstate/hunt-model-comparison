# s0001

```json
{"scale":10000,"q":2,"target":0,"rows":[[[9346,4602,2688657,3089834],[4512,9416,2268089,1586954],[8606,5236,844782,717512],[3591,3364,1632835,1310246],[913,9783,2129879,4671836],[1110,7636,4028250,685657]],[[7379,1210,4510101,2654259],[3158,3398,3317195,1183339],[4238,2654,3157992,732550],[10371,724,1396612,1775066],[5803,2459,1337399,1526839],[2241,5522,3899245,944798]],[[2497,5249,274296,1675361],[11594,1299,3245218,3881662],[4160,2614,1256362,2113594],[-108,6845,3956643,2289565],[6530,4955,2591748,1810818],[7309,3853,1137943,3902342]],[[-1540,8826,621946,3270070],[10279,2388,798113,4662682],[3855,8311,611606,1711894],[3980,9730,1102333,2293853],[920,10098,4670474,3798436],[6401,776,3322184,3987432]],[[6399,6289,1260510,4748451],[5768,7243,3185022,4847420],[8130,2684,1726070,1839742],[2144,5296,3891822,807582],[3425,8234,1364883,1509464],[2754,10604,3398818,3226002]],[[6467,4300,1842745,1801778],[1164,5315,1005677,4475977],[4461,8550,3972457,3310286],[11116,1846,241856,2590959],[-209,7037,996469,4345294],[8712,3128,430394,2837436]]]}
```

Use the integer `A=1`. All indices start at zero. Let `h` be the least nonnegative residue of `A` modulo 97, minus 48. In entry zero of row zero add `h` to each of the first two integers and add `A` to the fourth integer.

Let $T$ and one variable $X_i$ for each row $i$ be mutually independent and uniform on $[0,1]$. An entry `[a,b,c,d]` of row $i$ is positive if $X_i$ strictly exceeds the value at $T$ of the affine function with values `a/scale` at zero and `b/scale` at one. Give the entry weight `d` if it is positive and `c` otherwise. Let $W$ be the product of the weights of all entries and $C$ the number of positive entries.

Let $U$ be the expectation of $W$. Let $V$ be the expectation of the variable equal to $W$ when $C$ is congruent to `target+A` modulo `q` and zero otherwise. Let $S$ be the expectation of the product of that variable and $2X_0-1$.

Set `p=167772161`. Let `u,v,s` be the least nonnegative representatives of $U,V,S$ modulo `p`, respectively. To reduce a rational number, reduce its numerator and divide by its denominator in the field of residues. Write to `/app/op126-m20/s0001.json` a JSON object with only the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 720 UTF-8 bytes and keep the earlier answer files at their given paths. There is no network access. The time limit is 240 seconds, with 4 CPUs and 8192 MB of memory.
