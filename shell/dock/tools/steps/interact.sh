# launch, slow launch, failed launch, unpinned app in and out, the Downloads stack, the menu
dock
pause 5
shot 01-rest
# Konsole from the Dock: light breathes until its window is there
frames 02-konsole-light 4 0 0 120 800
on click org.kde.konsole
capwait
shot 03-konsole-open
# the slow app: 9 s before its window; the light must keep breathing the whole time
on click macdock-test-slow
pause 5
shot 04-slow-at-5s
frames 05-slow-light 7 0 0 120 800
capwait
shot 06-slow-open
# the broken app: quits after 2 s without a window → notice beside its icon
on click macdock-test-fail
pause 7.5
shot 07-fail-notice
# an app not in the Dock: its place opens at the end, then closes smoothly when it quits
kcharselect >/dev/null 2>&1 & KC=$!
frames 08-unpinned-in 3 0 0 120 800
capwait
shot 09-unpinned
frames 10-unpinned-out 2 0 0 120 800
kill $KC
capwait
shot 11-unpinned-gone
# Downloads stack
on click stack
pause 1
shot 12-stack-open
ptr click 900 400
pause 1
shot 13-stack-closed
# the menu of a running app
on rclick org.kde.konsole
pause 1
shot 14-menu
