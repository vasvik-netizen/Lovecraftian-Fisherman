shader_type spatial;
render_mode specular_disabled, cull_back;
#include "res://shaders/malt.gdshaderinc"
uniform vec3 tint : source_color = vec3(1.0);
uniform float tint_amt = 0.0;
uniform float fine = 1.0;      // større tall gir mindre strøk (hoder)
uniform float wear = 1.0;      // slitasje, rust og renn
uniform float wet = 0.0;
uniform float gait = 0.0;      // folk som går: fase og skrittlengde, se Routines
uniform float stride = 0.0;
uniform float flagre = 0.0;    // klær på snor: vindstyrken, 0 på alt annet
uniform float vt = 0.0;
uniform float lift = 1.0;      // under 1 løfter mørke flater (inne, der bakt skygge ellers gjør alt svart)
varying flat int lag;   // materialet, fra alfa i hjørnefargen (tools/teksturer/merk.py). 31 = umerket
varying vec3 lp;
varying vec3 ln;
void vertex() {
	lp = VERTEX;
	lag = int(COLOR.a * 255.0 + 0.5) / 8;
	ln = NORMAL;
	if (stride > 0.0 && VERTEX.y < 0.82) {
		float s = sin(gait + (VERTEX.x > 0.0 ? 3.1416 : 0.0)) * smoothstep(0.0, 0.04, abs(VERTEX.x));
		VERTEX.z += s * stride * (0.82 - VERTEX.y);
	}
	if (flagre > 0.0) {
		// Alt under snora henger fritt: fritt nederst, fast øverst.
		float lost = lag == 14 ? max(1.86 - VERTEX.y, 0.0) : 0.0;
		float ph = VERTEX.x * 2.6 + vt * (3.0 + 2.5 * flagre);
		VERTEX.z += lost * flagre * (0.42 + 0.26 * sin(ph) + 0.10 * sin(ph * 2.7 + 1.0));
		VERTEX.y += lost * lost * flagre * 0.22;
	}
	vec3 verden = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sol = solflekk(verden);
	disen = dis(CAMERA_POSITION_WORLD, verden - CAMERA_POSITION_WORLD);
}
void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(lift));
	vec2 uv = plane_uv(lp, normalize(ln));
	float l = dot(c, vec3(0.3, 0.6, 0.1));
	c = mix(c, tint * (0.15 + l * 3.0), tint_amt);
	c = dusk(c) * 1.45;
	vec4 b = texture(malt, uv.yx * 0.083 * fine + 0.37);
	glans = 0.0;
	if (lag < 30) {
		vec4 t = texture(flater, vec3(UV, float(lag)));
		if (lag == 14) {   // seilduk: rolige bretter, ikke kamuflasje
			t = vec4(mix(vec3(0.45), vec3(dot(t.rgb, vec3(0.333))), 0.45), t.a * 0.16);
			c *= 0.60;
		}
		brush = (dot(t.rgb, vec3(0.333)) - 0.45) * 1.1 + (b.a - 0.5) * 0.5;
		float ro = 1.0 - 0.65 * smoothstep(0.08, 0.30, dot(c, vec3(0.3, 0.59, 0.11)));   // lyse flater er roligere, også i lyset
		brush *= ro;
		c = flate(c, t) * (1.0 + 0.34 * (b.a - 0.5));
		float lv = dot(c, vec3(0.3, 0.59, 0.11));
		c = mix(vec3(lv), c, 1.0 - 0.28 * smoothstep(0.12, 0.35, lv)) / (1.0 + max(lv - 0.16, 0.0) * 1.9);   // skittenhvit, ikke smørgul
		if (detalj > 0.5) {
			vec3 r = texture(relieff, vec3(UV, float(lag))).rgb;
			float fin = naer(-VERTEX.z);
			glans = fin * r.b * (0.45 + 0.9 * wet);
			NORMAL = vipp(NORMAL, r, dFdx(VERTEX), dFdy(VERTEX), dFdx(UV), dFdy(UV), 0.7 * ro * (0.25 + 0.75 * fin));
		}
		ALBEDO = c * (1.0 - 0.35 * wet);
	} else {
		vec4 a = texture(malt, uv * 0.31 * fine);
		float side = 1.0 - smoothstep(0.55, 0.75, abs(ln.y));
		brush = (a.r + b.a - 1.0);
		// Strøkene er flate toner, ikke støy. Lyse flater får mindre kontrast, ellers ser de ut som kamuflasje.
		float lum = dot(c, vec3(0.3, 0.6, 0.1));
		float soft = 1.0 - 0.66 * smoothstep(0.05, 0.24, lum);
		c *= 1.0 + soft * (-0.26 + 0.30 * step(0.42, a.r) + 0.26 * step(0.66, a.r)) + 0.42 * (b.a - 0.5);
		// Maling som har flasset: bart, grått tre under.
		float chip = smoothstep(0.90, 0.94, a.a * 0.55 + b.r * 0.66) * wear;
		c = mix(c, vec3(0.075, 0.060, 0.050) * (0.6 + 0.9 * a.b), chip * 0.7);
		// Rust og sot renner nedover veggene.
		float run = smoothstep(0.40, 0.75, a.g * (0.35 + 1.0 * b.a)) * side * wear;
		c = mix(c, mix(c * 0.45, vec3(0.17, 0.056, 0.022), step(0.52, b.a)), run * 0.6);
		ALBEDO = c * (1.0 - 0.35 * wet);
	}
	EMISSION = fyll(ALBEDO, NORMAL, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	FOG = disen;
}
