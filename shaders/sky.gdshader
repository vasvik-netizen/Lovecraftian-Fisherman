shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, fog_disabled, shadows_disabled;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 zenith : source_color = vec3(0.3);
uniform vec3 horizon : source_color = vec3(0.6);
uniform vec3 sun_col : source_color = vec3(1.0);
uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_dir = vec3(0.0, 1.0, 0.0);
uniform float night = 0.0;
uniform float cloud = 0.5;
uniform float aurora = 0.0;
uniform float t = 0.0;
varying vec3 dir;
void vertex() { dir = normalize(VERTEX); }
void fragment() {
	vec3 d = normalize(dir);
	float h = clamp(d.y, 0.0, 1.0);
	vec3 c = mix(horizon, zenith, pow(h, 0.55));
	float sd = max(dot(d, sun_dir), 0.0);
	c += sun_col * (pow(sd, 6.0) * 0.22 + pow(sd, 60.0) * 0.35) * (1.0 - night) * (1.0 - cloud * 0.6);
	c += sun_col * smoothstep(0.9993, 0.9996, sd) * (1.0 - cloud) * 1.4;
	vec2 cuv = d.xz / (d.y + 0.16);
	if (night > 0.01) {
		float st = texture(noise, cuv * 1.9).b;
		c += vec3(0.75, 0.85, 1.0) * smoothstep(0.965, 1.0, st) * night * smoothstep(0.02, 0.3, h) * (1.0 - cloud * 0.8);
		float md = max(dot(d, moon_dir), 0.0);
		float disc = smoothstep(0.9988, 0.9991, md);
		c += vec3(0.85, 0.86, 0.75) * disc * night * (0.75 + 0.5 * texture(noise, d.xy * 7.0).r) * 0.7;
		c += vec3(0.25, 0.32, 0.35) * pow(md, 40.0) * night * 0.5;
		float band = texture(noise, vec2(cuv.x * 0.10 + t * 0.002, t * 0.0015)).r;
		float curtain = texture(noise, vec2(cuv.x * 0.55 + band * 0.4, t * 0.006)).r;
		float y = cuv.y * 0.35 + band * 1.6 - 0.2;
		float a = smoothstep(0.0, 0.10, y) * (1.0 - smoothstep(0.10, 1.0, y)) * curtain;
		c += (vec3(0.05, 0.62, 0.36) * a + vec3(0.25, 0.08, 0.35) * a * y) * aurora * night * smoothstep(0.03, 0.3, h) * (1.0 - cloud * 0.75);
	}
	float n1 = texture(noise, cuv * 0.09 + t * 0.0012).r;
	float n2 = texture(noise, cuv * 0.27 - t * 0.0009).r;
	float cl = smoothstep(1.02 - cloud * 0.75, 1.35 - cloud * 0.6, n1 * 0.95 + n2 * 0.55) * smoothstep(0.0, 0.18, h);
	vec3 cc = mix(horizon * 0.82, zenith * 0.65 + sun_col * 0.10 * (1.0 - night), n2 * 0.8);
	c = mix(c, cc, cl * 0.85);
	ALBEDO = c;
}
