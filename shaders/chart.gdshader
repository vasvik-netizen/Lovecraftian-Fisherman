shader_type canvas_item;
// Signes kart: strek og skygge kommer fram der du har seilt.
uniform sampler2D hmap : filter_linear;
uniform sampler2D seen : filter_linear;
uniform sampler2D noise : repeat_enable, filter_linear;
uniform vec4 view = vec4(0.0, 0.0, 1.0, 1.0);
float line(float h, float lvl, float w) {
	float f = max(fwidth(h), 0.0001);
	return 1.0 - smoothstep(w * 0.5, w, abs(h - lvl) / f);
}
void fragment() {
	vec2 uv = view.xy + UV * view.zw;
	float n = texture(noise, UV * vec2(2.2, 2.2)).r;
	float n2 = texture(noise, UV * 9.0).r;
	vec3 paper = mix(vec3(0.74, 0.67, 0.52), vec3(0.86, 0.81, 0.67), n) * (0.93 + 0.12 * n2);
	float ed = min(min(UV.x, 1.0 - UV.x), min(UV.y, 1.0 - UV.y));
	paper *= mix(0.62, 1.0, smoothstep(0.0, 0.07, ed + (n - 0.5) * 0.05));
	vec2 wob = (vec2(n2, n) - 0.5) * 0.0025;
	float h = texture(hmap, uv + wob).r;
	float k = smoothstep(0.25, 0.7, texture(seen, uv).r + (n2 - 0.5) * 0.4);
	vec3 ink = vec3(0.13, 0.12, 0.17);
	float land = smoothstep(-0.2, 0.2, h);
	float hatch = step(0.62, fract((UV.x + UV.y) * 140.0 + n2 * 0.6)) * smoothstep(8.0, 45.0, h) * 0.35;
	vec3 c = mix(paper, paper * vec3(0.86, 0.80, 0.66), land * 0.8 * k);
	c = mix(c, paper * vec3(0.72, 0.80, 0.80), (1.0 - land) * (1.0 - smoothstep(-24.0, 0.0, -abs(h) )) * 0.0);
	c = mix(c, paper * vec3(0.76, 0.85, 0.84), (1.0 - land) * smoothstep(-26.0, -2.0, h) * 0.75 * k);
	c = mix(c, paper * vec3(0.62, 0.64, 0.68), (1.0 - land) * smoothstep(-90.0, -190.0, h) * 0.75 * k);
	float l = line(h, 0.0, 2.6);
	l = max(l, (line(h, -8.0, 1.3) + line(h, -25.0, 1.3) + line(h, -60.0, 1.3) + line(h, -120.0, 1.5)) * 0.5 * (1.0 - land) * step(0.35, n2));
	l = max(l, hatch * land);
	c = mix(c, ink, clamp(l, 0.0, 1.0) * k * 0.88);
	COLOR = vec4(c, 1.0);
}
