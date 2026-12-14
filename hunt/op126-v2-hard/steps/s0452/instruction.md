# s0002

```json
{"den":21344,"q":[[6920,604,2872,-532,2872,-6952,-2648,-2872,8076,-3548,15784],[-6420,12610,5540,6138,5540,6388,5356,-5540,4074,5790,2444],[6864,7064,14224,-1416,-7120,112,976,7120,312,-5592,-4528],[3404,1426,2116,14858,2116,-7084,-8372,-2116,-9062,1518,-1748]],"y":[[-443228,160806,2604,-117042,557548,-49348,41060,-66636,-277730,-207174,295172],[9976,84100,362152,-275500,20648,-38744,95352,214136,-49996,-254852,294872],[-141788,149302,-331124,90558,74412,107516,368260,-10380,99790,518250,-125180],[228800,-283904,-116384,-111232,-137728,-10496,-3040,-331840,138464,112416,-158048]],"u":[72972,187602,59908,97674,166628,-25452,2316,-17220,67834,-20530,100524],"r":[[-150796,-52562,-111972,-100426,37436,8908,326132,-37436,43110,104082,-99436],[-65228,76222,-19780,321862,44252,-70196,124660,-44252,49910,100418,-75532],[81004,-22398,-49820,14074,78244,-90348,-151572,-120932,-1654,-26178,214732],[-54800,26616,205008,-18920,55600,49008,6288,179184,23704,38152,55504],[-52412,-246570,-199796,-323490,13644,124348,-79644,-13644,-27122,34602,-86076],[177768,102348,251736,141244,38296,-89192,-124728,-38296,27484,21300,-4280]],"groups":[[0,1],[2,3],[4,5]],"exponents":[1,3,2,2,2,2]}
```

Divide every integer in the vector data `q`, `y`, `u` and `r` by `den`. The resulting vectors are columns, and all indices start at zero. Let `n` be the length of `u`.

Let $G$ be a real symmetric $n$ by $n$ random matrix whose entries on and above the diagonal are independent centered Gaussians. Each diagonal entry has variance two and each entry strictly above it has variance one. Use the conditional Gaussian law at the observations $Gq_j=y_j$ for all listed indices $j$. At an exact observation value, take the continuous Gaussian conditional law on the subspace of attainable observation values.

Use the integer `A` at key `value` in `/app/op126-m19/s0001.json`. For every index $i$ of `r` let $F_i$ be $u^T G r_i$, with $A$ added to $F_0$. The lists in `groups` partition the indices of `r`. For each list, its group variable is the product of its fields with multiplicities given by `exponents` at their field indices. A centered group variable is the group variable minus its own conditional mean. Let $U$ be the conditional mean of the product of the group variables and $V$ the conditional mean of the product of the centered group variables.

Set `p=998244353`. Reduce each of the rational numbers $U,V$ modulo `p` by reducing its numerator and dividing by its denominator in the field of residues, and take the least nonnegative representatives `a,b`, respectively. Write to `/app/op126-m19/s0002.json` a JSON object with only the key `value` and JSON integer `p*p*A+p*a+b`. Use at most 650 UTF-8 bytes and keep all earlier answer files at their given paths. There is no network access.

Do your best.
