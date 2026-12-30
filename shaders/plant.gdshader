shader_type spatial;
render_mode specular_disabled, cull_disabled;
#include "res://shaders/malt.gdshaderinc"
uniform float t = 0.0;
uniform float wind = 0.4;
uniform float bend = 0.06;
uniform float wet = 0.0;
uniform float autumn = 0.72;   // 0 på Umåløya, der alt er for grønt
uniform sampler2D planter : repeat_disable, filter_linear_mipmap;   // malte planter fra tools/teksturer/planter.py
varying flat int lag;   // 30 = kort med malt plante, under 30 = vanlig flate (stammer), 31 = umerket
varying vec3 wp;
varying float seed;
void vertex() {
	lag = int(COLOR.a * 255.0 + 0.5) / 8;
	vec3 o = MODEL_MATRIX[3].xyz;
	float k = VERTEX.y * VERTEX.y * bend * 0.12 + VERTEX.y * bend;
	VERTEX.x += (sin(t * 1.7 + o.x * 0.3 + o.z * 0.21) * 0.5 + 0.7) * k * wind;
	VERTEX.z += cos(t * 1.3 + o.x * 0.2) * k * wind * 0.4;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sol = solflekk(wp);
	disen = dis(CAMERA_POSITION_WORLD, wp - CAMERA_POSITION_WORLD);
	seed = fract(sin(dot(floor(o.xz * 0.21), vec2(12.99, 78.23))) * 4375.5);
}
void fragment() {
	glans = 0.0;
	if (lag == 30) {
		vec4 q = texture(planter, UV);
		// Små mipmaps tynner ut bladene, så terskelen synker med avstanden.
		vec2 px = fwidth(UV) * 2048.0;
		if (q.a < mix(0.5, 0.22, clamp(log2(max(px.x, px.y)) * 0.25, 0.0, 1.0))) discard;
		vec3 p = q.rgb * q.rgb;
		float g = dot(p, vec3(0.3, 0.6, 0.1));
		// Hver plante får sin egen tone: rust, oker eller mosebrun. Umåløya er grønnere enn den skal være.
		vec3 tone = seed < 0.4 ? vec3(1.12, 0.90, 0.78) : (seed < 0.75 ? vec3(1.06, 1.0, 0.80) : vec3(0.88, 0.98, 0.82));
		p = mix(mix(vec3(g), p, 1.1) * vec3(0.84, 0.88, 0.56), mix(vec3(g), p, 0.80) * tone, clamp(autumn * 1.4, 0.0, 1.0));
		brush = (g - 0.12) * 1.2;
		ALBEDO = p * (0.80 + 0.45 * fract(seed * 7.0)) * COLOR.rgb * (1.0 - 0.3 * wet);
	} else if (lag < 30) {
		vec4 q = texture(flater, vec3(UV, float(lag)));
		brush = (dot(q.rgb, vec3(0.333)) - 0.45) * 1.1;
		ALBEDO = flate(dusk(COLOR.rgb) * 1.45, q) * (1.0 - 0.3 * wet);
		if (!FRONT_FACING) NORMAL = -NORMAL;
	} else {
		vec4 a = texture(malt, vec2(wp.x + wp.z, wp.y * 1.6) * 0.33);
		brush = a.r * 1.6 - 0.8;
		vec3 c = dusk(COLOR.rgb);
		float l = dot(c, vec3(0.3, 0.6, 0.1));
		// Høstfarger: rust, oker og mosebrunt i flekker, som i Dredge.
		vec3 au = seed < 0.4 ? vec3(1.55, 0.72, 0.46) : (seed < 0.75 ? vec3(1.32, 0.95, 0.50) : vec3(0.92, 1.0, 0.62));
		c = mix(c, l * au, autumn) * 1.55;
		c *= 0.68 + 0.36 * step(0.45, a.r) + 0.34 * step(0.68, a.b);
		ALBEDO = c * (1.0 - 0.3 * wet);
		if (!FRONT_FACING) NORMAL = -NORMAL;
	}
	EMISSION = fyll(ALBEDO, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	FOG = disen;
}
