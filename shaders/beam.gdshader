shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float power = 0.0;
uniform vec3 col : source_color = vec3(1.0, 0.85, 0.55);
void fragment() {
	float e = 1.0 - abs(UV.x * 2.0 - 1.0);
	ALBEDO = col;
	ALPHA = pow(e, 1.8) * (1.0 - UV.y) * (1.0 - UV.y) * power;
}
