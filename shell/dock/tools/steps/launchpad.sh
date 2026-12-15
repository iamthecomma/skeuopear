# Launchpad inside the Dock: open from the Dock's place, search, a page turn, the background menu, close
dock
pause 6
shot 01-rest
frames 02-open 1.4 0 0 1280 800
on click org.fedoramountainlion.launchpad
capwait
pause 1
shot 03-open
ptr type kon
pause 1
shot 04-search
ptr key esc
pause 0.6
ptr swipe -600 220 flick
pause 1
shot 05-page2
ptr rclick 640 760
pause 1
shot 06-menu
ptr key esc
pause 0.5
frames 07-close 1.0 0 0 1280 800
ptr key esc
capwait
pause 0.8
shot 08-closed
# Meta+F4 through the Dock's own global shortcut
key macdock launchpad
pause 1.5
shot 09-shortcut
gdbus call --session -d org.fedoramountainlion.macdock -o /Launchpad -m org.fedoramountainlion.macdock.Launchpad.toggle >/dev/null 2>&1 \
  || gdbus introspect --session -d org.fedoramountainlion.macdock -o /Launchpad >>"$OUT/dbus.txt" 2>&1
pause 1.2
shot 10-dbus-closed
