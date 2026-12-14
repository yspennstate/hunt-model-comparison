# s0002

```json
{"scale":10000,"q":2,"target":1,"rows":[[[7531,1789,4904420,4811764],[-697,7489,3453965,4314857],[7154,4259,346435,913659],[4148,2680,4019152,3259939],[10699,584,1263258,4607750],[3609,2752,3785197,1956945]],[[5940,1118,4358782,4236787],[5120,1419,2256636,1457297],[-1903,7995,58607,816662],[6173,242,566679,1528444],[2290,6992,3120124,391915],[6491,7195,4143230,403948]],[[-1997,8259,3177309,847987],[1756,10782,1246464,205155],[3109,4349,4618223,1383952],[11116,594,1331556,108353],[9184,2510,1150581,2008553],[-1136,8524,4974152,3386676]],[[3348,5338,883120,4849625],[4904,2495,3121641,1448220],[8260,-2229,2727685,1803016],[6704,3641,1420013,2222646],[4060,5343,810550,638209],[2609,8925,1810164,4557833]],[[6647,3211,3501471,1405477],[6414,101,2674845,855448],[2006,8076,1023469,1375294],[-19,9764,2636654,4341535],[-334,8364,393238,4402643],[4414,2032,3657427,4119320]],[[9203,-552,3323077,688496],[6031,6336,4676416,39201],[6078,2567,3157739,210429],[9129,-369,162009,4810245],[8491,364,895049,395252],[10751,-87,357318,2257324]]]}
```

Use the integer `A` at key `value` in `/app/op126-m20/s0001.json`. All indices start at zero. Let `h` be the least nonnegative residue of `A` modulo 97, minus 48. In entry zero of row zero add `h` to each of the first two integers and add `A` to the fourth integer.

Let $T$ and one variable $X_i$ for each row $i$ be mutually independent and uniform on $[0,1]$. An entry `[a,b,c,d]` of row $i$ is positive if $X_i$ strictly exceeds the value at $T$ of the affine function with values `a/scale` at zero and `b/scale` at one. Give the entry weight `d` if it is positive and `c` otherwise. Let $W$ be the product of the weights of all entries and $C$ the number of positive entries.

Let $U$ be the expectation of $W$. Let $V$ be the expectation of the variable equal to $W$ when $C$ is congruent to `target+A` modulo `q` and zero otherwise. Let $S$ be the expectation of the product of that variable and $2X_0-1$.

Set `p=167772161`. Let `u,v,s` be the least nonnegative representatives of $U,V,S$ modulo `p`, respectively. To reduce a rational number, reduce its numerator and divide by its denominator in the field of residues. Write to `/app/op126-m20/s0002.json` a JSON object with only the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 720 UTF-8 bytes and keep the earlier answer files at their given paths. There is no network access. The time limit is 240 seconds, with 4 CPUs and 8192 MB of memory.
