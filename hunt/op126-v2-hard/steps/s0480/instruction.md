# s0005

```json
{"scale":10000,"q":2,"target":0,"rows":[[[1171,10880,2733037,3423775],[2041,11669,4122267,4430296],[6318,2687,4708514,36366],[9808,1162,1670396,4339441],[-565,6999,1385066,284333],[5771,2157,3663932,4095824]],[[-1692,7799,3005478,2493197],[3731,7681,4368276,4158740],[2986,4113,4335181,2736881],[5186,4673,3329969,2371821],[3530,4677,785824,1096733],[1862,9417,3605672,4544324]],[[10298,-288,4022621,453906],[3143,10168,3438111,1169683],[-372,7279,2570936,2333092],[8157,3195,221005,1233075],[5451,3337,2872133,3228549],[-1215,8812,461476,3531027]],[[6302,3982,1019506,2300423],[922,11234,2703960,247114],[2853,3455,3803101,1824005],[35,6185,4575651,1710342],[865,8150,1228073,579648],[2528,9763,220788,2008723]],[[9986,-594,2463863,3766388],[3867,6181,3564627,1578138],[9883,697,1264995,2126878],[7819,1701,1298855,3887262],[4413,8472,996069,1665584],[6500,6003,4490382,1183007]],[[-218,10056,3011694,4185743],[5444,8390,1259074,1480155],[-721,9056,4320227,2554401],[10942,3024,1756114,4795282],[6724,4649,1341816,1818851],[10714,2315,817010,2466750]],[[10894,1616,2180357,4783564],[7559,5378,1570745,440892],[936,6012,692606,91834],[3433,9969,1367696,1258213],[7419,-907,4819996,2873966],[7898,775,576536,3962637]],[[7850,-1219,1291771,2124519],[9230,414,4365847,654359],[7395,5333,128110,2585225],[1392,5038,3162334,3778081],[7871,-1791,2603012,1615168],[4746,3957,2931152,1415709]]]}
```

Use the integer `A` at key `value` in `/app/op126-m20/s0004.json`. All indices start at zero. Let `h` be the least nonnegative residue of `A` modulo 97, minus 48. In entry zero of row zero add `h` to each of the first two integers and add `A` to the fourth integer.

Let $T$ and one variable $X_i$ for each row $i$ be mutually independent and uniform on $[0,1]$. An entry `[a,b,c,d]` of row $i$ is positive if $X_i$ strictly exceeds the value at $T$ of the affine function with values `a/scale` at zero and `b/scale` at one. Give the entry weight `d` if it is positive and `c` otherwise. Let $W$ be the product of the weights of all entries and $C$ the number of positive entries.

Let $U$ be the expectation of $W$. Let $V$ be the expectation of the variable equal to $W$ when $C$ is congruent to `target+A` modulo `q` and zero otherwise. Let $S$ be the expectation of the product of that variable and $2X_0-1$.

Set `p=167772161`. Let `u,v,s` be the least nonnegative representatives of $U,V,S$ modulo `p`, respectively. Write to `/app/op126-m20/s0005.json` a JSON object with only the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 720 UTF-8 bytes and keep the earlier answer files at their given paths. There is no network access.

Do your best.
