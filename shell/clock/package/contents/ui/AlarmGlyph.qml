// SPDX-FileCopyrightText: 2026 Skeuopear contributors
// SPDX-License-Identifier: GPL-3.0-or-later
// A small alarm-clock mark for alarm rows (our own drawing: two bells, a ring, hands).
import QtQuick

Canvas {
    id: c
    property color color: "white"
    onColorChanged: requestPaint()
    onPaint: {
        var g = getContext("2d"), w = width, h = height, s = Math.min(w, h)
        g.reset()
        g.strokeStyle = c.color; g.fillStyle = c.color
        g.lineWidth = Math.max(1, s / 10); g.lineCap = "round"
        var cx = w / 2, cy = h / 2 + s * 0.06, r = s * 0.36
        g.beginPath(); g.arc(cx, cy, r, 0, 2 * Math.PI); g.stroke()
        g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx, cy - r * 0.6); g.moveTo(cx, cy); g.lineTo(cx + r * 0.45, cy + r * 0.2); g.stroke()
        g.beginPath(); g.arc(cx - r * 0.95, cy - r * 0.95, s * 0.16, Math.PI, 1.5 * Math.PI + 0.5); g.stroke()
        g.beginPath(); g.arc(cx + r * 0.95, cy - r * 0.95, s * 0.16, 1.5 * Math.PI - 0.5, 2 * Math.PI); g.stroke()
        g.beginPath(); g.moveTo(cx - r * 0.7, cy + r * 0.75); g.lineTo(cx - r * 0.95, cy + r * 1.05)
        g.moveTo(cx + r * 0.7, cy + r * 0.75); g.lineTo(cx + r * 0.95, cy + r * 1.05); g.stroke()
    }
}
