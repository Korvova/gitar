S=$(cd "$(dirname "$0")"; pwd); cad=$(cat $S/cad00path); python $S/gen00.py && cd $S/cad-00a4
for f in ../st_*.step; do n=$(basename $f .step); n=${n#st_}; if cmp -s $f ../imp_$n.step; then rm $f; else mv $f ../imp_$n.step; cp ../imp_$n.step ../$n.step; rm -f project/${n}_f.step.txt; $cad project --import ../$n.step --name ${n}_f >/dev/null 2>imp.log || { echo FAIL $n; tail -2 imp.log; }; rm ../$n.step; fi; done
$cad project "$@" 2>&1 | grep -v -E '^STEP files|^Names' > b.txt; grep -v '^"' b.txt
