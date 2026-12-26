import QtQuick

// A sheet of dotted lines with a slow tide in it. Every so often a front at 60°
// crosses the screen and the Tar mark is left standing where the lines turned;
// the next front takes it away. It stands somewhere else each time.
ShaderEffect {
  id: root

  property real time: 0
  property var colors: ({})
  property int fps: 24

  property color ground: colors.background ?? "#070809"
  property color ink: colors.bright_foreground ?? "#f3f0e8"
  property color accent: colors.accent ?? "#f06a44"
  property color dim: colors.dark_foreground ?? "#6c6f74"

  // Ten crossings of 40 seconds, then it repeats without a seam.
  property real clock: time % 400
  property size view: Qt.size(width, height)
  readonly property real scale443: height * 0.6 / 443.4
  property real unit: scale443

  // Whole steps of the lattice, so the lines never shift under the mark
  readonly property int turn: Math.floor(clock / 40)
  readonly property real roomX: Math.max(0, width / unit - 640) / 2
  readonly property real roomY: Math.max(0, height / unit - 540) / 2
  property real cx: Math.round(((turn * 0.618034 + 0.5) % 1 * 2 - 1) * roomX * 0.8 / 6.5) * 6.5
  property real cy: Math.round(((turn * 0.754878 + 0.5) % 1 * 2 - 1) * roomY * 0.8 / 20) * 20

  blending: false
  fragmentShader: "tide.frag.qsb"
}
