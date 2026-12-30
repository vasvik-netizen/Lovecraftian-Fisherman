shader_type spatial;
render_mode specular_disabled, cull_back;
// Fiskestanga i hendene. Den bøyer seg etter hvor hardt fisken drar. BoatDetail.tip() regner ut det samme.
#include "res://shaders/malt.gdshaderinc"
uniform float bend = 0.0;
uniform float sway = 0.0;
varying vec3 lp;
varying vec3 ln;
void vertex() {
	lp = VERTEX;
	ln = NORMAL;
	float k = max(0.0, -VERTEX.z - 0.35);
	VERTEX.y -= bend * k * k;
	VERTEX.x += sway * k * k;
	VERTEX.z += bend * bend * k * k * k * 0.35;
	vec3 verden = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sol = solflekk(verden);
	disen = dis(CAMERA_POSITION_WORLD, verden - CAMERA_POSITION_WORLD);
}
void fragment() {
	vec4 a = texture(malt, plane_uv(lp, normalize(ln)) * 1.7);
	brush = a.r + a.a - 1.0;
	glans = 0.0;
	ALBEDO = dusk(COLOR.rgb) * 1.5 * (0.85 + 0.3 * step(0.5, a.r));
	EMISSION = fyll(ALBEDO, NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	FOG = disen;
}
