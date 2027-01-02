// Lufta over alt ute: farget lys i skyggene, skygger av skyene og dis i lag. SkyRig setter tallene.
// Regnes i hjørnene, så det koster nesten ingenting også på Lav. Inne er alt 0 unntatt vanlig dis.
global uniform sampler2D skyer : repeat_enable, filter_linear_mipmap;
global uniform vec4 skyskygge;    // drift x og z, styrke, terskel
global uniform vec3 skygge_topp;  // himmellyset som fyller skyggene ovenfra
global uniform vec3 skygge_bunn;  // gjenskinnet fra bakken og sjøen
global uniform vec3 dis_farge;    // disen bort fra lyset
global uniform vec3 dis_sol;      // disen mot sola eller månen
global uniform vec3 dis_retning;
global uniform vec4 dis_tetthet;  // tetthet, tetthet i laget nede ved sjøen, høyden på laget, hvor mye mørkere disen er oppover

// Hvor mye sol som slipper gjennom skyene over punktet.
float solflekk(vec3 p) {
	if (skyskygge.z < 0.01) return 1.0;
	float n = textureLod(skyer, p.xz * 0.0021 + skyskygge.xy, 2.0).r;
	return 1.0 - skyskygge.z * smoothstep(skyskygge.w, skyskygge.w + 0.16, n);
}
// Farge og mengde dis mellom kameraet og punktet. d går fra kameraet til punktet.
vec4 dis(vec3 cam, vec3 d) {
	float l = length(d);
	float a = l * dis_tetthet.x;
	if (dis_tetthet.y > 0.0) {
		// Laget nede er tettest ved sjøen, så fjellfoten blekner og toppen står klar.
		float h = dis_tetthet.z;
		float y0 = clamp(cam.y, 0.0, 200.0);
		float y1 = clamp(cam.y + d.y, 0.0, 200.0);
		float dy = (y1 - y0) / h;
		float m = abs(dy) < 0.01 ? exp(-y0 / h) : (exp(-y0 / h) - exp(-y1 / h)) / dy;
		a += max(l - 14.0, 0.0) * dis_tetthet.y * m;
	}
	float s = max(dot(d / max(l, 0.01), dis_retning), 0.0);
	// Under mørke skyer og om natta er lufta mørkere høyt oppe. Ellers lyser fjellene mot himmelen.
	float opp = 1.0 - dis_tetthet.w * smoothstep(0.01, 0.20, d.y / max(l, 0.01));
	return vec4(mix(dis_farge, dis_sol, s * s * s) * opp, 1.0 - exp(-a));
}
