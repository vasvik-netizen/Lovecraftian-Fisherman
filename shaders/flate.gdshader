shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Lys i og under havflata, til øyeblikkene i scripts/world/moments.gd. Bølgene er de samme som i ocean.gdshader.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec4 w0; uniform vec4 w1; uniform vec4 w2; uniform vec4 w3;
uniform float t = 0.0;
uniform float amp = 0.4;
uniform float att = 1.0;
uniform vec3 col : source_color = vec3(0.6, 0.8, 0.6);
uniform float power = 0.0;
uniform float kind = 0.0;   // 0: noe langt og lyst dypt nede, 1: ringer, 2: glitter
varying vec3 wp;
float wave(vec4 w, vec2 p) { return w.w * sin(dot(w.xy, p) + w.z * t); }
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wp.y = (wave(w0, wp.xz) + wave(w1, wp.xz) + wave(w2, wp.xz) + wave(w3, wp.xz)) * amp * att + 0.22;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float n = texture(noise, wp.xz * 0.045 + vec2(t * 0.012, -t * 0.009)).g;
	float k;
	if (kind < 0.5) {
		float q = length(p + (n - 0.5) * 0.35);
		k = pow(1.0 - smoothstep(0.0, 0.95, q), 1.6) * (0.65 + 0.35 * n);
	} else if (kind < 1.5) {
		float f = fract(r * 2.2 - t * 0.22 + (n - 0.5) * 0.25);
		k = smoothstep(0.80, 0.93, f) * (1.0 - smoothstep(0.93, 1.0, f)) * (1.0 - smoothstep(0.35, 1.0, r)) * smoothstep(0.35, 0.65, texture(noise, wp.xz * 0.23).g);
	} else {
		float s = texture(noise, wp.xz * 1.35 + vec2(t * 0.05, 0.0)).g * texture(noise, wp.xz * 0.83 - vec2(0.0, t * 0.07)).g;
		float big = smoothstep(0.42, 0.62, texture(noise, wp.xz * 0.11 - t * 0.02).g);
		k = (smoothstep(0.38, 0.52, s) * (0.35 + big) + 0.05 * big) * (1.0 - smoothstep(0.15, 1.0, r));
	}
	ALBEDO = col * k * power;
}
