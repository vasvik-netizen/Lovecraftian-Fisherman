shader_type spatial;
render_mode diffuse_lambert, specular_schlick_ggx, cull_disabled;
uniform vec3 back : source_color = vec3(0.3);
uniform vec3 belly : source_color = vec3(0.8);
uniform sampler2D noise : repeat_enable;
uniform float wrong = 0.0;
varying vec3 lp;
varying vec3 ln;
void vertex() {
	lp = VERTEX;
	ln = NORMAL;
	VERTEX.x += sin(VERTEX.z * 17.0) * 0.018 * wrong;
	VERTEX.y += sin(VERTEX.z * 11.0 + 1.0) * 0.022 * wrong;
}
void fragment() {
	float n = texture(noise, lp.zy * 1.7).r;
	float up = smoothstep(-0.45, 0.55, ln.y + (n - 0.5) * 0.9);
	vec3 c = mix(belly, back, up) * (0.45 + 0.9 * COLOR.g);
	c = mix(c, vec3(0.42, 0.07, 0.16), wrong * smoothstep(0.58, 0.66, texture(noise, lp.zy * 2.6 + 0.4).r) * 0.75);
	ALBEDO = c;
	ROUGHNESS = 0.35;
	SPECULAR = 0.55;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
