shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_back;
uniform sampler2D grunge : repeat_enable, filter_linear_mipmap;
uniform vec3 tint : source_color = vec3(1.0);
uniform float tint_amt = 0.0;
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	vec3 c = COLOR.rgb;
	float g = texture(grunge, lp.xz * 0.21 + lp.yy * vec2(0.17, 0.23)).r;
	c *= 0.62 + 0.76 * g;
	float l = dot(c, vec3(0.3, 0.6, 0.1));
	c = mix(vec3(l), c, 0.86);
	c = mix(c, tint * (0.15 + l * 3.0), tint_amt);
	ALBEDO = c;
}
