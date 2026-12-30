shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
// Regn uten partikler: hver strek har fast plass i en kasse som følger kameraet. Prosessoren gjør ingenting.
uniform vec3 off = vec3(0.0);
uniform vec3 vel = vec3(2.0, -19.0, 0.0);
uniform vec3 col : source_color = vec3(0.6);
uniform float amount = 0.0;
uniform float clear = 0.8;     // tørt rundt kameraet inne i styrhuset
const vec3 BOX = vec3(30.0, 16.0, 30.0);
varying float fade;
void vertex() {
	vec3 cam = CAMERA_POSITION_WORLD;
	vec3 p = mod(VERTEX * BOX + off - cam, BOX) - BOX * 0.5;
	float dist = length(p);
	vec3 ax = normalize(vel);
	vec3 s = normalize(cross(ax, p + vec3(0.001)));
	float on = step(COLOR.r, amount) * step(clear, length(p.xz));
	fade = smoothstep(clear, clear + 1.2, length(p.xz)) * (1.0 - smoothstep(9.0, 15.0, length(p.xz))) * (0.45 + 0.55 * COLOR.g);
	float len = 0.30 + 0.45 * COLOR.g + amount * 0.35;
	vec3 w = cam + p + (ax * UV.y * len + s * UV.x * (0.0025 + dist * 0.0007)) * on;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}
void fragment() {
	ALBEDO = col;
	ALPHA = fade * 0.42 * (1.0 - abs(UV.y)) ;
}
