# s0004

```json
{"step":4,"rows":21,"columns":[[67653,1629488,1376080,1297069,206890,1448859,614440,846218,89063,831774,673612,2079599,1673625,938413],[363133,1911256,1726153,1196539,1363268,499307,1898919,902014,49835,1355940,482496,620550,320841],[1048451,816311,636117,970545,0,792635,2061092,2049207,623430,1817883,1405482,1737941,1737941]],"syndrome":159744,"bands":[[-9,70,3,4],[13,59,3,4],[17,97,2,4]],"moduli":[2,2],"target":[1,0],"distinguished":[0,0],"offset":9,"score_data":"42654d79e814542564f7bc27a31164e2fcb0cc367fa666accbbcfe6842afed1bfa9f37035d89126b9edf6d65cf7143edb8ed1d4ec891ccff4809cf8be2320e05fbbc1e9d7b498ae6fa6310287c70b2f2a24cf2efcd3560092aa1a1ee726576ec599925095517c6f7e562175534cac4b8bc36f1ea1199243b57b0cfd596bbdde843620c06bffe09e0c16b8253edd2ce88fabbcff8bda3708d381fa020528bcc7dbb0a9b4f190c54061ac4d3fe7058e57bd114d19b1036c59c2717c2361ed10dd98ce12f53533da73b671cac5914ecdc36bdf2436d75dcd372f900c249ba0bffe7a444f2f7fb4d087ae462ffe8f35ca6b11d0e0d8814472f506be2e38504203fb8c107becf95d5d07fe8f06851f087734ab8d93264ab148bf524a9de85eb3edd0a3a464a809fdc1e3d7e66a54fc9b7aeca3fa61eb2da10082f9d6ccfc18210072145cc96a0423880c4df66fdaa0be6130b4223d1ffa17e1bd34546616dbccfcf40f2c8d25f4a890b67aa95597f9585d025072bd04a7067993036c77aafad63e2a4de10cf33efdda304d4605675c2a8aa35"}
```

Set `p=100000007` and `B=p**2`. Read the integer at key `profile` in each file from `/app/op126-m18/s0001.json` to `/app/op126-m18/s0003.json`, inclusive. For consecutive integers `u,v` in this order require `v//B=u`. Set `A` to the last integer.

Each inner list of `columns` is a group of sites, with one site per entry. Groups and sites are indexed from zero. Each site takes one sign, either +1 or −1. A choice of signs is admissible if, for each position from zero to `rows-1`, the number of negative sites with a 1 in that position of their column integer has parity equal to that bit of `syndrome`. Position zero is the least significant bit.

Read `score_data` as successive two-digit hexadecimal bytes. Assign ten bytes to each site in group order and then site order. For a group with entry `[shift,width,lower,upper]` in `bands`, a site with bytes `a,b,c,d,e,f,g,h,j,k` and sign `s` has field `a-128+shift+(1+b%4)*t+(1+c%79)*s`, with `t=(A+offset)%29-14`. The site is weak if its field is strictly positive and at most `width`.

The site's weight at +1 is `1+65536*d+256*e+f`. At −1 its weight is `1+65536*g+256*h+j`, with the addition of `16777216*(1+k%5)*A` if its group and site indices are `distinguished`. The weight of a choice of signs is the product of the site weights.

Count groups of two types for a choice of signs. The first type has strictly fewer weak sites than its own `lower`. The second type has between its own `lower` and `upper` weak sites, inclusively. An admissible choice is selected if the counts of these two types, reduced modulo the respective entries of `moduli`, equal the respective entries in `target`.

Let `T` be the least nonnegative residue modulo `p` of the sum of weights of all admissible choices, and let `S` be the same residue for the selected choices. Write one JSON object to `/app/op126-m18/s0004.json` with sole key `profile` and JSON integer value `B*A+p*T+S`. Use at most 540 UTF-8 bytes. There is no network access.

Do your best.
