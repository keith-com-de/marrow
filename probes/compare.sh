# compare.sh PROGRAM [MINUTES]: the installed recorder and another one side by side
new=$(realpath "$1"); m=${2:-30}; d=$(mktemp -d ~/.cache/marrow-test.XXXX); chmod +x "$new"
"$new" record --dir "$d/h" 2>"$d/log" & b=$!; a=$(systemctl --user show marrow -p MainPID --value)
cpu() { cut -d' ' -f1 /proc/$1/schedstat; }; out() { awk '/^write_bytes/{print $2}' /proc/$1/io; }
sleep 20; a1=$(cpu $a) b1=$(cpu $b) a2=$(out $a) b2=$(out $b)
echo "Runs for $m minutes. Use the computer as usual."; sleep $((m*60))
show() { awk -v n="$1" -v c="$2" -v w="$3" -v m="$m" 'BEGIN{printf "%-5s CPU %.3f %%   written %.1f MB a day\n",n,c/m/6e8,w*1440/m/1e6}'; }
show old $(($(cpu $a)-a1)) $(($(out $a)-a2)); show new $(($(cpu $b)-b1)) $(($(out $b)-b2))
grep VmHWM /proc/$b/status; cat "$d/log"; kill -INT $b; wait $b; rm -r "$d"
