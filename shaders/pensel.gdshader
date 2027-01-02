shader_type canvas_item;
// Penselfilter over hele 3D-bildet (Kuwahara): glatter innenfor hver flate, men holder kantene skarpe.
// Bare for kvalitet Middels og Høy. Ligger under menyene, så tekst aldri blir berørt.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform int radius = 2;
uniform vec4 straale = vec4(0.0);      // solas eller månens sted på skjermen, styrke, hvor lyst det må være for å gi stråler
uniform vec3 straalefarge : source_color = vec3(1.0, 0.8, 0.6);
void fragment() {
	vec2 px = SCREEN_PIXEL_SIZE;
	vec3 best = vec3(0.0);
	float low = 1e9;
	for (int q = 0; q < 4; q++) {
		vec2 s = vec2((q & 1) == 0 ? -1.0 : 1.0, q < 2 ? -1.0 : 1.0);
		vec3 m = vec3(0.0);
		vec3 v = vec3(0.0);
		for (int y = 0; y <= radius; y++) {
			for (int x = 0; x <= radius; x++) {
				vec3 c = textureLod(screen, SCREEN_UV + vec2(float(x), float(y)) * s * px, 0.0).rgb;
				m += c;
				v += c * c;
			}
		}
		float n = float((radius + 1) * (radius + 1));
		m /= n;
		v = abs(v / n - m * m);
		float e = v.r + v.g + v.b;
		if (e < low) { low = e; best = m; }
	}
	vec3 c = mix(best, texture(screen, SCREEN_UV).rgb, 0.40);
	// Delt toning: blåsvarte skygger, okergule lys.
	float l = dot(c, vec3(0.3, 0.59, 0.11));
	c *= mix(vec3(0.95, 0.985, 1.04), vec3(1.05, 1.0, 0.92), smoothstep(0.05, 0.6, l));
	// Lysstråler: det lyse rundt sola trekkes utover, og skyer, master og fjell kaster mørke striper i det.
	if (straale.z > 0.01) {
		vec2 mot = straale.xy - SCREEN_UV;
		float form = SCREEN_PIXEL_SIZE.y / SCREEN_PIXEL_SIZE.x;
		float naer = 1.0 - smoothstep(0.15, 1.15, length(mot * vec2(form, 1.0)));
		if (naer > 0.0) {
			vec2 steg = mot * 0.85 / 12.0;
			vec2 p = SCREEN_UV + steg * (0.5 + 0.5 * fract(sin(dot(FRAGCOORD.xy, vec2(12.99, 78.23))) * 4375.5));
			float sum = 0.0;
			float vekt = 1.0;
			for (int i = 0; i < 12; i++) {
				vec3 q = textureLod(screen, clamp(p, vec2(0.001), vec2(0.999)), 0.0).rgb;
				sum += smoothstep(straale.w, straale.w + 0.35, dot(q, vec3(0.3, 0.59, 0.11))) * vekt;
				vekt *= 0.93;
				p += steg;
			}
			c += straalefarge * sum / 8.3 * straale.z * naer * (1.0 - 0.6 * l);
		}
	}
	// Kontrasten ligger i mellomtonene. Det mørkeste løftes til blåsvart, så det aldri blir et hull.
	c = mix(c, c * c * (3.0 - 2.0 * c), 0.10);
	c += vec3(0.022, 0.028, 0.035) * (1.0 - smoothstep(0.0, 0.16, l));
	COLOR = vec4(c, 1.0);
}
