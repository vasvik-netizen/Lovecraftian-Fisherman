shader_type canvas_item;
// Penselfilter over hele 3D-bildet (Kuwahara): glatter innenfor hver flate, men holder kantene skarpe.
// Bare for kvalitet Middels og Høy. Ligger under menyene, så tekst aldri blir berørt.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform int radius = 2;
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
	c *= mix(vec3(0.90, 0.98, 1.10), vec3(1.05, 1.0, 0.92), smoothstep(0.05, 0.6, l));
	COLOR = vec4(mix(c, c * c * (3.0 - 2.0 * c), 0.22), 1.0);
}
