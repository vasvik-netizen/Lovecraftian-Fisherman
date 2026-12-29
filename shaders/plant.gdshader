shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled;
uniform float t = 0.0;
uniform float wind = 0.4;
uniform float bend = 0.06;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float k = VERTEX.y * VERTEX.y * bend * 0.12 + VERTEX.y * bend;
	VERTEX.x += (sin(t * 1.7 + o.x * 0.3 + o.z * 0.21) * 0.5 + 0.7) * k * wind;
	VERTEX.z += cos(t * 1.3 + o.x * 0.2) * k * wind * 0.4;
}
void fragment() {
	ALBEDO = COLOR.rgb;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
