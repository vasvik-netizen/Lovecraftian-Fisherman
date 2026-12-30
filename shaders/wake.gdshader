shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float light = 0.8;
varying vec3 wp;
void vertex() { wp = VERTEX; }
void fragment() {
	float n = texture(noise, wp.xz * 0.16).g * 0.6 + texture(noise, wp.xz * 0.43).g * 0.5;
	float e = abs(UV.x);
	float arms = smoothstep(0.45, 0.85, e) * (1.0 - smoothstep(0.9, 1.0, e));
	float core = (1.0 - smoothstep(0.0, 0.75, e)) * exp(-UV.y * 0.55);
	float k = (arms * 0.75 + core) * COLOR.a;
	ALBEDO = vec3(0.80, 0.88, 0.86) * light;
	ALPHA = clamp(k * smoothstep(0.62 - k * 0.45, 0.95 - k * 0.25, n + 0.15), 0.0, 0.85);
}
