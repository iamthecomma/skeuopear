# an app not in the Dock: in, then out (frame capture of the whole Dock strip)
dock
pause 5
frames 08-unpinned-in 3 0 0 120 800
pause 0.5
kcharselect >/dev/null 2>&1 & KC=$!
capwait
pause 1
shot 09-unpinned
frames 10-unpinned-out 2 0 0 120 800
pause 0.8
kill $KC
capwait
shot 11-unpinned-gone
# breathing: the slow app
on click macdock-test-slow
frames 05-slow-light 4 0 0 120 800
capwait
