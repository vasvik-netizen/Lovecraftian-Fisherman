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
uniform vec4 kaster = vec4(0.0);    // lyskasteren på båten: sted og styrke
uniform vec4 kaster_ret = vec4(0.0, 0.0, -1.0, 40.0);   // retning og rekkevidde
uniform vec3 kaster_farge : source_color = vec3(1.0, 0.86, 0.62);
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
	float fade = 1.0 / (1.0 + dist * 0.010);
	float ro = min(amp, 1.2);
	// Store, rolige former først: dønningene bærer bildet, krusningene bryter bare kantene på dem.
	vec2 dyn = (slope(w0, wp.xz) + slope(w1, wp.xz) + slope(w2, wp.xz) + slope(w3, wp.xz)) * att;
	vec2 r1 = texture(ripple, wp.xz * 0.043 + vec2(t * 0.014, t * 0.009)).xy * 2.0 - 1.0;
	vec2 r2 = texture(ripple, wp.zx * 0.131 - vec2(t * 0.021, t * 0.013)).xy * 2.0 - 1.0;
	vec4 m = texture(malt, wp.xz * vec2(0.016, 0.030) + r1 * 0.030 + vec2(t * 0.004, t * 0.002));
	vec2 krus = r1 * 0.34 + r2 * 0.26 * fade;
	vec2 s = dyn * 1.25 + krus * (0.30 + 0.62 * ro) * (0.30 + 0.70 * fade);
	s += (m.ga - 0.5) * rain * 0.25 * fade;
	vec3 n = normalize(vec3(-s.x, 1.0, -s.y));
	vec3 vn = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float fr = 0.07 + 0.88 * pow(1.0 - clamp(dot(vn, VIEW), 0.0, 1.0), 4.2);
	float crest = wp.y / max(amp, 0.1);
	float fn = texture(noise, wp.xz * 0.060 + r1 * 0.05 + vec2(t * 0.010, 0.0)).g;
	// Skumkant som i Dredge: ei smal, skarp stripe ved land, og ei tynnere som trekker seg ut og inn.
	float edge = d + (m.r - 0.5) * 0.45 + r1.x * 0.45;
	float pull = 1.15 + 0.45 * sin(t * 0.6 + wp.x * 0.05 + wp.z * 0.04);
	float shore = (1.0 - smoothstep(0.30, 0.38, edge)) * smoothstep(-0.05, 0.02, edge) * step(0.26, m.b * 0.6 + fn * 0.5);
	shore = max(shore, smoothstep(pull - 0.10, pull - 0.05, edge) * (1.0 - smoothstep(pull + 0.03, pull + 0.09, edge)) * step(0.36, m.a));
	// Brott på toppene: korte strøk der bølga er høyest, og lange striper som vinden drar nedover ryggen i storm.
	float topp = crest + r1.y * 0.45 + r2.x * 0.20;
	float brott = smoothstep(0.78, 0.88, topp) * step(0.47, m.r + (topp - 0.8) * 0.5);
	float stripe = smoothstep(0.0, 0.07, m.a + fn * 0.22 + clamp(crest, -0.5, 0.8) * 0.16 - 0.94) * storm * smoothstep(90.0, 20.0, dist);
	float caps = brott * smoothstep(0.50, 1.0, amp);
	float foam = clamp(shore + caps * 0.85 + stripe * 0.55, 0.0, 1.0);
	vec3 dp = mute(deep, 0.028);
	vec3 sh = mute(shallow, 0.050);
	// Grunna i to flate trinn, ikke en myk overgang.
	float dd = d + (m.a - 0.5) * 2.0 + r1.y * 1.2;
	vec3 base = mix(sh, dp, 0.5 * smoothstep(1.6, 2.4, dd) + 0.5 * smoothstep(7.0, 9.0, dd));
	// Bølgedalene er mørke, ryggene litt lysere. Strøkene er bare en svak tone oppå.
	float rygg = smoothstep(-0.55, 0.75, crest + (m.r - 0.5) * 0.35);
	base *= mix(0.62, 1.22, rygg) * (0.92 + 0.16 * step(0.60, m.r)) * (1.0 - 0.35 * storm);
	float up = clamp(n.y * 0.6 + abs(s.x + s.y) * 0.8 - 0.25, 0.0, 1.0);
	vec3 refl = mix(sky_h, sky_z, up);
	refl = mix(vec3(dot(refl, vec3(0.3, 0.6, 0.1))) * vec3(0.90, 1.0, 1.06), refl, 0.72);   // ikke blåere enn himmelen ser ut
	float lum = clamp(dot(sky_h, vec3(0.3, 0.6, 0.1)) * 1.7, 0.10, 1.0);
	// Himmelen speiles i to flate toner med oppflisset kant, styrt av hvor bølgesiden vender.
	float speil = fr + (m.r - 0.5) * 0.16;
	float dab = 0.58 + 0.34 * smoothstep(0.17, 0.21, speil) + 0.22 * smoothstep(0.42, 0.47, speil);
	ALBEDO = mix(base, vec3(0.43, 0.46, 0.44), foam);
	vec3 cam = CAMERA_POSITION_WORLD;
	vec3 til = wp - cam;
	vec3 syn = til / max(dist, 0.01);
	// Lyset skinner gjennom bølgetoppene når du ser mot sola.
	float mot = max(dot(syn, vec3(dis_retning.x, 0.0, dis_retning.z)), 0.0);
	vec3 gjennom = sh * vec3(0.72, 1.18, 1.02) * smoothstep(0.15, 0.85, crest + (m.r - 0.5) * 0.3) * (0.7 + 2.4 * mot * mot) * fade;
	vec3 ut = (refl * fr * 0.92 * dab + (base + gjennom) * lum) * (0.62 + 0.38 * sol);
	// Glitter: små, skarpe glimt i ei gate mot sola eller månen.
	vec3 lysret = normalize(dis_retning * vec3(1.0, 2.0, 1.0));
	float gl = max(dot(reflect(syn, n), lysret), 0.0);
	float korn = m.b * 0.5 + r2.y * 0.25 + 0.25;
	ut += dis_sol * (smoothstep(0.50, 0.62, pow(gl, 14.0) * 0.75 + korn * 0.42) * pow(gl, 5.0) * 0.55) * sol * (1.0 - storm) * (1.0 - foam);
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
	// Lyskasteren: ei varm vifte på sjøen foran båten. Bølgesidene som vender mot den, lyser mest.
	float kast = 0.0;
	if (kaster.w > 0.01) {
		vec3 kv = wp - kaster.xyz;
		float kl = max(length(kv.xz), 0.5);
		float ang = dot(kv.xz / kl, normalize(kaster_ret.xz)) + (m.r - 0.5) * 0.02;
		kast = smoothstep(0.86, 0.96, ang) * smoothstep(3.0, 11.0, kl) * pow(clamp(1.0 - kl / kaster_ret.w, 0.0, 1.0), 0.95) * kaster.w;
		float vendt = 0.5 - dot(s, kaster_ret.xz) * 1.6;
		ut += kaster_farge * kast * (vec3(0.10, 0.13, 0.12) + 0.62 * smoothstep(0.50, 0.66, vendt + (m.r - 0.5) * 0.5));
	}
	EMISSION = mix(ut, mix(vec3(0.20, 0.215, 0.205), sky_h, 0.35) * lum * (0.7 + 0.3 * sol) + kaster_farge * kast * 0.85, foam);
	FOG = dis(cam, til);
	NORMAL = vn;
	ROUGHNESS = mix(0.30, 0.62, clamp(dist / 220.0 + foam, 0.0, 1.0));
	SPECULAR = mix(0.03, 0.10, smoothstep(0.52, 0.66, m.r)) * (0.3 + 0.7 * sol) * (1.0 - storm * 0.7);
}
