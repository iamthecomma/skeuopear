# drag to reorder (System Settings up two places), then drag Discover off the Dock to remove it.
# One ei-input call per gesture: the button is let go when its process ends.
dock
pause 5
shot 50-before
set -- $(pos systemsettings); X=$1; Y=$2
( sleep 1.6; shot 51-reorder-dragging ) & SH=$!
ptr move $X $Y press glide $X $((Y - 4)) 100 glide $X $((Y - 80)) 500 sleep 1.5 release
wait $SH
pause 1
shot 52-reordered
set -- $(pos org.kde.discover); X=$1; Y=$2
( sleep 1.6; shot 53-dragged-off ) & SH=$!
ptr move $X $Y press glide $((X + 6)) $Y 100 glide $((X + 150)) $((Y + 10)) 500 sleep 1.5 release
wait $SH
pause 0.1
shot 54-poof
pause 1
shot 55-removed
cp "$XDG_CONFIG_HOME/macdockrc" "$OUT/macdockrc.end"
