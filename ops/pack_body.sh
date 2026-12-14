T=~/m4t/cx63u/task; ls $T; ls $T/steps/s0001; ls $T/environment | head; du -sh $T $T/environment
mkdir -p ~/m4t/pack; cd $T/..
tar czf ~/m4t/pack/op126-v2-hard_contestant.tgz --exclude='task/steps/*/solution' --exclude='task/steps/*/tests' --exclude='task/solution' --exclude='task/tests' task
tar tzf ~/m4t/pack/op126-v2-hard_contestant.tgz | grep -ciE 'solution|/tests/|expected|answer'; tar tzf ~/m4t/pack/op126-v2-hard_contestant.tgz | wc -l
ls -la ~/m4t/pack/; sha256sum ~/m4t/pack/op126-v2-hard_contestant.tgz
