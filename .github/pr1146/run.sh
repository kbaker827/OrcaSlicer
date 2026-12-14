#!/bin/bash
# run.sh LABEL APP CASE KEY VALUE  -> slices a 20 mm cube with stock flattened U1 0.4 presets, one key changed in process.json
label=$1; app=$2; case=$3; key=$4; val=$5
d=work/$label-$case; rm -rf $d; mkdir -p $d/out; cp prof/*.json $d/
if [ -n "$key" ]; then
  python3 - "$d/process.json" "$key" "$val" <<'PY'
import json, sys
p, k, v = sys.argv[1:]
j = json.load(open(p)); j[k] = v; json.dump(j, open(p, "w"), indent=1)
PY
fi
timeout -k 10 240 "$app" --arrange 1 --orient 0 --load-settings "$d/machine.json;$d/process.json" --load-filaments "$d/fil1.json" \
  --slice 0 --outputdir $d/out work/cube.stl > $d/stdout.log 2> $d/stderr.log; rc=$?
echo "=================== $label / $case  ($key = \"$val\")"
echo "\$ Snapmaker_Orca --arrange 1 --orient 0 --load-settings \"machine.json;process.json\" --load-filaments fil1.json --slice 0 --outputdir out cube.stl"
echo "exit code: $rc"
echo "--- stderr ($(wc -l < $d/stderr.log) lines)"; cat $d/stderr.log
echo "--- stdout lines mentioning the substitution: $(grep -ac 'old_value\|substitut' $d/stdout.log)"
grep -a 'old_value\|substitut' $d/stdout.log | head -5
[ $rc -ne 0 ] && { echo "--- stdout tail:"; tail -25 $d/stdout.log | cut -c1-300; }
echo "--- G-code: $(grep -h "^; support_type = \|^; enable_support = " $d/out/*.gcode 2>/dev/null | tr '\n' ' ')"
echo "--- result.json:"; if [ -f $d/out/result.json ]; then python3 -c 'import json,sys; j=json.load(open(sys.argv[1])); print("return_code =", j.get("return_code")); print("warnings =", json.dumps(j.get("warnings","<no warnings key>"), indent=2))' $d/out/result.json; else echo "(none)"; fi
