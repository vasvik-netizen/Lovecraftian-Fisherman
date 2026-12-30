// Felles malerstil: penselstrøk, lys i trinn med oppflisset kant, varm lysside og kald skygge.
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
varying float brush;   // strøkverdien i punktet, -1 til 1, brukes av lyset

// Flat koordinat på ei flate uansett hvilken vei den står. y er alltid opp på vegger, så renn går nedover.
vec2 plane_uv(vec3 p, vec3 n) {
	if (abs(n.y) > 0.72) return p.xz;
	vec2 h = normalize(vec2(-n.z, n.x) + vec2(1e-5, 0.0));
	return vec2(dot(p.xz, h), -p.y);
}
// Mørk fargekurve: løfter kontrasten, trekker skyggene mot blåsvart og lyset mot oker.
vec3 dusk(vec3 c) {
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	float k = l * (0.62 + 0.75 * l);
	vec3 h = c / max(l, 0.004);
	h = mix(vec3(1.0), h, 0.86);
	return h * k * mix(vec3(0.86, 0.96, 1.16), vec3(1.10, 1.0, 0.86), smoothstep(0.0, 0.22, k));
}
float steps(float x) {
	return 0.40 * smoothstep(0.02, 0.07, x) + 0.34 * smoothstep(0.34, 0.40, x) + 0.26 * smoothstep(0.70, 0.76, x);
}
void light() {
	float nl = dot(NORMAL, LIGHT);
	float k = steps(nl + brush * 0.20) * step(-0.12, nl);
	DIFFUSE_LIGHT += k * ATTENUATION * LIGHT_COLOR * 0.3183;
}
