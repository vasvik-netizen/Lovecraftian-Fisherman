shader_type spatial;
render_mode specular_disabled, cull_disabled;
// Dyr og folk på avstand. Alle av samme slag tegnes i ett kall, og beina, vingene og hodet beveges her.
// INSTANCE_CUSTOM: fase, hvor mye den rører seg, holdning (0-1, se under), fargevariant.
#include "res://shaders/malt.gdshaderinc"
uniform int kind = 0;          // 1 firbeint, 2 fugl, 3 nise og hval, 4 folk, 5 sel
uniform float leg_h = 0.36;    // alt under dette er bein
uniform float body_w = 0.075;  // fugl: der vingen begynner
uniform float head_z = -0.4;   // alt foran dette er hode
uniform float head_y = 0.6;
uniform float wet = 0.0;
varying vec3 lp;
varying vec3 ln;
varying float who;
varying float up;
void vertex() {
	lp = VERTEX;
	ln = NORMAL;
	up = VERTEX.y;
	float ph = INSTANCE_CUSTOM.x;
	float act = INSTANCE_CUSTOM.y;
	float pose = INSTANCE_CUSTOM.z;
	who = INSTANCE_CUSTOM.w;
	vec3 v = VERTEX;
	if (kind == 1 || kind == 5) {
		if (kind == 1 && v.y < leg_h && v.z > head_z) {
			float s = ph + (v.z > 0.0 ? 3.1416 : 0.0) + (v.x > 0.0 ? 3.1416 : 0.0);
			v.z += sin(s) * act * (leg_h - v.y) * 0.75;
			v.y += max(0.0, cos(s)) * act * (leg_h - v.y) * 0.25;
		}
		// holdning: hodet bøyes ned mot bakken (positivt) eller løftes (negativt)
		float w = smoothstep(head_z + 0.10, head_z - 0.06, v.z);
		float a = pose * w;
		vec2 q = vec2(v.z - head_z, v.y - head_y);
		q = vec2(q.x * cos(a) - q.y * sin(a), q.y * cos(a) + q.x * sin(a));
		v.z = mix(v.z, head_z + q.x, w);
		v.y = mix(v.y, head_y + q.y, w);
	} else if (kind == 2) {
		// holdning 1 = vingene lagt inntil kroppen
		float w = max(abs(v.x) - body_w * 0.6, 0.0);
		float sx = sign(v.x);
		float a = (sin(ph) * 0.75 + 0.12) * act + 0.10 * (1.0 - act);
		float b = a + sin(ph - 0.9) * 0.5 * act * smoothstep(0.1, 0.5, w);
		vec3 fly = vec3(sx * (body_w * 0.6 + w * cos(b)), v.y + w * sin(b), v.z);
		vec3 sit = vec3(sx * (body_w * 0.75 + w * 0.07), v.y - w * 0.05, v.z + w * 0.50);
		if (w > 0.0) v = mix(fly, sit, pose);
		else if (v.y < -body_w * 1.05) v.y = mix(-body_w * 0.9, v.y, pose);   // beina trekkes opp i lufta
	} else if (kind == 3) {
		v.y += sin(ph + v.z * 1.4 / (1.0 + head_y)) * act * smoothstep(-0.2, 1.2, v.z / (1.0 + head_y)) * 0.25 * (1.0 + head_y);
	} else if (kind == 4) {
		if (v.y < 0.85 && abs(v.x) < 0.19) v.z += sin(ph + (v.x > 0.0 ? 3.1416 : 0.0)) * act * (0.85 - v.y) * 0.62;
		// holdning 1 = armene bærer noe og henger stille
		else if (abs(v.x) > 0.19 && v.y < 1.36) v.z += sin(ph + (v.x > 0.0 ? 0.0 : 3.1416)) * act * (1.36 - v.y) * 0.55 * (1.0 - pose);
		v.y += abs(cos(ph)) * act * 0.035;
	}
	VERTEX = v;
	vec3 verden = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sol = solflekk(verden);
	disen = dis(CAMERA_POSITION_WORLD, verden - CAMERA_POSITION_WORLD);
}
void fragment() {
	vec3 c = COLOR.rgb;
	vec4 a = texture(malt, plane_uv(lp, normalize(ln)) * 0.9 + who);
	brush = a.r + a.a - 1.0;
	glans = 0.0;
	if (kind == 4 && up > 0.75 && up < 1.46 && c.r < 0.10) c = mix(c, vec3(0.09, 0.035, 0.028), step(0.6, who) * 0.8);
	c = dusk(c) * 1.45 * (0.78 + 0.44 * who);
	c *= 0.80 + 0.28 * step(0.42, a.r) + 0.20 * step(0.66, a.r);
	if (kind == 3 || kind == 5) {
		// Vått skinn: lysere rygg og blank kant, ellers forsvinner de i sjøen.
		c = c * 2.0 + vec3(0.012, 0.015, 0.018) + vec3(0.10, 0.13, 0.15) * pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0) * step(0.35, a.r);
	}
	ALBEDO = min(c, vec3(0.40, 0.39, 0.365)) * (1.0 - 0.3 * wet);
	EMISSION = fyll(ALBEDO, NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	FOG = disen;
}
