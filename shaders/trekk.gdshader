shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Fugler i trekk: to vinger som slår. UV.x er hvor langt ute på vingen punktet er.
uniform float t = 0.0;
uniform vec3 col : source_color = vec3(0.06, 0.06, 0.07);
void vertex() {
	float ph = t * 5.2 + float(INSTANCE_ID) * 1.7;
	VERTEX.y += UV.x * UV.x * sin(ph) * 0.55 + UV.x * 0.10;
	VERTEX.x *= 1.0 - UV.x * 0.12 * abs(sin(ph));
}
void fragment() { ALBEDO = col; }
