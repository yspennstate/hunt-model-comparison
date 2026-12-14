find ~ -maxdepth 4 \( -name '*op210*' -o -name 'tw3*' \) 2>/dev/null | grep -v '/proc/' | head -12
for f in $(find ~ -maxdepth 4 -name '*op210*.tgz' 2>/dev/null | head -4); do echo "$(sha256sum $f | cut -c1-16) $(stat -c %s $f) $f"; done
