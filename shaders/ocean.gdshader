shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx, shadows_disabled;
uniform sampler2D hmap : filter_linear, repeat_disable;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D ripple : repeat_enable, filter_linear_mipmap, hint_normal;
uniform float t = 0.0;
uniform float amp = 0.4;
uniform vec4 w0; uniform vec4 w1; uniform vec4 w2; uniform vec4 w3; // k.x, k.z, fart, høydeandel
uniform vec3 deep : source_color = vec3(0.02, 0.07, 0.09);
uniform vec3 shallow : source_color = vec3(0.10, 0.23, 0.22);
uniform vec3 sky_h : source_color = vec3(0.5);
uniform vec3 sky_z : source_color = vec3(0.3);
varying vec3 wp;
varying float att;

float wave(vec4 w, vec2 p) { return w.w * sin(dot(w.xy, p) + w.z * t); }
vec2 slope(vec4 w, vec2 p) { return w.xy * w.w * cos(dot(w.xy, p) + w.z * t); }

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float d = -textureLod(hmap, wp.xz / 3200.0 + 0.5, 0.0).r;
	att = clamp(d / 10.0, 0.12, 1.0) * amp;
	float far = 1.0 - smoothstep(500.0, 1100.0, length(VERTEX.xz));
	VERTEX.y += (wave(w0, wp.xz) + wave(w1, wp.xz) + wave(w2, wp.xz) + wave(w3, wp.xz)) * att * far;
	wp.y = VERTEX.y;
}
void fragment() {
	float d = -texture(hmap, wp.xz / 3200.0 + 0.5).r;
	float dist = length(VERTEX);
	vec2 s = (slope(w0, wp.xz) + slope(w1, wp.xz) + slope(w2, wp.xz) + slope(w3, wp.xz)) * att;
	vec2 r1 = texture(ripple, wp.xz * 0.071 + vec2(t * 0.018, t * 0.011)).xy * 2.0 - 1.0;
	vec2 r2 = texture(ripple, wp.xz * 0.023 - vec2(t * 0.007, -t * 0.009)).xy * 2.0 - 1.0;
	float fade = 1.0 / (1.0 + dist * 0.012);
	s += (r1 * 0.30 * fade + r2 * 0.34) * (0.35 + 0.65 * min(amp, 1.2));
	vec3 n = normalize(vec3(-s.x, 1.0, -s.y));
	vec3 vn = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float fr = 0.055 + 0.945 * pow(1.0 - clamp(dot(vn, VIEW), 0.0, 1.0), 4.2);
	float crest = wp.y / max(amp, 0.1);
	float fn = texture(noise, wp.xz * 0.085 + vec2(t * 0.012, 0.0)).g;
	float fn2 = texture(noise, wp.xz * 0.19 - vec2(0.0, t * 0.02)).g;
	float shore = (1.0 - smoothstep(0.0, 2.6, d + sin(t * 0.7 + d * 2.0) * 0.45)) * smoothstep(0.32, 0.62, fn * 0.6 + fn2 * 0.5);
	float caps = smoothstep(0.55, 1.35, crest) * smoothstep(0.55, 0.75, fn) * smoothstep(0.45, 1.1, amp);
	float foam = clamp(shore + caps * 0.8, 0.0, 1.0) * 0.8;
	vec3 base = mix(shallow, deep, smoothstep(0.5, 16.0, d));
	base += shallow * 0.35 * clamp(crest * 0.5 + 0.1, 0.0, 1.0);
	vec3 refl = mix(sky_h, sky_z, clamp(n.y * 0.6 + abs(s.x + s.y) * 0.8 - 0.25, 0.0, 1.0));
	ALBEDO = mix(base, vec3(0.52, 0.58, 0.57), foam);
	EMISSION = (refl * fr * 0.85 + base * sky_h * 0.5) * (1.0 - foam);
	NORMAL = vn;
	ROUGHNESS = mix(0.16, 0.6, clamp(dist / 300.0 + foam, 0.0, 1.0));
	SPECULAR = mix(0.06, 0.46, smoothstep(0.42, 0.68, fn2)); // brutt glitter, ikke en hvit flate
}
