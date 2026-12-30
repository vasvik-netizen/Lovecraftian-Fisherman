shader_type spatial;
render_mode specular_disabled, cull_back;
#include "res://shaders/malt.gdshaderinc"
// Folk: malt tekstur bakt av tools/folk/spill.py. Skygge i folder, slitte kanter og strøk ligger i teksturen.
uniform sampler2D farge : source_color, repeat_disable, filter_linear_mipmap;
uniform sampler2D form : repeat_disable, filter_linear_mipmap;   // helling og blankhet, bare på Middels og Høy
uniform vec3 tint : source_color = vec3(1.0);
uniform float tint_amt = 0.0;
uniform float wet = 0.0;
uniform float blink = 0.0;     // 1 = øynene er lukket. Øynene har alfa 0 i hjørnefargen, og fargen der er øyelokket.
void vertex() {
	vec3 verden = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sol = solflekk(verden);
	disen = dis(CAMERA_POSITION_WORLD, verden - CAMERA_POSITION_WORLD);
}
void fragment() {
	vec3 c = texture(farge, UV).rgb;
	float l = dot(c, vec3(0.3, 0.6, 0.1));
	c = mix(c, tint * (0.15 + l * 3.0), tint_amt * step(0.9, COLOR.a));   // hode og hender (alfa 0,7) beholder fargen
	c = mix(c, COLOR.rgb, blink * step(COLOR.a, 0.35));
	c = dusk(pow(c, vec3(1.12))) * 0.60;
	vec4 b = texture(malt, UV * 2.7);
	brush = (b.a - 0.5) * 0.9 + (b.r - 0.5) * 0.5;
	glans = 0.0;
	if (detalj > 0.5) {
		vec3 r = texture(form, UV).rgb;
		glans = naer(-VERTEX.z) * (r.b * 0.9 + 0.35 * wet);
		NORMAL = vipp(NORMAL, r, dFdx(VERTEX), dFdy(VERTEX), dFdx(UV), dFdy(UV), 1.0);
	}
	// Kanten mot bakgrunnen løftes litt, så folk løsner fra mørket.
	float k = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = c * (1.0 + 0.55 * k * k * k) * (1.0 - 0.35 * wet);
	EMISSION = fyll(ALBEDO, NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	FOG = disen;
}
