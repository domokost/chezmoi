#version 440
layout(location = 0) in vec2 offset;
layout(location = 1) in vec4 tint;
layout(location = 2) in float soft;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
  mat4 qt_Matrix;
  float qt_Opacity;
  vec4 ink, accent, dim;
  vec2 view;
  float clock, dots;
};
void main() {
  fragColor = tint * (1. - smoothstep(1. - soft, 1., length(offset))) * qt_Opacity;
}
