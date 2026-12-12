shader_type canvas_item;
render_mode unshaded;

float azar(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float mancha(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(azar(i), azar(i + vec2(1.0, 0.0)), f.x),
               mix(azar(i + vec2(0.0, 1.0)), azar(i + vec2(1.0)), f.x), f.y);
}

void fragment() {
    vec2 p = FRAGCOORD.xy;
    float fibra = azar(floor(p)) * 0.027 + mancha(p * 0.21) * 0.024;
    float lavado = mancha(p * 0.007) * 0.035;
    float canto = exp(-UV.x * 36.0) * (0.035 + mancha(p * 0.04) * 0.04);
    vec3 papel = vec3(0.86, 0.84, 0.76) - fibra - lavado - canto;
    COLOR = vec4(papel, 1.0);
}
