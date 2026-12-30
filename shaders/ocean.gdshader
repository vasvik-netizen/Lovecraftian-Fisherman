shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx, shadows_disabled;
#include "res://shaders/luft.gdshaderinc"
uniform sampler2D hmap : filter_linear, repeat_disable;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
uniform sampler2D ripple : repeat_enable, filter_linear_mipmap, hint_normal;
uniform float t = 0.0;
uniform float amp = 0.4;
uniform vec4 w0; uniform vec4 w1; uniform vec4 w2; uniform vec4 w3; // k.x, k.z, fart, høydeandel
uniform vec3 deep : source_color = vec3(0.02, 0.07, 0.09);
uniform vec3 shallow : source_color = vec3(0.10, 0.23, 0.22);
uniform vec3 sky_h : source_color = vec3(0.5);
uniform vec3 sky_z : source_color = vec3(0.3);
uniform float rain = 0.0;
uniform float storm = 0.0;
uniform int lykter = 0;        // lykter på land og båt som speiles
uniform vec4 lykt[8];          // sted og styrke
uniform vec3 lyktfarge[8];
varying float sol;
varying vec3 wp;
varying float att;

float wave(vec4 w, vec2 p) { return w.w * sin(dot(w.xy, p) + w.z * t); }
vec2 slope(vec4 w, vec2 p) { return w.xy * w.w * cos(dot(w.xy, p) + w.z * t); }
// Demper alt som drar mot turkis, uansett hva himmelen sender.
vec3 mute(vec3 c, float top) {
	float l = dot(c, vec3(0.3, 0.6, 0.1));
	return mix(vec3(l) * vec3(0.86, 1.0, 1.04), c, 0.30) * min(1.0, top / max(l, 0.001));
}

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float d = -textureLod(hmap, wp.xz / 3200.0 + 0.5, 0.0).r;
	att = clamp(d / 10.0, 0.12, 1.0) * amp;
	float far = 1.0 - smoothstep(500.0, 1100.0, length(VERTEX.xz));
	VERTEX.y += (wave(w0, wp.xz) + wave(w1, wp.xz) + wave(w2, wp.xz) + wave(w3, wp.xz)) * att * far;
	wp.y = VERTEX.y;
	sol = solflekk(wp);
}
void fragment() {
	float d = -texture(hmap, wp.xz / 3200.0 + 0.5).r;
	float dist = length(VERTEX);
	vec2 s = (slope(w0, wp.xz) + slope(w1, wp.xz) + slope(w2, wp.xz) + slope(w3, wp.xz)) * att;
	vec2 r1 = texture(ripple, wp.xz * 0.061 + vec2(t * 0.018, t * 0.011)).xy * 2.0 - 1.0;
	vec4 m = texture(malt, wp.xz * vec2(0.018, 0.034) + r1 * 0.018 + vec2(t * 0.004, t * 0.002));
	float fade = 1.0 / (1.0 + dist * 0.010);
	s += (r1 * 0.30 + (m.rb - 0.5) * 0.42) * (0.30 + 0.70 * min(amp, 1.2)) * (0.35 + 0.65 * fade);
	s += (m.ga - 0.5) * rain * 0.25 * fade;
	vec3 n = normalize(vec3(-s.x, 1.0, -s.y));
	vec3 vn = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float fr = 0.09 + 0.86 * pow(1.0 - clamp(dot(vn, VIEW), 0.0, 1.0), 4.6);
	float crest = wp.y / max(amp, 0.1);
	float fn = texture(noise, wp.xz * 0.060 + vec2(t * 0.010, 0.0)).g;
	// Skumkant som i Dredge: ei smal, skarp stripe ved land, og ei tynnere som trekker seg ut og inn.
	float edge = d + (m.r - 0.5) * 0.55 + (fn - 0.5) * 0.5;
	float pull = 1.15 + 0.45 * sin(t * 0.6 + wp.x * 0.05 + wp.z * 0.04);
	float shore = (1.0 - smoothstep(0.30, 0.38, edge)) * smoothstep(-0.05, 0.02, edge) * step(0.30, m.b * 0.6 + fn * 0.5);
	shore = max(shore, smoothstep(pull - 0.10, pull - 0.05, edge) * (1.0 - smoothstep(pull + 0.03, pull + 0.09, edge)) * step(0.36, m.a));
	float caps = smoothstep(0.75, 0.95, crest + (m.r - 0.5) * 0.9 + storm * 0.25) * step(0.52, fn) * smoothstep(0.50, 1.1, amp);
	float foam = clamp(shore + caps * 0.7, 0.0, 1.0);
	vec3 dp = mute(deep, 0.028);
	vec3 sh = mute(shallow, 0.050);
	// Grunna i to flate trinn, ikke en myk overgang.
	float dd = d + (m.a - 0.5) * 3.0;
	vec3 base = mix(sh, dp, 0.5 * smoothstep(1.6, 2.4, dd) + 0.5 * smoothstep(7.0, 9.0, dd));
	base *= (0.80 + 0.45 * step(0.60, m.r)) * (1.0 - 0.35 * storm);
	float up = clamp(n.y * 0.6 + abs(s.x + s.y) * 0.8 - 0.25, 0.0, 1.0);
	vec3 refl = mix(sky_h, sky_z, up);
	float lum = clamp(dot(sky_h, vec3(0.3, 0.6, 0.1)) * 1.7, 0.10, 1.0);
	// Himmelen speiles i strøk: hele flekker lyser, resten er mørkt.
	float dab = 0.55 + 0.35 * step(0.46, m.r) + 0.55 * step(0.70, m.r);
	ALBEDO = mix(base, vec3(0.50, 0.49, 0.41), foam);
	vec3 cam = CAMERA_POSITION_WORLD;
	vec3 til = wp - cam;
	// Lyset skinner gjennom bølgetoppene når du ser mot sola.
	float mot = max(dot(normalize(til), vec3(dis_retning.x, 0.0, dis_retning.z)), 0.0);
	vec3 gjennom = sh * vec3(0.80, 1.15, 1.0) * smoothstep(0.10, 0.75, crest + (m.r - 0.5) * 0.5) * (0.7 + 2.2 * mot * mot) * fade;
	vec3 ut = (refl * fr * 0.85 * dab + (base + gjennom) * lum) * (0.62 + 0.38 * sol);
	// Lange, brutte striper av lykteskinn.
	for (int i = 0; i < lykter; i++) {
		vec2 a = lykt[i].xz - cam.xz;
		float la = max(length(a), 0.5);
		a /= la;
		float fram = dot(til.xz, a);
		float side = til.x * a.y - til.z * a.x + dot(s, vec2(a.y, -a.x)) * (1.0 + fram * 0.05) * 2.2;
		float br = 0.35 + fram * 0.012;
		float midt = la * cam.y / max(cam.y + lykt[i].y, 0.5);
		float k = exp(-side * side / (br * br)) * smoothstep(midt * 0.30, midt * 0.95, fram) * (1.0 - smoothstep(la * 0.92, la, fram));
		ut += lyktfarge[i] * k * lykt[i].w * 0.05 * (0.25 + 0.75 * smoothstep(0.38, 0.62, m.r + s.x * 0.6));
	}
	EMISSION = mix(ut, vec3(0.20, 0.20, 0.17) * lum * (0.7 + 0.3 * sol), foam);
	FOG = dis(cam, til);
	NORMAL = vn;
	ROUGHNESS = mix(0.30, 0.62, clamp(dist / 220.0 + foam, 0.0, 1.0));
	SPECULAR = mix(0.05, 0.26, smoothstep(0.52, 0.66, m.r)) * (0.3 + 0.7 * sol) * (1.0 - storm * 0.7);
}
