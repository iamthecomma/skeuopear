# open 6 windows one by one: grid then spiral
C=("#4aa3ff" "#ff8a3d" "#7ad36b" "#e05f9a" "#f2d04b" "#9b7bff")
for i in 1 2 3 4 5 6; do
  python3 $K/testwin.py W$i 500 380 "${C[$i-1]}" &
  for t in $(seq 40); do sleep 0.25; grep -q "relayout.* n=$i " $KWIN_LOG && break; done
  sleep 0.8
  bash $K/dump.sh n$i
  python3 $K/kw.py shot $OUT/place-$i.png
done
