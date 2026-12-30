shader_type spatial;
render_mode specular_disabled, cull_disabled;
#include "res://shaders/malt.gdshaderinc"
uniform float t = 0.0;
uniform float wind = 0.4;
uniform float bend = 0.06;
uniform float wet = 0.0;
uniform float autumn = 0.72;   // 0 på Umåløya, der alt er for grønt
varying vec3 wp;
varying float seed;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float k = VERTEX.y * VERTEX.y * bend * 0.12 + VERTEX.y * bend;
	VERTEX.x += (sin(t * 1.7 + o.x * 0.3 + o.z * 0.21) * 0.5 + 0.7) * k * wind;
	VERTEX.z += cos(t * 1.3 + o.x * 0.2) * k * wind * 0.4;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	seed = fract(sin(dot(floor(o.xz * 0.21), vec2(12.99, 78.23))) * 4375.5);
}
void fragment() {
	vec4 a = texture(malt, vec2(wp.x + wp.z, wp.y * 1.6) * 0.33);
	brush = a.r * 1.6 - 0.8;
	glans = 0.0;
	vec3 c = dusk(COLOR.rgb);
	float l = dot(c, vec3(0.3, 0.6, 0.1));
	// Høstfarger: rust, oker og mosebrunt i flekker, som i Dredge.
	vec3 au = seed < 0.4 ? vec3(1.55, 0.72, 0.46) : (seed < 0.75 ? vec3(1.32, 0.95, 0.50) : vec3(0.92, 1.0, 0.62));
	c = mix(c, l * au, autumn) * 1.55;
	c *= 0.68 + 0.36 * step(0.45, a.r) + 0.34 * step(0.68, a.b);
	ALBEDO = c * (1.0 - 0.3 * wet);
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
