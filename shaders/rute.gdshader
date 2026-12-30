shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// Regn på frontrutene i styrhuset: dråper som samler seg og renner. Tegnes bare når det regner og du står inne.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float t = 0.0;
uniform float amount = 0.0;
uniform vec3 col : source_color = vec3(0.6, 0.7, 0.75);
void fragment() {
	vec2 p = UV * vec2(46.0, 24.0);
	vec2 c = floor(p);
	float r = fract(sin(dot(c, vec2(12.98, 78.23))) * 43758.5);
	vec2 o = fract(p) - vec2(0.3 + 0.4 * r, 0.35 + 0.3 * fract(r * 7.0));
	float life = fract(r * 11.0 + t * (0.10 + 0.25 * fract(r * 3.0)));
	float drop = smoothstep(0.22, 0.10, length(o * vec2(1.0, 0.75))) * step(1.0 - amount * 0.6, fract(r * 5.0 + floor(r * 11.0 + t * 0.2) * 0.37)) * (1.0 - life);
	// Renner nedover i smale spor.
	float lane = floor(UV.x * 26.0);
	float q = fract(sin(lane * 91.7) * 4375.5);
	float x = abs(fract(UV.x * 26.0) - 0.5 + 0.25 * sin(UV.y * 9.0 + q * 20.0));
	float head = fract(q + t * (0.12 + 0.3 * q));
	float run = smoothstep(0.10, 0.02, x) * smoothstep(head - 0.35, head, UV.y) * step(UV.y, head) * step(1.0 - amount * 0.7, q);
	float edge = smoothstep(0.02, -0.12, o.y) * 0.5 + 0.5;
	ALBEDO = col * (0.5 + 0.9 * edge);
	ALPHA = clamp(drop * 0.38 + run * 0.20, 0.0, 0.6);
}
