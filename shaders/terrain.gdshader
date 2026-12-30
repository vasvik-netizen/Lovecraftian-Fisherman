shader_type spatial;
render_mode specular_disabled;
#include "res://shaders/malt.gdshaderinc"
uniform float wet = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 fn = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	vec3 g = (INV_VIEW_MATRIX * vec4(fn, 0.0)).xyz;
	vec4 b = texture(malt, wp.zx * 0.033);
	vec4 a = texture(malt, abs(g.y) > 0.80 ? wp.xz * 0.21 : vec2(dot(wp.xz, normalize(vec2(-g.z, g.x) + 1e-5)) * 0.07, -wp.y * 0.16));
	brush = a.r * 0.9 + b.a * 0.9 - 0.9;
	vec3 c = dusk(COLOR.rgb);
	// Bart berg der det er bratt, med skarp og flisete kant mot lyngen. Alfa i hjørnet er 0 på sti og tun.
	float rock = smoothstep(0.02, 0.05, 0.915 - g.y + (a.a - 0.5) * 0.10 + (b.r - 0.5) * 0.10) * COLOR.a;
	vec3 stone = vec3(0.046, 0.040, 0.043);
	float strata = step(0.5, fract(wp.y * 0.21 + b.r * 0.9 + a.r * 0.25));
	stone *= 0.75 + 0.55 * strata + 0.75 * step(0.60, a.r) + 0.9 * step(0.80, a.b);
	stone = mix(stone, c * 0.9, 0.22);
	stone = mix(stone, vec3(0.085, 0.032, 0.018), smoothstep(0.5, 0.8, a.g) * 0.35 * step(0.5, b.a));
	// Lyng, gress og jord i flate flekker.
	c *= 0.62 + 0.34 * step(0.40, a.r) + 0.30 * step(0.64, a.b) + 0.55 * (b.a - 0.35);
	c = mix(c, dot(c, vec3(0.5)) * vec3(0.62, 0.55, 0.30), step(0.67, b.b * 0.5 + b.r * 0.5) * 0.55 * COLOR.a);
	c = mix(c, stone, rock);
	// Våt, mørk kant ved sjøen og ei stripe med salt over.
	float y = wp.y + (a.a - 0.5) * 0.9;
	c = mix(c, vec3(0.012, 0.014, 0.014) + c * 0.22, 1.0 - smoothstep(0.75, 0.95, y));
	ALBEDO = c * (1.0 - 0.35 * wet);
	NORMAL = normalize(mix(NORMAL, fn, 0.85));
}
