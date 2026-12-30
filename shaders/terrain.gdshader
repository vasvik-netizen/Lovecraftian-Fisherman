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
	vec3 c = dusk(COLOR.rgb);
	// Bart berg der det er bratt, stein og tang i fjæra, grus på sti og tun (alfa i hjørnet er 0), ellers lyng og gress i flekker.
	float rag = (b.r - 0.5) * 0.14 + (b.b - 0.5) * 0.10;
	float bratt = 0.915 - g.y + rag;
	float y = wp.y + rag * 4.0;
	float lag = 25.0;
	float m = 4.0;
	vec2 uv = wp.xz;
	if (bratt > 0.03 && COLOR.a > 0.5) {
		lag = 10.0;
		m = 5.0;
		if (g.y < 0.82) uv = vec2(abs(g.x) > abs(g.z) ? wp.z : wp.x, -wp.y);
	} else if (y < 1.7) { lag = 28.0; m = 3.0; }
	else if (COLOR.a + rag * 3.0 < 0.5) { lag = 27.0; m = 2.4; }
	else if (COLOR.g * 1.12 > COLOR.r || b.b * 0.5 + b.r * 0.5 > 0.60) { lag = 26.0; m = 3.0; }
	vec3 q = vec3(uv / m, lag);
	// Målestokken settes for hånd, ellers får kanten mellom to lag ei stripe av feil mipmap.
	vec2 dx = dFdx(wp.xz) / m;
	vec2 dy = dFdy(wp.xz) / m;
	if (lag == 10.0 && g.y < 0.82) { dx = dFdx(vec2(wp.x + wp.z, wp.y)) / m; dy = dFdy(vec2(wp.x + wp.z, wp.y)) / m; }
	vec4 t = textureGrad(flater, q, dx, dy);
	if (lag > 24.5 && lag < 26.5) {   // plantene tar det meste av fargen fra øya
		float tl = dot(t.rgb, vec3(0.3, 0.59, 0.11));
		t = vec4(mix(vec3(0.5), mix(vec3(0.10 + tl), t.rgb, 0.45 * t.a), 0.62), t.a * 0.30);
	}
	brush = (dot(t.rgb, vec3(0.333)) - 0.45) * 0.7 + (b.a - 0.5) * 0.5;
	if (lag == 10.0) c = mix(vec3(0.050, 0.044, 0.047), c, 0.25);
	else if (lag == 28.0) c = mix(vec3(0.040, 0.037, 0.034), c, 0.35);
	c = flate(c, t) * (0.72 + 0.62 * b.a);
	c *= mix(2.1, 1.0, smoothstep(0.0, 0.055, dot(c, vec3(0.3, 0.59, 0.11))));   // svart jord skal ikke bli et hull i bildet
	glans = 0.0;
	vec3 n = normalize(mix(NORMAL, fn, 0.85));
	if (detalj > 0.5) {
		vec3 r = textureGrad(relieff, q, dx, dy).rgb;
		glans = r.b * (0.3 + 0.9 * wet) + 0.35 * (1.0 - smoothstep(0.75, 1.1, y));
		n = vipp(n, r, dFdx(VERTEX), dFdy(VERTEX), dFdx(uv / m), dFdy(uv / m), 0.5);
	}
	// Våt, mørk kant ved sjøen.
	c = mix(c, vec3(0.012, 0.014, 0.014) + c * 0.30, 1.0 - smoothstep(0.65, 0.95, y));
	ALBEDO = c * (1.0 - 0.35 * wet);
	NORMAL = n;
}
