# SPDX-FileCopyrightText: 2026 Skeuopear contributors
# SPDX-License-Identifier: GPL-3.0-or-later
# R3W: Plasma components overlays (Slider, SpinBox, ComboBox: the wheel changes them only after a click).
# Built in the image's build stage, which is the base image itself: the base's originals are on this machine.
#  1. drift gate: every file in UPSTREAM.sha256 must be byte-identical to the one we patched, else the build stops
#     and says what to refresh (Fedora updated libplasma / qqc2-desktop-style under us);
#  2. installs our patched copies over org/kde/plasma/components/ and that module's qmldir WITHOUT its
#     "prefer :/qt/qml/..." line (with it, QML loads the copies compiled into the plugin and ignores files on disk).
cmake_minimum_required(VERSION 3.22)
project(skeuopear-qml-overlays NONE)
set(QML_BASE "/usr/lib64/qt6/qml" CACHE PATH "the base image's QML import dir (originals are checked here)")
set(QML_DEST "lib64/qt6/qml" CACHE STRING "install dir of the overlays, relative to the prefix")

file(STRINGS ${CMAKE_CURRENT_LIST_DIR}/UPSTREAM.sha256 lines REGEX "^[0-9a-f]+  ")
set(drift "")
foreach(line IN LISTS lines)
  string(REGEX MATCH "^([0-9a-f]+)  (.+)$" _ "${line}")
  set(want ${CMAKE_MATCH_1})
  set(rel ${CMAKE_MATCH_2})
  if(NOT EXISTS ${QML_BASE}/${rel})
    string(APPEND drift "\n  ${rel}: missing in the base")
    continue()
  endif()
  file(SHA256 ${QML_BASE}/${rel} got)
  if(NOT got STREQUAL want)
    string(APPEND drift "\n  ${rel}: base ${got}, we patched ${want}")
  endif()
endforeach()
if(drift)
  message(FATAL_ERROR "R3W QML drift gate: the base updated files we ship patched copies of:${drift}\n"
    "Refresh: copy the base's new file over ours (qtquick/overlays/plasma/... or qtquick/style/org/kde/skeuopear/Slider.qml), "
    "re-apply the lines marked 'Skeuopear R3W', put the new sha256 in qtquick/overlays/UPSTREAM.sha256 (qtquick/overlays/README.md).")
endif()
message(STATUS "R3W QML drift gate: ${QML_BASE} originals match UPSTREAM.sha256")

set(comp org/kde/plasma/components)
file(STRINGS ${QML_BASE}/${comp}/qmldir qmldir_lines)
set(qmldir_out "")
set(dropped 0)
foreach(l IN LISTS qmldir_lines)
  if(l MATCHES "^prefer ")
    math(EXPR dropped "${dropped} + 1")
  else()
    string(APPEND qmldir_out "${l}\n")
  endif()
endforeach()
if(NOT dropped EQUAL 1)
  message(FATAL_ERROR "R3W: ${QML_BASE}/${comp}/qmldir has ${dropped} 'prefer' lines, expected 1: check the overlay still loads from disk")
endif()
file(WRITE ${CMAKE_BINARY_DIR}/qmldir "${qmldir_out}")
install(FILES ${CMAKE_BINARY_DIR}/qmldir DESTINATION ${QML_DEST}/${comp})
install(DIRECTORY ${CMAKE_CURRENT_LIST_DIR}/plasma/${comp}/ DESTINATION ${QML_DEST}/${comp} FILES_MATCHING PATTERN "*.qml")
