# s0003

```json
{"scale":10000,"q":2,"target":1,"rows":[[[5818,7589,3671726,2061679],[2525,7602,4739262,392454],[10465,3088,2161628,4150876],[-1853,8448,1918402,3930283],[3367,5256,2996764,3212485],[5707,6199,2727797,4382522]],[[11557,1952,470767,4816296],[757,7825,4964574,4903952],[232,9411,4925851,1847527],[10349,772,2193496,1572737],[5487,3980,3715820,4439055],[5585,5719,834866,1924380]],[[7156,3096,2619829,328736],[-675,7646,2113641,1855144],[1775,4407,3588919,1303859],[5827,5825,660754,3172756],[10724,1626,2759105,4860095],[1649,6924,4435544,2986554]],[[6859,4219,710092,2882337],[9964,1089,2291666,1539254],[-514,8782,1202291,2899537],[11227,544,262466,4234025],[7339,1235,3423906,2642781],[9964,-474,21300,4556177]],[[10076,148,1166825,2735751],[4366,3151,4142229,903313],[5554,577,2958410,3787488],[9374,919,1594091,1810230],[8387,4009,2907801,580175],[-2025,8657,4841241,4868743]],[[144,8393,2317861,4190050],[7544,1108,3938255,1527596],[481,8419,4688293,318188],[724,11170,201418,1403656],[3706,8173,52090,1167496],[5025,4102,2410994,3232933]],[[2395,6636,3313687,3339793],[5200,2902,4207101,3549250],[2442,7633,2978108,1304971],[1896,10683,3070571,1677057],[8773,4899,2751728,2889705],[-311,10608,1764793,2264786]]]}
```

Use the integer `A` at key `value` in `/app/op126-m20/s0002.json`. All indices start at zero. Let `h` be the least nonnegative residue of `A` modulo 97, minus 48. In entry zero of row zero add `h` to each of the first two integers and add `A` to the fourth integer.

Let $T$ and one variable $X_i$ for each row $i$ be mutually independent and uniform on $[0,1]$. An entry `[a,b,c,d]` of row $i$ is positive if $X_i$ strictly exceeds the value at $T$ of the affine function with values `a/scale` at zero and `b/scale` at one. Give the entry weight `d` if it is positive and `c` otherwise. Let $W$ be the product of the weights of all entries and $C$ the number of positive entries.

Let $U$ be the expectation of $W$. Let $V$ be the expectation of the variable equal to $W$ when $C$ is congruent to `target+A` modulo `q` and zero otherwise. Let $S$ be the expectation of the product of that variable and $2X_0-1$.

Set `p=167772161`. Let `u,v,s` be the least nonnegative representatives of $U,V,S$ modulo `p`, respectively. Write to `/app/op126-m20/s0003.json` a JSON object with only the key `value` and JSON integer `p*p*p*A+p*p*u+p*v+s`. Use at most 720 UTF-8 bytes and keep the earlier answer files at their given paths. There is no network access.

Do your best.
