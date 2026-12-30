shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec3 n = normalize(cross(dFdy(VERTEX), dFdx(VERTEX)));
	// Litt fasett, litt mykt: gir maleraktig berg uten teksturer.
	NORMAL = normalize(mix(NORMAL, n, 0.65));
	float a = texture(noise, wp.xz * 0.045).r;
	float b = texture(noise, wp.xz * 0.31 + wp.y * 0.2).r;
	float near = 1.0 - smoothstep(6.0, 34.0, length(VERTEX));
	float e = (texture(noise, wp.xz * 0.9 + wp.y * 0.4).r * 0.6 + texture(noise, wp.zx * 2.3 + wp.y).r * 0.5 - 0.55) * near;
	vec3 c = COLOR.rgb * (0.75 + 0.6 * a + 0.5 * b) * (1.0 + e * 0.42);
	c = mix(vec3(dot(c, vec3(0.35, 0.55, 0.1))), c, 0.64);
	float wet = 1.0 - smoothstep(0.1, 1.1, wp.y + (a - 0.5) * 0.8);
	c = mix(c, c * vec3(0.42, 0.45, 0.42), wet);
	float salt = smoothstep(1.0, 1.25, wp.y + (b - 0.5)) * (1.0 - smoothstep(1.35, 1.8, wp.y + (b - 0.5)));
	ALBEDO = c + salt * 0.05;
}
