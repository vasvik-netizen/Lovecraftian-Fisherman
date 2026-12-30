shader_type canvas_item;
// Mørk, malt bakgrunn bak den som snakker. Verden skimtes til høyre.
uniform sampler2D noise : repeat_enable, filter_linear;
void fragment() {
	float n = texture(noise, UV * vec2(0.55, 0.18) + vec2(UV.y * 0.12, 0.0)).r;
	float m = texture(noise, UV * vec2(1.7, 0.5)).r;
	float e = UV.x + (n - 0.5) * 0.26 + (m - 0.5) * 0.06;
	float a = mix(0.93, 0.50, smoothstep(0.30, 0.62, floor(e * 22.0) / 22.0));
	vec3 c = mix(vec3(0.030, 0.034, 0.038), vec3(0.085, 0.080, 0.078), smoothstep(0.35, 0.75, n) * smoothstep(0.62, 0.1, distance(UV, vec2(0.24, 0.38))));
	COLOR = vec4(c, a);
}
