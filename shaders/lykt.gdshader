shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// Glød rundt lykter på båter og sjømerker. Den holder en minste størrelse, så du ser lanternene langt ute i mørket.
uniform float power = 1.0;
varying float far;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	vec3 c = (VIEW_MATRIX * vec4(o, 1.0)).xyz;
	float d = length(c);
	float s = length(MODEL_MATRIX[0].xyz) * max(1.0, d * 0.010);
	far = exp(-max(0.0, d - 60.0) * 0.0016);
	POSITION = PROJECTION_MATRIX * vec4(c + vec3(VERTEX.xy * s, 0.0), 1.0);
}
void fragment() {
	float r = length(UV * 2.0 - 1.0);
	float k = pow(max(0.0, 1.0 - r), 2.6) + 1.4 * smoothstep(0.20, 0.0, r);
	ALBEDO = COLOR.rgb * k * power * far;
}
