shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Malstrøm og ringer fra kreftene. Ligger på de samme bølgene som ocean.gdshader.
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec4 w0; uniform vec4 w1; uniform vec4 w2; uniform vec4 w3;
uniform float t = 0.0;
uniform float amp = 0.4;
uniform float power = 1.0;
uniform float light = 1.0;
uniform float ring = -1.0;      // 0-1: utvidende ring i stedet for virvel
uniform float flat_y = 0.0;     // 1 på land: følger ikke bølgene
uniform vec3 col : source_color = vec3(0.62, 0.81, 0.60);
float wave(vec4 w, vec2 p) { return w.w * sin(dot(w.xy, p) + w.z * t); }
void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y += (wave(w0, wp.xz) + wave(w1, wp.xz) + wave(w2, wp.xz) + wave(w3, wp.xz)) * amp * (1.0 - flat_y);
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x) / 6.28318;
	float n = texture(noise, p * 1.7 + 0.5).g;
	if (ring >= 0.0) {
		float d = abs(r - ring * 0.95 + (n - 0.5) * 0.10);
		float k = (1.0 - smoothstep(0.010, 0.022 + 0.05 * ring, d)) + 0.35 * step(0.55, n) * smoothstep(ring - 0.3, ring, r) * step(r, ring);
		ALBEDO = col * (0.5 + 0.5 * light);
		ALPHA = clamp(k, 0.0, 1.0) * (1.0 - ring) * power;
	} else {
		float s = log(max(r, 0.03));
		// Malte strøk som trekkes inn i en spiral. Tre armer, så sømmen i vinkelen går opp.
		vec4 m = texture(malt, vec2(a * 3.0 + s * 1.1 + t * 0.10, s * 0.55 + t * 0.16));
		vec4 q = texture(malt, vec2(a * 2.0 + s * 0.8 + t * 0.07, s * 0.9 + t * 0.24) + 0.4);
		float foam = step(0.60, m.r * 0.62 + q.b * 0.5) * smoothstep(0.12, 0.3, r) + step(0.66, q.r) * 0.5;
		float edge = 1.0 - smoothstep(0.62, 1.0, r + (n - 0.5) * 0.35);
		vec3 dark = vec3(0.004, 0.009, 0.011);
		ALBEDO = mix(dark, vec3(0.50, 0.50, 0.43) * max(light, 0.55), clamp(foam, 0.0, 1.0) * (0.35 + 0.65 * r));
		ALPHA = clamp(edge * (0.92 - 0.50 * smoothstep(0.35, 0.9, r) + foam * 0.4), 0.0, 0.96) * power;
	}
}
