shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Regnbue i dempede farger. UV.y går tvers over buen, UV.x langs den.
uniform float power = 0.0;
void fragment() {
	float y = UV.y;
	vec3 c = mix(vec3(0.30, 0.24, 0.42), vec3(0.22, 0.38, 0.44), smoothstep(0.05, 0.3, y));
	c = mix(c, vec3(0.34, 0.42, 0.24), smoothstep(0.3, 0.5, y));
	c = mix(c, vec3(0.55, 0.45, 0.20), smoothstep(0.5, 0.72, y));
	c = mix(c, vec3(0.55, 0.24, 0.16), smoothstep(0.72, 0.95, y));
	float e = smoothstep(0.0, 0.25, y) * (1.0 - smoothstep(0.75, 1.0, y));
	float foot = smoothstep(0.0, 0.16, UV.x) * smoothstep(1.0, 0.84, UV.x);
	ALBEDO = c * e * (0.45 + 0.55 * foot) * power;
}
