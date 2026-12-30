shader_type spatial;
render_mode specular_disabled, cull_disabled, shadows_disabled;
// Bekker og tjern på land. COLOR.r er 1 i bekken, COLOR.g er hvor bratt den faller. UV.y er meter nedover.
#include "res://shaders/malt.gdshaderinc"
varying vec3 wp;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sol = solflekk(wp);
	disen = dis(CAMERA_POSITION_WORLD, wp - CAMERA_POSITION_WORLD);
}
void fragment() {
	glans = 0.0;
	float bekk = COLOR.r;
	vec2 uv = mix(wp.xz * 0.05 + vec2(TIME * 0.004, 0.0), vec2(UV.x * 0.22, UV.y * 0.045 - TIME * (0.05 + 0.10 * COLOR.g)), bekk);
	vec4 m = texture(malt, uv);
	vec4 m2 = texture(malt, uv * 2.3 + 0.4);
	vec3 opp = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	float fr = 0.10 + 0.80 * pow(1.0 - clamp(dot(opp, VIEW), 0.0, 1.0), 2.2);
	brush = m.r - 0.5;
	// Mørkt, brunt myrvann. Himmelen ligger i flekker på det, skummet i striper der bekken faller.
	float skum = bekk * step(0.84 - 0.24 * COLOR.g, m.r * 0.55 + m2.b * 0.5);
	ALBEDO = mix(vec3(0.016, 0.018, 0.015), vec3(0.20, 0.20, 0.18), skum);
	float dab = 0.45 + 0.45 * step(0.47, m.r) + 0.5 * step(0.68, m2.r);
	EMISSION = fyll(ALBEDO, opp, opp) + dis_farge * fr * dab * (1.0 - skum) * 1.25 * (0.7 + 0.3 * sol);
	NORMAL = opp;
	FOG = disen;
}
