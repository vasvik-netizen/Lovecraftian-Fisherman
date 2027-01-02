shader_type spatial;
render_mode unshaded, cull_front, depth_draw_never, fog_disabled, shadows_disabled;
// Malt himmel: skybanker som tårner seg opp over horisonten, og et skydekke over hodet.
// Terskelen inn i skyteksturen er lik andelen av himmelen som er dekt.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D clouds : repeat_enable, filter_linear_mipmap;
uniform vec3 zenith : source_color = vec3(0.3);
uniform vec3 horizon : source_color = vec3(0.6);
uniform vec3 lit : source_color = vec3(0.9);      // skyenes lysside
uniform vec3 shade : source_color = vec3(0.3);    // skyenes skyggeside
uniform vec3 sun_col : source_color = vec3(1.0);
uniform vec3 sun_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 moon_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 light_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 bolt_dir = vec3(0.0, 0.3, 1.0);
uniform float moon_phase = 0.2;   // -1 ny, 1 full
uniform float night = 0.0;
uniform float cloud = 0.5;
uniform float haze = 0.0;         // skodde visker ut himmelen
uniform float rain = 0.0;
uniform float flash = 0.0;
uniform float aurora = 0.0;
uniform float t = 0.0;
uniform vec2 drift = vec2(0.0);
uniform bool fine = true;         // lav kvalitet hopper over små hauger
varying vec3 dir;
void vertex() {
	dir = normalize(VERTEX);
	POSITION = PROJECTION_MATRIX * MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	POSITION.z = -POSITION.w * 0.99999;   // helt bakerst, så himmelen bare tegnes der ingenting står foran
}
// Litt trappet lys, som penselstrøk.
float paint(float l) { return mix(l, floor(l * 4.0 + 0.5) * 0.25, 0.45); }
void fragment() {
	vec3 d = normalize(dir);
	float h = max(d.y, 0.0);
	vec3 c = mix(horizon, zenith, 1.0 - exp(-h * 3.4));
	float day = 1.0 - night;
	float clear = 1.0 - cloud * cloud * 0.9;
	float sd = max(dot(d, sun_dir), 0.0);
	float low = exp(-h * 4.0);
	c += sun_col * (sd * sd * sd * low * 0.30 + pow(sd, 22.0) * 0.30) * day * (0.25 + 0.75 * clear) * (1.0 - haze * 0.6);
	c += sun_col * (smoothstep(0.9984, 0.9988, sd) * 1.3 + pow(sd, 500.0) * 0.6) * day * (1.0 - haze * 0.8);
	vec2 cuv = d.xz / (d.y + 0.16);
	float md = max(dot(d, moon_dir), 0.0);
	if (night > 0.01) {
		float st = texture(noise, cuv * 1.9).b;
		float tw = 0.75 + 0.25 * sin(t * 2.3 + cuv.x * 40.0 + cuv.y * 23.0);
		c += vec3(0.75, 0.85, 1.0) * smoothstep(0.93, 1.0, st) * tw * night * smoothstep(0.02, 0.3, h) * (1.0 - haze);
		vec3 mr = normalize(cross(vec3(0.0, 1.0, 0.0), moon_dir));
		vec2 m = vec2(dot(d, mr), dot(d, cross(moon_dir, mr))) / 0.052;
		float mm = dot(m, m);
		if (mm < 1.1 && md > 0.5) {
			float disc = 1.0 - smoothstep(0.92, 1.0, mm);
			float face = smoothstep(-0.12, 0.12, m.x + moon_phase * sqrt(max(1.0 - m.y * m.y, 0.0)));
			float seas = 0.62 + 0.55 * texture(noise, m * 0.16 + 0.3).r;
			c = mix(c, vec3(0.80, 0.80, 0.68) * seas * (0.05 + 0.95 * face), disc * night * (1.0 - haze * 0.75));
		}
		c += vec3(0.20, 0.27, 0.33) * (pow(md, 30.0) * 0.5 + pow(md, 400.0) * 0.5) * night * (0.5 + 0.4 * moon_phase);
		if (aurora > 0.01) {
			// Gardiner av lys i nord, med stråler som står rett opp.
			float naz = atan(d.x, -d.z) / TAU;
			float band = textureLod(noise, vec2(naz + t * 0.0012, 0.2 + t * 0.0009), 0.0).r;
			float rays = textureLod(noise, vec2(naz * 5.0 + band * 0.5, t * 0.004), 0.0).r;
			float y = d.y - 0.10 - band * 0.34;
			float a = smoothstep(0.0, 0.05, y) * exp(-max(y, 0.0) * 5.5) * (0.25 + 1.1 * rays * rays);
			c += (vec3(0.05, 0.46, 0.27) * a + vec3(0.30, 0.07, 0.30) * a * y * 2.0) * aurora * smoothstep(0.55, 1.0, night) * smoothstep(0.05, 0.75, -d.z);
		}
	}
	float near_l = max(sd * day, md * night);
	float rim = pow(near_l, 7.0);
	float bolt = flash * (0.10 + 0.95 * pow(max(dot(d, bolt_dir), 0.0), 5.0));

	// Skydekke over hodet.
	vec2 uv = d.xz / (d.y + 0.20) * 0.085 + drift;
	vec2 ls = light_dir.xz * 0.022;
	float n = texture(clouds, uv).r;
	float n2 = texture(clouds, uv + ls).r;
	float g = fine ? texture(clouds, uv * 3.1 + drift * 0.7).g : 0.5;
	float wisp = texture(clouds, uv * vec2(0.8, 0.5) + 0.37).b;
	float k = n * 0.86 + g * 0.14;
	float th = mix(0.88, -0.12, cloud);
	float a = smoothstep(th, th + 0.15, k);
	float l = clamp(0.52 + (n - n2) * 2.6 + (g - 0.5) * 0.35 - (k - th) * 0.42, 0.0, 1.0);
	vec3 cc = mix(shade, lit, paint(l)) + lit * rim * (1.0 - smoothstep(0.0, 0.35, k - th)) * 0.55;
	c = mix(c, mix(c, lit, 0.55), smoothstep(0.55, 1.0, wisp) * (1.0 - cloud) * 0.55 * smoothstep(0.03, 0.25, h));
	c = mix(c, cc + vec3(0.72, 0.80, 1.0) * bolt * (0.35 + 0.9 * n), a * smoothstep(0.02, 0.22, h) * 0.96);

	// Skybanker mot horisonten, sett fra siden: flat bunn, runde topper.
	float az = atan(d.z, d.x) / TAU;
	float el = d.y;
	if (el < 0.62) {
		vec2 b = vec2(az * 3.0 + drift.x * 0.45, el * 1.15);
		vec2 dx = vec2(dFdx(cuv.x), dFdy(cuv.y)); // unngår søm i mipmap der vinkelen hopper
		float size = textureLod(clouds, vec2(az * 2.0 + drift.x * 0.3, 0.31), 3.0).r;
		float bn = textureLod(clouds, b, 0.0).r;
		float bg = fine ? textureLod(clouds, b * vec2(2.0, 2.2) + 0.13, 0.0).g : bn;
		float la = atan(light_dir.z, light_dir.x) / TAU;
		float side = clamp(sin((la - az) * TAU) * 1.5, -1.0, 1.0);
		float bn2 = textureLod(clouds, b + vec2(side * 0.012, 0.030), 0.0).r;
		float top = mix(0.02, 0.44, clamp(size * (0.35 + cloud * 1.15), 0.0, 1.0));
		float q = bn * 0.80 + bg * 0.20 + (top - el) * 4.2 - 0.62;
		float ba = smoothstep(0.0, 0.07, q) * smoothstep(0.0, 0.035, el - 0.012);
		float bl = clamp(0.46 + (bn - bn2) * 2.6 + (bg - 0.5) * 0.65 + (el / max(top, 0.05) - 0.72) * 0.62, 0.0, 1.0);
		vec3 bc = mix(mix(shade, horizon, 0.30), lit, paint(bl) * 0.92);
		bc += lit * rim * (1.0 - smoothstep(0.0, 0.22, q)) * 0.6;
		bc = mix(bc, horizon, exp(-el * 13.0) * 0.8);
		bc += vec3(0.72, 0.80, 1.0) * bolt * (0.3 + 0.8 * bl);
		c = mix(c, bc, ba * (1.0 - haze) * (0.93 - 0.62 * smoothstep(0.75, 0.95, cloud)));
		// Regnbyger som henger ned mot sjøen.
		if (rain > 0.02) {
			float s = textureLod(clouds, vec2(az * 9.0 - el * 0.25 + drift.x, 0.7), 2.0).r;
			c = mix(c, mix(shade, horizon, 0.45), smoothstep(0.35, 0.9, s) * rain * 0.6 * smoothstep(0.42, 0.05, el) * smoothstep(0.0, 0.05, el));
		}
	}
	c = mix(c, horizon * (1.0 + bolt * 0.8), max(haze * exp(-h * 1.6), exp(-h * mix(mix(38.0, 15.0, night), 7.0, smoothstep(0.1, 0.9, rain))) * 0.85));
	ALBEDO = c;
}
