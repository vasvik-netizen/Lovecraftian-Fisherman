shader_type canvas_item;
// Malt portrett: puster svakt, mørkner nederst og om natta, og mister øynene når forstanden svikter.
uniform sampler2D noise : repeat_enable, filter_linear;
uniform vec2 eyes[4];
uniform int eye_n = 0;
uniform float aspect = 0.83;
uniform float t = 0.0;
uniform float bright = 1.0;
uniform float night = 0.0;
uniform float wrong = 0.0;
void fragment() {
	vec2 uv = UV;
	uv.y += sin(t * 1.5) * 0.0022 * (1.0 - UV.y);
	uv.x += wrong * (texture(noise, vec2(UV.y * 1.7, t * 0.9)).r - 0.5) * 0.02;
	vec4 c = texture(TEXTURE, uv);
	if (wrong > 0.0) {
		for (int i = 0; i < eye_n; i++) {
			vec2 q = (uv - eyes[i]) * vec2(aspect, 1.0);
			q.y -= max(q.y, 0.0) * 0.55;
			float n = texture(noise, uv * vec2(3.0, 0.6)).r;
			c.rgb = mix(c.rgb, vec3(0.012, 0.014, 0.018), wrong * smoothstep(0.030 + n * 0.018, 0.016, length(q)));
		}
	}
	float n2 = texture(noise, UV * vec2(0.8, 0.35)).r;
	c.rgb *= mix(1.0, 0.22, smoothstep(0.72, 1.02, UV.y + (n2 - 0.5) * 0.12));
	c.rgb = mix(c.rgb, c.rgb * vec3(0.72, 0.84, 0.95), night * 0.7);
	// Ting som stikker ut av bildet, tones ut i stedet for å bli kuttet.
	float kant = smoothstep(0.0, 0.07, UV.x) * smoothstep(0.0, 0.07, 1.0 - UV.x);
	COLOR = vec4(c.rgb * bright, c.a * kant * COLOR.a);
}
