#version 440
layout(location = 0) in vec4 qt_Vertex;
layout(location = 1) in vec2 qt_MultiTexCoord0;
layout(location = 0) out vec2 offset;
layout(location = 1) out vec4 tint;
layout(location = 2) out float soft;
layout(std140, binding = 0) uniform buf {
  mat4 qt_Matrix;
  float qt_Opacity;
  vec4 ink, accent, dim;
  vec2 view;
  float clock, dots;
};

// The lines of tar-mark-dots-accent-dark.svg (tar-brandkit): first dot, number of
// dots, and 1 for the partners, whose lines run down. Dots are 6.5 units apart.
const vec4 LINES[36] = vec4[](
  vec4(-247, 2.5, 77., 0.),
  vec4(-240.5, 22.5, 75., 0.),
  vec4(-227.5, 42.5, 71., 0.),
  vec4(-214.5, 62.5, 67., 0.),
  vec4(-32.5, 91.5, 11., 0.),
  vec4(-32.5, 111.5, 11., 0.),
  vec4(-32.5, 131.5, 11., 0.),
  vec4(-32.5, 151.5, 11., 0.),
  vec4(-32.5, 171.5, 11., 0.),
  vec4(-32.5, 191.5, 11., 0.),
  vec4(-32.5, 211.5, 11., 0.),
  vec4(-32.5, 231.5, 11., 0.),
  vec4(-32.5, 251.5, 11., 0.),
  vec4(-32.5, 271.5, 11., 0.),
  vec4(-32.5, 291.5, 11., 0.),
  vec4(-32.5, 311.5, 11., 0.),
  vec4(-32.5, 331.5, 11., 0.),
  vec4(-32.5, 351.5, 11., 0.),
  vec4(-32.5, 371.5, 11., 0.),
  vec4(-26, 391.5, 9., 0.),
  vec4(-13, 411.5, 5., 0.),
  vec4(0, 431.5, 1., 0.),
  vec4(-186.5, 91.5, 5., 1.),
  vec4(-166.5, 91.5, 10., 1.),
  vec4(-146.5, 91.5, 15., 1.),
  vec4(-126.5, 91.5, 21., 1.),
  vec4(-106.5, 91.5, 26., 1.),
  vec4(-86.5, 91.5, 31., 1.),
  vec4(-66.5, 91.5, 37., 1.),
  vec4(66.5, 91.5, 37., 1.),
  vec4(86.5, 91.5, 31., 1.),
  vec4(106.5, 91.5, 26., 1.),
  vec4(126.5, 91.5, 21., 1.),
  vec4(146.5, 91.5, 15., 1.),
  vec4(166.5, 91.5, 10., 1.),
  vec4(186.5, 91.5, 5., 1.)
);

vec3 hash(float n) {
  vec3 q = fract(vec3(n + 1.) * vec3(.1031, .1030, .0973));
  q += dot(q, q.yzx + 33.33);
  return fract((q.xxy + q.yzz) * q.zyx);
}
float ease(float x) { x = clamp(x, 0., 1.); return x * x * x * (x * (x * 6. - 15.) + 10.); }

void main() {
  float column = floor(qt_MultiTexCoord0.x * (dots * 4. - 1.) + .5);
  float n = floor(column / 4.), part = column - n * 4.;
  offset = vec2(part < 1.5 ? -1. : 1., part < .5 || part > 2.5 ? 0. : qt_MultiTexCoord0.y * 2. - 1.);

  float unit = view.y * .62 / 443.4;
  float t = mod(clock, 36.), turn = floor(clock / 36.);
  vec3 r = hash(n);

  // which line this dot belongs to, if any
  float first = 0., line = -1.;
  vec4 l = vec4(0.);
  for (int i = 0; i < 36; i++) {
    if (n >= first && n < first + LINES[i].z) { line = float(i); l = LINES[i]; break; }
    first += LINES[i].z;
  }

  // adrift: everywhere, swaying along its own direction
  bool down = line < 0. ? r.z > .5 : l.w > .5;
  float sway = .05 * sin(6.2831853 * (clock / 360. * (6. + floor(r.z * 8.)) + hash(n + 5000.).x));
  vec2 p = r.xy * view + (down ? vec2(0., sway) : vec2(sway, 0.)) * view.y;

  vec2 centre = view * .5 + (hash(turn + 40.).xy - .5) * vec2(max(0., view.x - 600. * unit), view.y - 520. * unit) * .7;
  float held = ease((t - 9.) / 4.) * (1. - ease((t - 25.) / 3.));

  if (line >= 0.) {
    float i = n - first;
    vec2 home = centre + (vec2(l.x, l.y - 221.7) + (down ? vec2(0., i) : vec2(i, 0.)) * 6.5) * unit;
    float wait = line / 36. * 1.6 + r.y * 1.2;
    // first onto its line, then along it; the way back is the same in reverse
    float onto = ease((t - 4. - wait) / 2.6) * (1. - ease((t - 27. - wait) / 3.));
    float along = ease((t - 5.8 - wait) / 3.4) * (1. - ease((t - 25. - wait) / 3.2));
    p = down ? vec2(mix(p.x, home.x, onto), mix(p.y, home.y, along))
             : vec2(mix(p.x, home.x, along), mix(p.y, home.y, onto));
    float lit = .3 + .7 * along;
    tint = vec4(down ? accent.rgb : ink.rgb, 1.) * lit;
  } else {
    // the rest stay adrift, and clear the mark while it stands
    vec2 q = (p - centre) / unit + vec2(0., 221.7);
    float inside = step(-40., q.y) * step(abs(q.x), 256. + 46. - q.y / 1.7320508);
    tint = vec4(dim.rgb, 1.) * (.18 + .3 * r.x) * (1. - inside * held);
  }
  float radius = 2.5 * unit;
  soft = min(1., 1.6 / radius);
  gl_Position = qt_Matrix * vec4(p + offset * radius, 0., 1.);
}
