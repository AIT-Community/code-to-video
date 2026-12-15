// Delay in seconds at a 16-second cycle. Wind travels in landscape coordinates.
float windTime(vec2 site,float latency){
  return .88*(site.x+2.12)+.23*(site.y+.29)+latency;
}
float breeze(float delay){
  float a=phase-.3926990817*delay;
  float l=pow(.5+.5*cos(a-.35),45.);
  float r=pow(.5+.5*cos(a-3.57),35.);
  float tail=.17*pow(.5+.5*cos(a-.91),55.)+.14*pow(.5+.5*cos(a-4.19),49.);
  return wind*((l+.89*r)*(.94+.06*sin(13.*a))-tail+.058*sin(5.*a)+.027*sin(8.*a));
}
