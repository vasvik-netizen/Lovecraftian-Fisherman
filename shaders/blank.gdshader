shader_type spatial;
render_mode unshaded, blend_mix, cull_back, shadows_disabled;
// Den som ikke er ført opp noe sted. Bare omrisset er igjen.
uniform vec3 col : source_color = vec3(0.62, 0.81, 0.60);
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = mix(vec3(0.02, 0.03, 0.03), col, f);
	ALPHA = 0.10 + 0.55 * f;
}
