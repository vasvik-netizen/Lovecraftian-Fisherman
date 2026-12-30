shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Røyk fra piper: én flate som snur seg mot kameraet. Billig nok for Raspberry Pi.
uniform sampler2D noise : repeat_enable;
uniform vec3 col : source_color = vec3(0.10, 0.09, 0.08);
uniform float t = 0.0;
uniform float wind = 0.4;
uniform float light = 1.0;
void vertex() {
	vec3 to = CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz;
	vec3 r = normalize(vec3(to.z, 0.0, -to.x));
	float s = length(MODEL_MATRIX[1].xyz);
	float h = 1.0 - UV.y;
	vec3 p = MODEL_MATRIX[3].xyz + (r * VERTEX.x * (0.25 + h * 1.5) + vec3(0.0, h * 9.0 * (1.0 - 0.35 * wind), 0.0)) * s;
	p += vec3(0.8, 0.0, 0.45) * h * h * (3.0 + 7.0 * wind) * s;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
}
void fragment() {
	float h = 1.0 - UV.y;
	float n = texture(noise, vec2(UV.x * 0.35, UV.y * 0.7 + t * 0.09)).r * 0.6 + texture(noise, vec2(UV.x * 0.8 + 0.3, UV.y * 1.6 + t * 0.16)).g * 0.4;
	float side = 1.0 - pow(abs(UV.x * 2.0 - 1.0), 2.0);
	ALBEDO = mix(col, col * 1.8 + 0.05, n) * (0.25 + 0.75 * light);
	ALPHA = clamp(smoothstep(0.30, 0.62, n * side + (1.0 - h) * 0.16) * (1.0 - h * h) * smoothstep(0.0, 0.05, h) * 0.8, 0.0, 0.85);
}
