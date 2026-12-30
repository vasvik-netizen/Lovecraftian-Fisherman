shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;
// Svakt glimt over ting man ikke har sett på ennå. Vender alltid mot kameraet.
void vertex() {
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
}
void fragment() {
	vec2 p = abs(UV * 2.0 - 1.0);
	float s = max(0.0, 1.0 - p.x - p.y * 9.0) + max(0.0, 1.0 - p.y - p.x * 9.0) + 0.6 * max(0.0, 1.0 - 3.5 * length(p));
	ALBEDO = vec3(1.0, 0.80, 0.50);
	ALPHA = clamp(s, 0.0, 1.0) * (0.22 + 0.22 * sin(TIME * 1.7 + NODE_POSITION_WORLD.x * 3.0));
}
