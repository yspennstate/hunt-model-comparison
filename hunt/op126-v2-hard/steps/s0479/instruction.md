# s0004

```json
{"scale":10000,"q":2,"target":0,"rows":[[[11051,581,2642239,3570717],[466,9964,480564,3477744],[73,7173,245488,46448],[1630,9886,4415342,2656101],[980,9932,4558935,3739316],[9837,1679,2615147,2514717]],[[6669,5424,1330846,3971952],[4112,5115,1113724,1711992],[-218,7138,708543,2894097],[5004,1352,3779405,1359039],[6123,5534,614427,4190870],[10469,2856,1286783,4614707]],[[-1539,9326,1739659,2741344],[512,10443,491952,704346],[-787,7414,2684019,3353332],[8201,432,3428057,4262962],[1258,10466,917704,4004662],[7122,4520,1606890,2762980]],[[7834,3726,4223243,3585968],[6948,60,1582565,1924068],[5762,5694,2021514,657024],[5942,6345,3704590,566192],[895,11226,1618779,2089622],[3793,2790,3203719,3033253]],[[3236,6184,4165523,233973],[2531,7998,258830,3101213],[3033,7735,2550294,938663],[6914,963,732879,1795234],[2366,7510,3019185,2274342],[5223,7367,167216,4417520]],[[427,10657,1443806,3483341],[2273,9641,75576,2884107],[1311,11892,3351618,3751101],[2587,3756,1862574,1809707],[9534,1014,2988508,4427508],[10044,-800,133020,4875044]],[[5449,2054,2765040,4837100],[5984,1621,4698729,1561724],[7896,494,152528,57694],[3062,10457,2455548,325711],[7765,2414,2852475,886792],[5411,1056,4883300,293027]]]}
```

Use the integer `A` at key `value` in `/app/op126-m20/s0003.json`. All indices start at zero. Let `h` be the least nonnegative residue of `A` modulo 97, minus 48. In entry zero of row zero add `h` to each of the first two integers and add `A` to the fourth integer.

Let $T$ and one variable $X_i$ for each row $i$ be mutually independent and uniform on $[0,1]$. An entry `[a,b,c,d]` of row $i$ is positive if $X_i$ strictly exceeds the value at $T$ of the affine function with values `a/scale` at zero and `b/scale` at one. Give the entry weight `d` if it is positive and `c` otherwise. Let $W$ be the product of the weights of all entries and $C$ the number of positive entries.

Let $U$ be the expectation of $W$. Let $V$ be the expectation of the variable equal to $W$ when $C$ is congruent to `target+A` modulo `q` and zero otherwise. Let $S$ be the expectation of the product of that variable and $2X_0-1$.

Set `p=167772161`. Let `u,v,s` be the least nonnegative representatives of $U,V,S$ modulo `p`, respectively. Write to `/app/op126-m20/s0004.json` a JSON object with only the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 720 UTF-8 bytes and keep the earlier answer files at their given paths. There is no network access.

Do your best.
