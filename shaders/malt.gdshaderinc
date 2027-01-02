// Felles malerstil: penselstrøk, lys i trinn med oppflisset kant, varm lysside og kald skygge.
#include "res://shaders/luft.gdshaderinc"
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
varying float brush;   // strøkverdien i punktet, -1 til 1, brukes av lyset
varying float sol;     // skyskyggen i punktet
varying vec4 disen;    // farge og mengde dis
varying float glans;   // blankt metall, vått skinn og våt stein. 0 er helt matt
// Teksturlagene fra tools/teksturer: ett lag per materiale. Models bytter til de store på Middels og Høy.
global uniform sampler2DArray flater : repeat_enable, filter_linear_mipmap_anisotropic;
global uniform sampler2DArray relieff : repeat_enable, filter_linear_mipmap;
global uniform float detalj;   // 0 på Lav: ingen relieff, så Raspberry Pi slipper ett oppslag

// Fargen til ei flate: t.rgb er lys/mørk rundt 0,5, eller en egen farge (rust, mose, bart tre) der t.a er 1.
vec3 flate(vec3 c, vec4 t) {
	vec3 o = t.rgb * t.rgb * (0.50 + 0.40 * t.rgb);
	o = mix(vec3(dot(o, vec3(0.3, 0.59, 0.11))), o, 0.78);
	// Svarte flekker på lyse flater ser ut som kamuflasje. Der blir flekkene svakere og nærmere grunnfargen.
	float lys = smoothstep(0.08, 0.30, dot(c, vec3(0.3, 0.59, 0.11)));
	o = mix(o, c * 0.42 + o * 0.35, lys * 0.8);
	return mix(c * pow(t.rgb * 2.0, vec3(mix(1.22, 0.90, lys))), o, t.a * mix(0.92, 0.55, lys));
}
// Vipper normalen etter relieffet. Retningene finnes fra naboene på skjermen, så modellene trenger ikke tangenter.
vec3 vipp(vec3 n, vec3 r, vec3 dp1, vec3 dp2, vec2 du1, vec2 du2, float k) {
	vec3 a = cross(dp2, n);
	vec3 b = cross(n, dp1);
	vec3 tu = a * du1.x + b * du2.x;
	vec3 tv = a * du1.y + b * du2.y;
	float m = sign(dot(cross(dp1, dp2), n)) * inversesqrt(max(max(dot(tu, tu), dot(tv, tv)), 1e-14));
	vec2 q = (r.xy * 2.0 - 1.0) * k * m;
	return normalize(n + tu * q.x - tv * q.y);
}

// Flat koordinat på ei flate uansett hvilken vei den står. y er alltid opp på vegger, så renn går nedover.
vec2 plane_uv(vec3 p, vec3 n) {
	if (abs(n.y) > 0.72) return p.xz;
	vec2 h = normalize(vec2(-n.z, n.x) + vec2(1e-5, 0.0));
	return vec2(dot(p.xz, h), -p.y);
}
// Mørk fargekurve: løfter kontrasten, trekker skyggene mot blåsvart og lyset mot oker.
vec3 dusk(vec3 c) {
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	float k = l * (0.80 + 0.60 * l) + 0.0055 * smoothstep(0.0, 0.01, l);   // foten løftes, så det mørkeste fortsatt har farge
	vec3 h = c / max(l, 0.004);
	h = mix(vec3(1.0), h, 0.86);
	// Grønt og blått holdes i flaskegrønt og skifer. Smaragd hører ikke hjemme her.
	float kaldt = max(h.g - h.r, h.b - h.r);
	h = mix(h, vec3(1.0), 0.45 * smoothstep(0.25, 0.95, kaldt));
	return h * k * mix(vec3(0.86, 0.96, 1.16), vec3(1.10, 1.0, 0.86), smoothstep(0.0, 0.22, k));
}
float steps(float x) {
	return 0.40 * smoothstep(-0.02, 0.12, x) + 0.34 * smoothstep(0.30, 0.44, x) + 0.26 * smoothstep(0.64, 0.80, x);
}
// Farget lys i skyggene: kaldt fra himmelen, varmere nedenfra. n og opp i kameraets rom.
vec3 fyll(vec3 c, vec3 n, vec3 opp) {
	return c * mix(skygge_bunn, skygge_topp, 0.5 + 0.5 * dot(n, opp));
}
// Hvor mye av det fine (relieff, blanke korn) som er igjen på avstand. Uten dette glitrer og flimrer det.
float naer(float z) { return 1.0 - smoothstep(9.0, 42.0, z); }
void light() {
	float nl = dot(NORMAL, LIGHT);
	float k = steps(nl + brush * 0.20) * step(-0.12, nl);
	float a = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? sol : 1.0);
	// Lykter ute brenner ikke ut bakken rett under seg.
	if (!LIGHT_IS_DIRECTIONAL && skygge_topp.z > 0.0) a /= 1.0 + 0.09 * a * max(LIGHT_COLOR.r, LIGHT_COLOR.b);
	DIFFUSE_LIGHT += k * a * LIGHT_COLOR * 0.3183;
	if (glans > 0.02) {
		float h = max(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0);
		SPECULAR_LIGHT += smoothstep(0.35, 0.60, pow(h, 26.0)) * max(glans - 0.12, 0.0) * 0.045 * step(0.0, nl) * a * LIGHT_COLOR;
	}
}
