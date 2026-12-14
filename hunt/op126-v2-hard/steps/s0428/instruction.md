# s0003

```json
{"step":3,"rows":20,"columns":[[517368,42527,753364,193113,373784,359497,57555,901884,447078,366652,161890,198704,52471],[810114,921014,855224,240651,666213,538376,468,598708,850008,918633,707309,153919,616242],[553205,720427,989443,221203,10291,794323,280085,531269,800480,752470,569035,358118,139024]],"syndrome":731141,"bands":[[-2,87,1,2],[11,102,3,6],[8,90,1,4]],"moduli":[2,2],"target":[0,0],"distinguished":[0,8],"offset":9,"score_data":"474e95c25019dc222a0e2be11cf4499c2b8a805cfd715a8fe3b0873ddbea59b25c1f59b2611fe9fc35b197c27f1ba7aaff7be5e295fa46edd4cb3fb4698b3ff7c0eb0ca4040b13020f423df2cf533fa4ec6bbb5c53d2569072ab10ae4eb57615e440cff2a7510a891b73aec83b753a0d64c435642f9164326fbead2b645e6a030d3f27e221e3f097bb77ab583906f435513cd7a17837bbed8b2d4e3845a00106db580eef740a134be84c63cdeb444e6c44c71540652e7fdb91f07e36270e901067a34630ff6b1f7754fc22449df06eadc1a71a66b99f549660c3eb2f78d19e8ae6e2b2910061ecefee3b752b0ac8847df73739dd445ae9d0dfba80c12d7004a7d868cf4de07b0b7101f46da32e9b0030734f26c0b2b1de717a5440b8ebe7e476992972ca8185c3e648fdc1eda1b715b7f1449cd503212c45a42370e4588178136f1bb87e0433ea51783f7e0b9d08c35dff571ec7e5fba9d63cc8d19b1238a5ac2c8b1b4d194f7da514fae9b05da78bbe9b2573810c95245b4da31a52dd242f727c4aae8e4e00"}
```

Set `p=100000007` and `B=p**2`. Read the integer at key `profile` in each file from `/app/op126-m18/s0001.json` to `/app/op126-m18/s0002.json`, inclusive. For consecutive integers `u,v` in this order require `v//B=u`. Set `A` to the last integer.

Each inner list of `columns` is a group of sites, with one site per entry. Groups and sites are indexed from zero. Each site takes one sign, either +1 or −1. A choice of signs is admissible if, for each position from zero to `rows-1`, the number of negative sites with a 1 in that position of their column integer has parity equal to that bit of `syndrome`. Position zero is the least significant bit.

Read `score_data` as successive two-digit hexadecimal bytes. Assign ten bytes to each site in group order and then site order. For a group with entry `[shift,width,lower,upper]` in `bands`, a site with bytes `a,b,c,d,e,f,g,h,j,k` and sign `s` has field `a-128+shift+(1+b%4)*t+(1+c%79)*s`, with `t=(A+offset)%29-14`. The site is weak if its field is strictly positive and at most `width`.

The site's weight at +1 is `1+65536*d+256*e+f`. At −1 its weight is `1+65536*g+256*h+j`, with the addition of `16777216*(1+k%5)*A` if its group and site indices are `distinguished`. The weight of a choice of signs is the product of the site weights.

Count groups of two types for a choice of signs. The first type has strictly fewer weak sites than its own `lower`. The second type has between its own `lower` and `upper` weak sites, inclusively. An admissible choice is selected if the counts of these two types, reduced modulo the respective entries of `moduli`, equal the respective entries in `target`.

Let `T` be the least nonnegative residue modulo `p` of the sum of weights of all admissible choices, and let `S` be the same residue for the selected choices. Write one JSON object to `/app/op126-m18/s0003.json` with sole key `profile` and JSON integer value `B*A+p*T+S`. Use at most 540 UTF-8 bytes. There is no network access.

Do your best.
