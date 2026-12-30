shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Skoddebanker som driver lavt over sjøen. Få, store flater langt unna, så det er billig.
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform vec2 drift = vec2(0.0);
uniform vec3 col : source_color = vec3(0.6);
uniform float amount = 0.0;
uniform float t = 0.0;
const float BOX = 760.0;
varying float fade;
varying float id;
void vertex() {
	vec3 cam = CAMERA_POSITION_WORLD;
	vec2 p = mod(VERTEX.xz * BOX + drift - cam.xz, BOX) - BOX * 0.5;
	float dist = length(p);
	vec2 to = p / max(dist, 0.01);
	id = COLOR.r;
	fade = smoothstep(45.0, 120.0, dist) * (1.0 - smoothstep(300.0, 380.0, dist));
	float wd = 90.0 + 90.0 * COLOR.g;
	float hg = 9.0 + 15.0 * COLOR.r;
	vec3 w = vec3(cam.x + p.x - to.y * UV.x * wd, -1.0 + (UV.y * 0.5 + 0.5) * hg, cam.z + p.y + to.x * UV.x * wd);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() {
	float h = UV.y * 0.5 + 0.5;
	float n = texture(clouds, vec2(UV.x * 0.22 + id * 5.0 + t * 0.0015, h * 0.10 + id)).r;
	float e = 1.0 - UV.x * UV.x;
	ALBEDO = col;
	ALPHA = smoothstep(0.15, 0.95, n * e + (1.0 - h) * 0.35 * e) * (1.0 - h) * (1.0 - h) * smoothstep(0.0, 0.12, h) * fade * amount;
}
