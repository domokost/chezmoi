#version 440
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
  mat4 qt_Matrix;
  float qt_Opacity;
  vec4 ground, ink, accent, dim;
  vec2 view;
  float clock, unit, cx, cy;
};

// Units and rows are those of tar-mark-dots-accent-dark.svg (tar-brandkit):
// dots 5 wide and 6.5 apart, lines 20 apart.
const float BAR[4] = float[](247., 240.5, 227.5, 214.5);
const float WING[7] = float[](325.5, 286.5, 254., 221.5, 182.5, 150., 117.5);

const vec2 ACROSS = vec2(.8660254, .5); // square to a 60° side

float disc(vec2 d) { return 1. - smoothstep(2.5 - 1.2 / unit, 2.5 + .3 / unit, length(d)); }

// 0 before the mark's front has reached a place, 1 while it stands
float standing(vec2 at) {
  float q = dot(at - vec2(0., 221.7), ACROSS), t = mod(clock, 40.);
  float reach = view.x / unit;
  float come = (t - 3.) / 9. * 2. * reach - reach, go = (t - 27.) / 9. * 2. * reach - reach;
  return smoothstep(0., 90., come - q) * (1. - smoothstep(0., 90., go - q));
}

void main() {
  vec2 p = (qt_TexCoord0 - .5) * view / unit - vec2(cx, cy) + vec2(0., 221.7);
  vec3 color = ground.rgb;

  // the sheet: rows everywhere
  vec2 g = vec2(round(p.x / 6.5) * 6.5, round((p.y - 2.5) / 20.) * 20. + 2.5);
  float on = standing(g);
  float inside = step(-32., g.y) * step(abs(g.x), 256. + 40. - g.y / 1.7320508);
  vec2 s = g + vec2(cx, cy);
  float w = 6.2831853 / 400.;
  float tide = sin(dot(s, ACROSS) * .011 - clock * w * 22.) + sin(dot(s, vec2(-.8660254, .5)) * .0083 + clock * w * 15.) + sin(s.y * .017 + clock * w * 9.);
  float level = .13 + .3 * smoothstep(-.4, 2.4, tide);
  float crest = on * (1. - on) * 4.;
  color = mix(color, mix(dim.rgb, ink.rgb, crest * .5), disc(p - g) * min(1., level + crest * .6) * (1. - on * inside));

  // the mark
  float x = abs(p.x);
  if (p.y > -4. && p.y < 440. && x < 252.) {
    vec2 d = vec2(1e3);
    vec3 c = ink.rgb;
    if (p.y < 80.) {
      int r = int(clamp(round((p.y - 2.5) / 20.), 0., 3.));
      if (abs(g.x) <= BAR[r]) d = g;
    } else if (x < 50.) {
      float r = clamp(round((p.y - 91.5) / 20.), 0., 17.);
      float half_ = r < 15. ? 32.5 : r < 16. ? 26. : r < 17. ? 13. : 0.;
      if (abs(g.x) <= half_) d = vec2(g.x, 91.5 + r * 20.);
    } else {
      int k = int(clamp(round((x - 66.5) / 20.), 0., 6.));
      float y = 91.5 + max(0., round((p.y - 91.5) / 6.5)) * 6.5;
      if (y <= WING[k] + .1) d = vec2(sign(p.x) * (66.5 + float(k) * 20.), y);
      c = accent.rgb;
    }
    if (d.x < 999.) color = mix(color, c, disc(p - d) * standing(d));
  }
  fragColor = vec4(color, 1.) * qt_Opacity;
}
