shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Ringer der dråpene treffer sjø og bakke. Bølgene er de samme som i ocean.gdshader.
uniform sampler2D hmap : filter_linear, repeat_disable;
uniform vec4 w0; uniform vec4 w1; uniform vec4 w2; uniform vec4 w3;
uniform float t = 0.0;
uniform float wt = 0.0;
uniform float amp = 0.4;
uniform float amount = 0.0;
uniform vec3 col : source_color = vec3(0.6);
const float BOX = 34.0;
varying float age;
varying float fade;
float wave(vec4 w, vec2 p) { return w.w * sin(dot(w.xy, p) + w.z * wt); }
float hash(float x) { return fract(sin(x * 91.7) * 4373.3); }
void vertex() {
	float ph = t * 2.4 + COLOR.g * 7.0;
	age = fract(ph);
	float n = mod(floor(ph), 64.0);
	vec2 cam = CAMERA_POSITION_WORLD.xz;
	vec2 p = mod(VERTEX.xz * BOX + vec2(hash(n + COLOR.r), hash(n * 1.7 + COLOR.g)) * BOX - cam, BOX) - BOX * 0.5;
	fade = 1.0 - smoothstep(9.0, 17.0, length(p));
	p += cam;
	float g = textureLod(hmap, p / 3200.0 + 0.5, 0.0).r;
	float att = clamp(-g / 10.0, 0.12, 1.0) * amp;
	float y = max(g, (wave(w0, p) + wave(w1, p) + wave(w2, p) + wave(w3, p)) * att);
	float s = (0.05 + age * 0.26) * step(COLOR.r, amount);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p.x + UV.x * s, y + 0.05, p.y + UV.y * s, 1.0);
}
void fragment() {
	float r = length(UV);
	ALBEDO = col;
	ALPHA = smoothstep(0.55, 0.85, r) * (1.0 - smoothstep(0.85, 1.0, r)) * (1.0 - age) * fade * 0.6;
}
