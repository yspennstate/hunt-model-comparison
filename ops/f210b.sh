for d in ~/c024 ~/certq024 ~/f202_ship ~/tw3 ~/f202 ~/certtrunc; do [ -d $d ] && find $d -maxdepth 7 -iname '*op210*' 2>/dev/null | grep -vE '/steps/|/out/' | head -6; done
for f in $(find ~/c024 ~/certq024 ~/f202_ship ~/certtrunc -maxdepth 6 -iname '*op210*.tgz' 2>/dev/null | head -8); do echo "$(sha256sum $f | cut -c1-16) $(stat -c %s $f) $f"; done
