cd ~/zh; sha256sum chainF_offdig.tsv chainF_emptyw.tsv v2_full.tsv | cut -c1-16,65- | tr '\n' ';'; echo
echo BEGIN_TGZ; tar czf - chainF_offdig.tsv chainF_emptyw.tsv v2_full.tsv | base64 -w0; echo; echo END_TGZ
