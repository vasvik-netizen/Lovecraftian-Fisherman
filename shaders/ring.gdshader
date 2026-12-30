shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D noise : repeat_enable;
uniform vec3 col : source_color = vec3(0.8, 0.9, 0.88);
uniform vec3 dark : source_color = vec3(0.01, 0.03, 0.04);
uniform float t = 0.0;
uniform float swirl = 0.0;
uniform float light = 1.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	float n = texture(noise, vec2(a * 0.159 * 3.0 + swirl * (r * 1.4 + t * 0.1), r * 0.8 - t * 0.10)).g;
	float rings = smoothstep(0.55, 0.8, sin(r * 20.0 - t * 2.4 + n * 3.0) * 0.5 + 0.5) * (1.0 - swirl);
	float lines = smoothstep(0.55, 0.72, n) * swirl;
	float edge = 1.0 - smoothstep(0.55, 1.0, r);
	float k = (rings * 0.22 + lines * 0.5) * edge * smoothstep(0.0, 0.3, r + 0.1);
	float d = (1.0 - smoothstep(0.1, 0.9, r)) * (0.30 + swirl * 0.55);
	ALBEDO = mix(dark, col * light, clamp(k * 2.0, 0.0, 1.0));
	ALPHA = clamp(max(k, d), 0.0, 0.92);
}
