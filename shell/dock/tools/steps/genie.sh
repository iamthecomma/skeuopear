# minimise into the icon: KWin gets the icon's rectangle from the Dock (set_minimized_geometry), Genie flies there
dock
pause 4
on click org.kde.konsole
pause 4
shot 30-before
frames 31-genie 3.5 0 0 640 800
pause 0.6
on click org.kde.konsole
capwait
shot 32-after
