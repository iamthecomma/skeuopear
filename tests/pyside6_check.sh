#!/bin/bash
# Check 10 (R3Y, BUGS P2-2): the IMAGE ITSELF (run on the image, not on the test layer) ships python3-pyside6, PySide6
# imports offscreen, and the image's qt6-qtbase is the EVR our plugins were built against (built-against.txt).
set -u; bad=0
rpm -q python3-pyside6 || bad=1
QT_QPA_PLATFORM=offscreen python3 -I -c "
import PySide6
from PySide6 import QtCore, QtWidgets
app = QtWidgets.QApplication([])
print('import ok: PySide6', PySide6.__version__, 'on Qt', QtCore.qVersion(), 'style', app.style().name())" || bad=1
img=$(rpm -q --qf '%{EVR}' qt6-qtbase); built=$(awk '$1 == "qt6-qtbase" {print $2}' /usr/share/skeuopear/built-against.txt 2>/dev/null)
echo "qt6-qtbase: image $img, built against ${built:-missing}"
if [ -n "$built" ] && [ "$img" = "$built" ]; then echo "qt6-qtbase EVR equal"; else echo "qt6-qtbase EVR DIFFERS"; bad=1; fi
exit $bad
