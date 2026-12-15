# R1I2 debug 2: same Dock, GL (default) vs software Qt Quick backend
bg
dock --edge left --skin mountainlion; sleep 8; shot dbg-gl 0 0 400 1800; undock
QT_QUICK_BACKEND=software dock --edge left --skin mountainlion; sleep 8; shot dbg-sw 0 0 400 1800; undock
