shader_type spatial;
render_mode specular_disabled;
#include "res://shaders/malt.gdshaderinc"
uniform float wet = 0.0;
varying vec3 wp;
varying float hul;   // -1 i kløfter, 1 på rygger
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	hul = UV.x;
	sol = solflekk(wp);
	disen = dis(CAMERA_POSITION_WORLD, wp - CAMERA_POSITION_WORLD);
}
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
	// Store, skjeve bølger i koordinaten og større mønster på avstand. Da ser en ikke at flisene gjentar seg.
	vec4 stor = texture(malt, wp.zx * 0.0041 + wp.y * 0.006);
	float z = -VERTEX.z;
	float grov = smoothstep(26.0, 80.0, z + (b.r - 0.5) * 30.0);
	// Myke bølger. Penselstrøkene er for kantete til dette og ga marmormønster i berget.
	vec2 bolge = vec2(sin(wp.z * 0.11 + 1.5 * sin(wp.x * 0.07)), sin(wp.x * 0.13 + 1.7 * sin(wp.z * 0.06) + wp.y * 0.05));
	uv += bolge * m * 0.28;
	vec3 q = vec3(uv / m, lag);
	// Målestokken settes for hånd, ellers får kanten mellom to lag ei stripe av feil mipmap.
	vec2 dx = dFdx(wp.xz) / m;
	vec2 dy = dFdy(wp.xz) / m;
	if (lag == 10.0 && g.y < 0.82) { dx = dFdx(vec2(wp.x + wp.z, wp.y)) / m; dy = dFdy(vec2(wp.x + wp.z, wp.y)) / m; }
	vec4 t;
	const mat2 vri = mat2(vec2(0.217, 0.124), vec2(-0.124, 0.217));   // fire ganger så stort, vridd 30 grader
	if (detalj > 0.5) {
		t = textureGrad(flater, q, dx, dy);
		vec2 skraa = lag == 10.0 && g.y < 0.82 ? q.xy * vec2(0.23, 0.31) : vri * q.xy;
		vec4 t2 = textureGrad(flater, vec3(skraa + 0.37, lag), dx * 0.25, dy * 0.25);
		t = mix(t, t2, 0.28 + 0.52 * grov);
	} else {
		float st = grov > 0.5 ? 0.27 : 1.0;
		t = textureGrad(flater, vec3(q.xy * st, lag), dx * st, dy * st);
	}
	t.rgb = mix(vec3(dot(t.rgb, vec3(0.3333))), t.rgb, 0.9);
	if (lag > 24.5 && lag < 26.5) {   // plantene tar det meste av fargen fra øya
		float tl = dot(t.rgb, vec3(0.3, 0.59, 0.11));
		t = vec4(mix(vec3(0.5), mix(vec3(0.10 + tl), t.rgb, 0.45 * t.a), 0.62), t.a * 0.30);
	}
	brush = (dot(t.rgb, vec3(0.333)) - 0.45) * 0.7 + (b.a - 0.5) * 0.5;
	if (lag == 10.0) c = mix(vec3(0.050, 0.044, 0.047), c, 0.25);
	else if (lag == 28.0) c = mix(vec3(0.066, 0.060, 0.054), c, 0.35);
	// På avstand skal berget leses som store flater, ikke som korn.
	t.rgb = mix(t.rgb, vec3(0.47), 0.45 * grov);
	c = flate(c, t) * 1.25 * (0.74 + 0.40 * b.a + 0.42 * stor.a);
	c *= mix(vec3(0.90, 0.97, 1.10), vec3(1.12, 1.0, 0.84), stor.g);   // brede drag av kaldere og varmere farge
	c.g -= max(c.g - max(c.r, c.b) * 1.02, 0.0) * 0.62;                // ingen neongrønne bakker
	float ly = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(vec3(ly), c, 0.86) / (1.0 + max(ly - 0.065, 0.0) * 7.5);     // lyse marker dempes, så de ikke lyser mer enn himmelen
	c *= mix(2.1, 1.0, smoothstep(0.0, 0.055, dot(c, vec3(0.3, 0.59, 0.11))));   // svart jord skal ikke bli et hull i bildet
	// Form: kløfter er mørke og kalde, rygger er bleke og varme, og berget har lag på skrå.
	float form = hul + (b.r - 0.5) * 0.35;
	c *= mix(mix(vec3(0.84), vec3(0.50, 0.54, 0.64), smoothstep(8.0, 45.0, z)), vec3(1.0), smoothstep(-0.55, 0.02, form));
	c *= mix(vec3(1.0), vec3(1.42, 1.34, 1.20), smoothstep(0.12, 0.50, form));
	if (lag == 10.0) {
		float band = bolge.x * 0.28 + wp.y * 0.085 + (wp.x * 0.6 + wp.z * 0.8) * 0.018;
		band = abs(fract(band) - 0.5) * 2.0;
		c *= 0.80 + 0.34 * smoothstep(0.34, 0.50, band + (b.b - 0.5) * 0.3);
		// Mose og lyng på hyllene.
		float hylle = smoothstep(0.80, 0.88, g.y + rag) * smoothstep(0.35, 0.55, stor.b);
		c = mix(c, dusk(COLOR.rgb) * vec3(0.95, 1.0, 0.70) * (0.7 + 0.6 * b.r), hylle * 0.75);
	}
	glans = 0.0;
	vec3 n = normalize(mix(NORMAL, fn, 0.85));
	if (detalj > 0.5) {
		vec3 r = textureGrad(relieff, q, dx, dy).rgb;
		float fin = naer(z);
		glans = fin * r.b * (0.2 + 0.9 * wet) + 0.35 * (0.3 + 0.7 * fin) * (1.0 - smoothstep(0.75, 1.1, y));
		n = vipp(n, r, dFdx(VERTEX), dFdy(VERTEX), dFdx(uv / m), dFdy(uv / m), 0.5 * (0.2 + 0.8 * fin));
	}
	// Våt, mørk kant ved sjøen.
	c = mix(c, vec3(0.016, 0.019, 0.020) + c * 0.42, 1.0 - smoothstep(0.65, 0.95, y));
	ALBEDO = c * (1.0 - 0.35 * wet);
	NORMAL = n;
	EMISSION = fyll(ALBEDO, NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz) * mix(1.45, 0.78 + 0.27 * smoothstep(-0.6, 0.2, hul), smoothstep(6.0, 60.0, z));   // nær deg skal du se hvor du går
	FOG = disen;
}
