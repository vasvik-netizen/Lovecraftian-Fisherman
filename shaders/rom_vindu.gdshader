shader_type spatial;
render_mode unshaded;
// Lyset utenfra gjennom vindusglasset i et rom. Regn renner nedover når det regner ute.
uniform vec3 col : source_color = vec3(0.5);
uniform float regn = 0.0;
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	vec2 uv = vec2(lp.x + lp.z, lp.y);
	float a = texture(malt, uv * 0.6).r;
	float r = texture(malt, vec2(uv.x * 1.6, uv.y * 0.25 + TIME * 0.12)).g;
	ALBEDO = col * COLOR.rgb * (0.78 + 0.34 * step(0.5, a)) * (1.0 - 0.35 * regn * smoothstep(0.5, 0.8, r));
}
