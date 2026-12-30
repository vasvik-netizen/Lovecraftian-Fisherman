shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;
// Varmt lys fra vinduer og lykter: en flekk på bakken og en myk glød i lufta. Alt i ei havn er ett tegnekall.
// COLOR.a: 0 = flekk på bakken fra et vindu, 0,5 = rund flekk under ei lykt, 1 = glød som vender mot kameraet.
#include "res://shaders/luft.gdshaderinc"
uniform sampler2D malt : repeat_enable, filter_linear_mipmap;
uniform float power = 0.0;
varying vec3 wp;
varying float slag;
varying float syn;
void vertex() {
	slag = COLOR.a;
	wp = VERTEX;
	vec3 cam = CAMERA_POSITION_WORLD;
	float d = length(VERTEX - cam);
	syn = 1.0 - dis(cam, VERTEX - cam).a;
	if (slag > 0.75) {
		// Gløden vokser litt på avstand, så husene blir sett over sjøen, og trekkes mot kameraet så veggen ikke skjærer den.
		vec3 c = (VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
		c += normalize(-c) * min(0.5, d * 0.2);
		c.xy += (UV * 2.0 - 1.0) * UV2.x * max(1.0, d * 0.012);
		POSITION = PROJECTION_MATRIX * vec4(c, 1.0);
		syn *= smoothstep(1.5, 6.0, d);
	} else {
		POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(VERTEX, 1.0);
		syn *= 1.0 - smoothstep(90.0, 160.0, d);
	}
}
void fragment() {
	float k;
	if (slag > 0.75) {
		k = pow(max(0.0, 1.0 - length(UV * 2.0 - 1.0)), 2.2) * 0.20;
	} else {
		vec4 b = texture(malt, wp.xz * 0.21);
		float r = (b.r - 0.5) * 0.35;
		if (slag > 0.25) k = smoothstep(1.0, 0.05, length(UV * 2.0 - 1.0) + r * 0.6) * 0.16;
		else k = smoothstep(0.0, 0.32, UV.x + r * 0.3) * smoothstep(1.0, 0.68, UV.x + r * 0.3) * smoothstep(1.0, 0.0, UV.y + r) * smoothstep(-0.02, 0.10, UV.y) * 0.34;
		k *= 0.60 + 0.80 * b.a;
	}
	ALBEDO = COLOR.rgb * k * power * syn;
	FOG = vec4(0.0);
}
