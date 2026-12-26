import QtQuick

// The Tar mark in dots. Its 760 dots drift over the whole screen, line up, and
// slide into place: the T along horizontals, the partners along verticals. After
// a while they let go again, and gather somewhere else the next time.
Rectangle {
  id: root

  property real time: 0
  property var colors: ({})
  property int fps: 30

  color: colors.background ?? "#070809"

  ShaderEffect {
    anchors.fill: parent

    property color ink: root.colors.bright_foreground ?? "#f3f0e8"
    property color accent: root.colors.accent ?? "#f06a44"
    property color dim: root.colors.dark_foreground ?? "#6c6f74"
    property size view: Qt.size(width, height)
    // Ten gatherings of 36 seconds, then it repeats without a seam.
    property real clock: root.time % 360
    property real dots: 1700

    cullMode: ShaderEffect.NoCulling
    // Four columns of the mesh to a dot, as in Omarchy's medusa
    mesh: GridMesh { resolution: Qt.size(1700 * 4 - 1, 1) }
    vertexShader: "dots.vert.qsb"
    fragmentShader: "dots.frag.qsb"
  }
}
