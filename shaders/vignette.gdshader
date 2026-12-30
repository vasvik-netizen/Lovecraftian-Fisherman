shader_type canvas_item;
uniform sampler2D noise : repeat_enable;
uniform float mad = 0.0;
uniform float t = 0.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p * vec2(0.86, 0.94));
	float n = texture(noise, UV * vec2(1.7, 1.0) + vec2(t * 0.008, t * 0.013)).g;
	float v = smoothstep(0.62, 1.45, r) * 0.50;
	float ooze = smoothstep(1.30 - mad * 0.62, 1.5, r + n * 0.42 * mad) * mad;
	COLOR = vec4(mix(vec3(0.010, 0.006, 0.010), vec3(0.015, 0.05, 0.035), mad), clamp(v + ooze, 0.0, 0.96));
}
