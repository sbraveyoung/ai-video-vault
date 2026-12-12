#!/usr/bin/env python3
"""Common GLSL math, procedural Scene A/B generators, and Luma Matte helpers for webgl_25..36."""

from __future__ import annotations

COMMON_TRANSITION_GLSL = r"""
const float PI = 3.14159265359;
const float TAU = 6.28318530718;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

vec2 hash22(vec2 p) {
  vec3 p3 = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
  p3 += dot(p3, p3.yzx + 33.33);
  return fract((p3.xx + p3.yz) * p3.zy);
}

float vnoise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
    mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  mat2 rot = mat2(0.80, 0.60, -0.60, 0.80);
  for (int i = 0; i < 5; i++) {
    v += a * vnoise(p);
    p = rot * p * 2.03 + vec2(13.7, 7.9);
    a *= 0.5;
  }
  return v;
}

mat2 rot2(float a) {
  float c = cos(a);
  float s = sin(a);
  return mat2(c, -s, s, c);
}

vec3 procSceneA(vec2 uv, float t) {
  vec2 q = clamp(uv, 0.0, 1.0);
  vec2 p = (q - 0.5) * vec2(u_res.x / u_res.y, 1.0);
  // Warm golden-amber sunset cinema lightfield
  vec3 bg = mix(vec3(0.16, 0.06, 0.08), vec3(0.42, 0.18, 0.08), smoothstep(0.0, 0.85, q.y));
  bg = mix(bg, vec3(0.95, 0.56, 0.22), exp(-length(p - vec2(-0.18, 0.10)) * 2.1) * 0.78);
  // Subtle glowing horizon wave bands
  float wave = sin(p.x * 5.0 + t * 0.6) * 0.08 + cos(p.y * 7.0 - t * 0.4) * 0.05;
  float band = smoothstep(0.14, 0.0, abs(p.y + wave + 0.08));
  bg += vec3(1.0, 0.78, 0.36) * band * 0.36;
  // Concentric geometric cinema arcs
  float r = length(p - vec2(-0.18, 0.10));
  float ring = smoothstep(0.008, 0.0, abs(fract(r * 4.5 - t * 0.08) - 0.5) - 0.015);
  bg += vec3(1.0, 0.88, 0.62) * ring * 0.16 * smoothstep(0.95, 0.1, r);
  // Fine diagonal texture & soft bokeh
  vec2 g = abs(fract(p * 8.0) - 0.5);
  float grid = smoothstep(0.485, 0.5, max(g.x, g.y));
  bg += vec3(1.0, 0.72, 0.38) * grid * 0.07;
  float vig = smoothstep(1.35, 0.25, length(p));
  return clamp(bg * (0.62 + 0.38 * vig), 0.0, 1.0);
}

vec3 procSceneB(vec2 uv, float t) {
  vec2 q = clamp(uv, 0.0, 1.0);
  vec2 p = (q - 0.5) * vec2(u_res.x / u_res.y, 1.0);
  // Cool nocturnal sapphire-cyan aurora prism lightfield
  vec3 bg = mix(vec3(0.03, 0.07, 0.16), vec3(0.07, 0.24, 0.38), smoothstep(0.0, 1.0, q.y));
  bg = mix(bg, vec3(0.18, 0.82, 0.96), exp(-length(p - vec2(0.20, -0.06)) * 2.0) * 0.72);
  // Crystalline diagonal prism beams
  vec2 rp = rot2(0.55) * p;
  float beam = exp(-abs(rp.x - 0.12 * sin(t * 0.5)) * 8.5) + exp(-abs(rp.x + 0.36) * 10.0) * 0.65;
  bg += vec3(0.42, 0.92, 1.0) * beam * 0.35;
  // Geometric diamond lattice
  vec2 dp = abs(fract(rot2(0.7854) * p * 5.0) - 0.5);
  float dia = smoothstep(0.475, 0.495, max(dp.x, dp.y));
  bg += vec3(0.60, 0.84, 1.0) * dia * 0.14;
  float vig = smoothstep(1.35, 0.25, length(p));
  return clamp(bg * (0.65 + 0.35 * vig), 0.0, 1.0);
}

vec3 sampleSceneA(vec2 uv) {
  vec2 q = clamp(uv, 0.0, 1.0);
  vec3 c = (u_hasTexA > 0.5) ? TEX2D(u_texA, vec2(q.x, 1.0 - q.y)).rgb : procSceneA(q, u_time);
  return (u_reverse > 0.5) ? ((u_hasTexB > 0.5) ? TEX2D(u_texB, vec2(q.x, 1.0 - q.y)).rgb : procSceneB(q, u_time)) : c;
}

vec3 sampleSceneB(vec2 uv) {
  vec2 q = clamp(uv, 0.0, 1.0);
  vec3 c = (u_hasTexB > 0.5) ? TEX2D(u_texB, vec2(q.x, 1.0 - q.y)).rgb : procSceneB(q, u_time);
  return (u_reverse > 0.5) ? ((u_hasTexA > 0.5) ? TEX2D(u_texA, vec2(q.x, 1.0 - q.y)).rgb : procSceneA(q, u_time)) : c;
}

float clampLumaEndpoints(float m, float p) {
  float m1 = mix(0.0, m, smoothstep(0.0, 0.025, p));
  return clamp(mix(m1, 1.0, smoothstep(0.975, 1.0, p)), 0.0, 1.0);
}
"""
