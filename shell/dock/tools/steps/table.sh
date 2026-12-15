# Pearluminium's Launchpad on the wooden table: frames of opening and closing, rest shots (run with SKIN=pearluminium)
dock
pause 6
shot 01-rest
# first opening primes the textures; the captured one is the second, as every opening after login
on click org.fedoramountainlion.launchpad
pause 1.5
ptr key esc
pause 1.5
frames 02-open 2.6 0 0 1280 800
pause 0.3
on click org.fedoramountainlion.launchpad
capwait
pause 0.3
shot 03-open
ptr rclick 640 400
pause 1
shot 04-menu
ptr key esc
pause 0.6
frames 05-close 2.0 0 0 1280 800
pause 0.3
ptr key esc
capwait
pause 0.6
shot 06-closed
