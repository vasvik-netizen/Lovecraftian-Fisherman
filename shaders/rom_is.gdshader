shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, specular_disabled;
// Klar is med noe inni. Tettest mot kantene og i strøkene.
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
varying vec3 lp;
varying vec3 ln;
void vertex() { lp = VERTEX; ln = NORMAL; }
void fragment() {
	vec2 uv = abs(ln.x) > 0.5 ? lp.zy : (abs(ln.z) > 0.5 ? lp.xy : lp.xz);
	float a = texture(malt, uv * 0.35).r;
	float b = texture(malt, uv.yx * 0.16 + 0.3).a;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = mix(vec3(0.13, 0.22, 0.25), vec3(0.42, 0.56, 0.58), clamp(step(0.6, a) * 0.6 + f, 0.0, 1.0));
	ALPHA = clamp(0.38 + 0.30 * step(0.62, a) + 0.25 * step(0.6, b) + 0.5 * f, 0.0, 0.94);
}
