shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Kjølvann. UV.x er -1 til 1 på tvers, UV.y er alder i sekunder. UV2.x = 1 er baugbølga langs skroget.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
uniform float light = 0.8;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float n = texture(noise, wp.xz * 0.11).r;
	float s = texture(malt, wp.xz * 0.11 + n * 0.12).b;
	float s2 = texture(malt, wp.zx * 0.045 + n * 0.08).r;
	float e = abs(UV.x);
	float ung = exp(-UV.y * 0.75);
	// To armer som brer seg ut, og urolig vann i midten som legger seg.
	float ytre = e + (s - 0.5) * 0.10;
	float arms = smoothstep(0.66, 0.82, ytre) * (1.0 - smoothstep(0.90, 0.98, ytre)) * (0.35 + 0.65 * ung);
	float core = (1.0 - smoothstep(0.10, 0.62, e + (s2 - 0.5) * 0.25)) * ung;
	float baug = (1.0 - smoothstep(0.25, 0.95, UV.x + (s - 0.5) * 0.7)) * smoothstep(0.0, 0.10, UV.y) * (1.0 - smoothstep(0.55, 1.0, UV.y));
	float k = mix(arms * 0.72 + core, baug * 1.1, UV2.x) * COLOR.a;
	float strok = s * 0.55 + s2 * 0.45;
	ALBEDO = vec3(0.74, 0.80, 0.78) * light * (0.78 + 0.30 * step(0.5, s));
	ALPHA = clamp(smoothstep(0.78 - k * 0.72, 0.90 - k * 0.55, strok + 0.10) * smoothstep(0.02, 0.22, k) * 0.9, 0.0, 0.86);
}
