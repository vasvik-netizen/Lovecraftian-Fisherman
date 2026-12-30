shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Morild i kjølvannet. Bruker nettet til skumstripa: UV.x er side (-1 til 1), UV.y er alder i sekunder.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float t = 0.0;
uniform float power = 0.0;
varying vec3 wp;
void vertex() { wp = VERTEX; }
void fragment() {
	float a = texture(noise, wp.xz * 0.21 + t * 0.01).g;
	float s = texture(noise, wp.xz * 0.75 - vec2(t * 0.05, 0.0)).g * a;
	float e = 1.0 - smoothstep(0.55, 1.0, abs(UV.x));
	float k = (smoothstep(0.32, 0.50, s) * 1.0 + 0.22 * a) * e * exp(-UV.y * 0.42) * min(1.0, COLOR.a * 1.8);
	ALBEDO = mix(vec3(0.16, 0.42, 0.44), vec3(0.62, 0.86, 0.82), k) * k * power;
}
