/* ===== MILLED EDGE \u00b7 Country Money Atlas \u2014 v3 engine =====
   One idea: a workbench. Pick the measure, pick the countries, read the wall.
   Data: World Bank indicators shipped with the page + a live FX desk. */
(function () {
  'use strict';
  if (window.__kaV3) { return; }
  window.__kaV3 = 1;

  var d = document, w = window, NS = 'http://www.w3.org/2000/svg';
  var reduce = false;
  try { reduce = w.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  /* ---------------- data ---------------- */
  var ROWS = [{"i3":"AFG","iso2":"AF","n":"Afghanistan","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"AFN","sym":"","inf":-6.6012,"lend":14.84,"real":10.75,"unemp":13.351,"life":66.289,"a65":2.4256,"gdp":416.8711,"gr":1.8732,"urb":25.9402,"net":16.095,"tax":9.9,"pop":43844111,"pol":4.6,"dep":4.15,"y10":5.04,"yr":2025,"dpst":null,"px":"dep,pol,y10","real_policy":11.2},{"i3":"ALB","iso2":"AL","n":"Albania","r":"Europe & Central Asia","cur":"ALL","sym":"L","inf":2.1462,"lend":6.4433,"real":-0.29,"unemp":10.926,"life":79.776,"a65":17.6221,"gdp":12998.1479,"gr":3.7889,"urb":58.8715,"net":85.8639,"tax":18.0153,"pop":2349580,"pol":2.75,"dep":1.86,"y10":3.92,"yr":2025,"dpst":1.8642,"px":"pol,y10","real_policy":0.6},{"i3":"DZA","iso2":"DZ","n":"Algeria","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"DZD","sym":"","inf":1.4184,"lend":8,"real":0.33,"unemp":11.633,"life":76.475,"a65":6.8059,"gdp":6051.0032,"gr":3.8155,"urb":75.8187,"net":77.4178,"tax":11.14,"pop":47435312,"pol":4.6,"dep":1.75,"y10":5.04,"yr":2025,"dpst":1.75,"px":"pol,y10,tax","real_policy":3.18},{"i3":"AGO","iso2":"AO","n":"Angola","r":"Sub-Saharan Africa","cur":"AOA","sym":"Kz","inf":20.162,"lend":19.3721,"real":-12.18,"unemp":14.108,"life":64.805,"a65":2.8949,"gdp":3129.4766,"gr":3.1335,"urb":71.4616,"net":40.7048,"tax":7.588,"pop":39040039,"pol":8.38,"dep":7.98,"y10":11.75,"yr":2025,"dpst":7.9818,"px":"pol,y10","real_policy":-11.78},{"i3":"ATG","iso2":"AG","n":"Antigua and Barbuda","r":"Latin America & Caribbean","cur":"XCD","sym":"$","inf":1.3687,"lend":6.3895,"real":-0.04,"unemp":6.52,"life":77.766,"a65":12.337,"gdp":24819.2455,"gr":4.998,"urb":24.3335,"net":72.7304,"tax":15.92,"pop":94209,"pol":8.38,"dep":1.33,"y10":9.9,"yr":2025,"dpst":1.3319,"px":"pol,y10,unemp,tax","real_policy":7.01},{"i3":"ARG","iso2":"AR","n":"Argentina","r":"Latin America & Caribbean","cur":"ARS","sym":"AR$","inf":219.8839,"lend":46.0192,"real":-187.88,"unemp":7.145,"life":77.543,"a65":12.6344,"gdp":14898.0886,"gr":4.3673,"urb":92.3519,"net":89.6672,"tax":10.4293,"pop":45851378,"pol":35.0,"dep":32.0,"y10":30.0,"yr":2025,"dpst":34.8629,"px":"","real_policy":-184.88,"inf_year":2024},{"i3":"ARM","iso2":"AM","n":"Armenia","r":"Europe & Central Asia","cur":"AMD","sym":"","inf":3.3069,"lend":13.7828,"real":4.72,"unemp":12.871,"life":78.3195,"a65":14.4429,"gdp":9474.0185,"gr":7.2,"urb":65.9287,"net":81.3393,"tax":22.366,"pop":3086700,"pol":2.75,"dep":8.03,"y10":3.92,"yr":2025,"dpst":8.0278,"px":"pol,y10","real_policy":-0.56},{"i3":"ABW","iso2":"AW","n":"Aruba","r":"Latin America & Caribbean","cur":"AWG","sym":"","inf":4.2575,"lend":5.8,"real":-1.46,"unemp":6.52,"life":76.5,"a65":17.7605,"gdp":38590.565,"gr":6.8108,"urb":61.7485,"net":80.01,"tax":15.92,"pop":108785,"pol":8.38,"dep":2.8,"y10":9.9,"yr":2025,"dpst":2.8,"px":"pol,y10,unemp,net,tax","real_policy":4.12},{"i3":"AUS","iso2":"AU","n":"Australia","r":"East Asia & Pacific","cur":"AUD","sym":"A$","inf":2.874,"lend":5.101,"real":1.53,"unemp":4.09,"life":83.0512,"a65":18.093,"gdp":65129.7228,"gr":1.3504,"urb":87.7193,"net":96.1314,"tax":23.5615,"pop":27614411,"pol":4.85,"dep":4.4,"y10":4.3,"yr":2025,"dpst":1.5583,"px":"","real_policy":1.98,"pol_date":"2026-11-04","pol_instrument":"RBA cash rate target","pol_source":"https://www.rba.gov.au/media-releases/2026/mr-26-30.html"},{"i3":"AUT","iso2":"AT","n":"Austria","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":3.5272,"lend":6.65,"real":-0.42,"unemp":5.582,"life":81.9951,"a65":21.0947,"gdp":62930.0351,"gr":0.6157,"urb":69.7152,"net":91.9257,"tax":25.7804,"pop":9208163,"pol":2.5,"dep":3.11,"y10":3.54,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":-1.03,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"AZE","iso2":"AZ","n":"Azerbaijan","r":"Europe & Central Asia","cur":"AZN","sym":"","inf":5.6221,"lend":15.3357,"real":3.74,"unemp":5.457,"life":74.576,"a65":9.1684,"gdp":7410.7228,"gr":1.4499,"urb":58.6371,"net":90.8,"tax":17.3014,"pop":10246996,"pol":2.75,"dep":9.36,"y10":3.92,"yr":2025,"dpst":9.3563,"px":"pol,y10","real_policy":-2.87},{"i3":"BHS","iso2":"BS","n":"Bahamas, The","r":"Latin America & Caribbean","cur":"BSD","sym":"$","inf":1.1088,"lend":4.25,"real":-0.52,"unemp":9.207,"life":74.71,"a65":12.0944,"gdp":39455.4467,"gr":3.3787,"urb":81.3309,"net":92.4727,"tax":17.2812,"pop":403033,"pol":8.38,"dep":0.59,"y10":9.9,"yr":2025,"dpst":0.5911,"px":"pol,y10","real_policy":7.27},{"i3":"BHR","iso2":"BH","n":"Bahrain","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"BHD","sym":"","inf":-0.1377,"lend":5.16,"real":1.13,"unemp":1.102,"life":81.423,"a65":4.016,"gdp":30596.5795,"gr":3.4814,"urb":100,"net":100,"tax":2.8232,"pop":1600366,"pol":4.75,"dep":0.99,"y10":9.92,"yr":2025,"dpst":0.9933,"px":"","real_policy":4.89},{"i3":"BGD","iso2":"BD","n":"Bangladesh","r":"South Asia","cur":"BDT","sym":"৳","inf":8.7688,"lend":8.6233,"real":-0.77,"unemp":3.778,"life":74.93,"a65":6.6684,"gdp":2597.3435,"gr":3.4899,"urb":33.2396,"net":53.4217,"tax":7.6424,"pop":175686899,"pol":10.0,"dep":8.0,"y10":11.0,"yr":2025,"dpst":9.3532,"px":"","real_policy":1.23},{"i3":"BRB","iso2":"BB","n":"Barbados","r":"Latin America & Caribbean","cur":"BBD","sym":"$","inf":0.8466,"lend":8.05,"real":-0.71,"unemp":6.524,"life":76.332,"a65":17.0865,"gdp":28364.8181,"gr":2.7,"urb":59.6996,"net":70.3647,"tax":23.38,"pop":282623,"pol":8.38,"dep":0.14,"y10":9.9,"yr":2025,"dpst":0.1433,"px":"pol,y10","real_policy":7.53},{"i3":"BLR","iso2":"BY","n":"Belarus","r":"Europe & Central Asia","cur":"BYN","sym":"Br","inf":6.5988,"lend":10.9452,"real":0.16,"unemp":3.38,"life":74.3653,"a65":18.2846,"gdp":10279.2547,"gr":1.3,"urb":79.4946,"net":94.2618,"tax":13.0395,"pop":9085991,"pol":2.75,"dep":6.76,"y10":3.92,"yr":2025,"dpst":6.7631,"px":"pol,y10","real_policy":-3.85},{"i3":"BEL","iso2":"BE","n":"Belgium","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":2.4661,"lend":6.65,"real":0.64,"unemp":5.906,"life":82.3,"a65":20.9609,"gdp":60750.2736,"gr":0.9831,"urb":87.6726,"net":95.7758,"tax":22.9599,"pop":11941781,"pol":2.5,"dep":3.11,"y10":4.24,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":0.03,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"BLZ","iso2":"BZ","n":"Belize","r":"Latin America & Caribbean","cur":"BZD","sym":"$","inf":1.0628,"lend":8.4784,"real":0.92,"unemp":8.856,"life":73.739,"a65":5.228,"gdp":7865.4794,"gr":2.7483,"urb":41.5621,"net":80.0058,"tax":21.35,"pop":422924,"pol":8.38,"dep":1.98,"y10":9.9,"yr":2025,"dpst":1.9786,"px":"pol,y10","real_policy":7.32},{"i3":"BEN","iso2":"BJ","n":"Benin","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":1.1016,"lend":6.25,"real":4.2,"unemp":1.589,"life":60.961,"a65":3.1531,"gdp":1658.2731,"gr":8.0741,"urb":53.362,"net":33.9838,"tax":12.68,"pop":14814460,"pol":3.5,"dep":5.3,"y10":11.75,"yr":2025,"dpst":5.3,"px":"pol,y10,tax","real_policy":2.4},{"i3":"BTN","iso2":"BT","n":"Bhutan","r":"South Asia","cur":"BTN","sym":"Nu.","inf":3.5551,"lend":11.7567,"real":0.94,"unemp":3.227,"life":73.262,"a65":6.6273,"gdp":4492.784,"gr":8.005,"urb":43.4302,"net":91.2774,"tax":12.2846,"pop":796682,"pol":6.75,"dep":4.5,"y10":9.5,"yr":2025,"dpst":4.5,"px":"pol,y10","real_policy":3.19},{"i3":"BOL","iso2":"BO","n":"Bolivia","r":"Latin America & Caribbean","cur":"BOB","sym":"Bs.","inf":19.5171,"lend":10.187,"real":-15.6,"unemp":2.967,"life":68.739,"a65":5.74,"gdp":5147.8108,"gr":-1.5824,"urb":71.5631,"net":79.7047,"tax":16.96,"pop":12581843,"pol":8.38,"dep":3.92,"y10":9.9,"yr":2025,"dpst":3.9157,"px":"pol,y10","real_policy":-11.14},{"i3":"BIH","iso2":"BA","n":"Bosnia and Herzegovina","r":"Europe & Central Asia","cur":"BAM","sym":"KM","inf":3.9782,"lend":4.0964,"real":-2.09,"unemp":11.037,"life":78.044,"a65":22.8599,"gdp":10381.8461,"gr":2.1286,"urb":52.6915,"net":86.1009,"tax":20.2214,"pop":3140095,"pol":2.75,"dep":1.89,"y10":3.92,"yr":2025,"dpst":1.8897,"px":"pol,y10","real_policy":-1.23},{"i3":"BWA","iso2":"BW","n":"Botswana","r":"Sub-Saharan Africa","cur":"BWP","sym":"P","inf":2.6599,"lend":6.26,"real":-0.31,"unemp":24.477,"life":69.293,"a65":4.0829,"gdp":7778.1151,"gr":-0.7339,"urb":67.956,"net":57.4595,"tax":22.4199,"pop":2562122,"pol":5.5,"dep":2.35,"y10":9.01,"yr":2025,"dpst":2.3512,"px":"","real_policy":2.84},{"i3":"BRA","iso2":"BR","n":"Brazil","r":"Latin America & Caribbean","cur":"BRL","sym":"R$","inf":4.6,"lend":45.3333,"real":9.4,"unemp":5.97,"life":76.023,"a65":11.4803,"gdp":10713.2857,"gr":2.2857,"urb":88.1773,"net":84.4635,"tax":15.4102,"pop":212812405,"pol":13.75,"dep":14.0,"y10":13.5,"yr":2026,"dpst":7.7037,"px":"","real_policy":9.15},{"i3":"BRN","iso2":"BN","n":"Brunei Darussalam","r":"East Asia & Pacific","cur":"BND","sym":"$","inf":-0.303,"lend":5.5,"real":0.61,"unemp":5.277,"life":75.501,"a65":7.2385,"gdp":32234.6428,"gr":0.6696,"urb":75.011,"net":96.2983,"tax":16.02,"pop":466330,"pol":3.0,"dep":0.31,"y10":3.4,"yr":2025,"dpst":0.3137,"px":"pol,y10,tax","real_policy":3.3},{"i3":"BGR","iso2":"BG","n":"Bulgaria","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":4.5808,"lend":4.2358,"real":-4.33,"unemp":3.536,"life":75.761,"a65":22.2356,"gdp":20328.1667,"gr":3.0964,"urb":74.1728,"net":82.439,"tax":20.6721,"pop":6433302,"pol":2.5,"dep":0.25,"y10":5.23,"yr":2025,"dpst":0.2469,"px":"","real_policy":-2.08,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"BFA","iso2":"BF","n":"Burkina Faso","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":-0.5862,"lend":6.25,"real":5.89,"unemp":3.477,"life":61.292,"a65":2.6842,"gdp":1147.5713,"gr":5.2946,"urb":28.9226,"net":28.2527,"tax":18.6826,"pop":24074580,"pol":3.5,"dep":5.3,"y10":11.75,"yr":2025,"dpst":5.3,"px":"pol,y10","real_policy":4.09},{"i3":"BDI","iso2":"BI","n":"Burundi","r":"Sub-Saharan Africa","cur":"BIF","sym":"Fr","inf":34.134,"lend":12.3743,"real":-28.46,"unemp":0.922,"life":63.818,"a65":2.5481,"gdp":233.823,"gr":4.2401,"urb":25.687,"net":8.596,"tax":12.672,"pop":14390003,"pol":8.38,"dep":5.67,"y10":11.75,"yr":2025,"dpst":null,"px":"dep,pol,y10","real_policy":-25.75},{"i3":"CPV","iso2":"CV","n":"Cabo Verde","r":"Sub-Saharan Africa","cur":"CVE","sym":"Esc","inf":2.3433,"lend":7.7471,"real":-0.81,"unemp":11.939,"life":76.224,"a65":7.1539,"gdp":5796.4721,"gr":6.297,"urb":77.6301,"net":74.7352,"tax":18.3857,"pop":527326,"pol":8.38,"dep":1.53,"y10":11.75,"yr":2025,"dpst":1.5343,"px":"pol,y10","real_policy":6.04},{"i3":"KHM","iso2":"KH","n":"Cambodia","r":"East Asia & Pacific","cur":"KHR","sym":"","inf":2.3513,"lend":5.5,"real":-1.06,"unemp":0.263,"life":70.817,"a65":6.3771,"gdp":2872.4293,"gr":5.3493,"urb":41.1056,"net":68.4753,"tax":12.2035,"pop":17847982,"pol":3.0,"dep":1.29,"y10":3.4,"yr":2025,"dpst":1.2854,"px":"lend,pol,y10","real_policy":0.65},{"i3":"CMR","iso2":"CM","n":"Cameroon","r":"Sub-Saharan Africa","cur":"XAF","sym":"Fr","inf":3.4037,"lend":11.79,"real":-0.95,"unemp":3.602,"life":63.968,"a65":2.8176,"gdp":1972.3816,"gr":3.2,"urb":55.6692,"net":46.2588,"tax":11.3415,"pop":29879337,"pol":4.5,"dep":2.45,"y10":11.75,"yr":2025,"dpst":2.45,"px":"lend,pol,y10","real_policy":1.1},{"i3":"CAN","iso2":"CA","n":"Canada","r":"North America","cur":"CAD","sym":"C$","inf":2.0723,"lend":2.7,"real":1.73,"unemp":6.907,"life":82.108,"a65":20.2604,"gdp":55697.664,"gr":1.7427,"urb":82.8757,"net":94.3533,"tax":13.7146,"pop":41651653,"pol":2.5,"dep":3.8,"y10":3.2,"yr":2025,"dpst":0.1,"px":"","real_policy":0.43,"pol_date":"2026-10-28","pol_instrument":"Bank of Canada overnight target","pol_source":"https://www.bankofcanada.ca/2026/10/fad-press-release-2026-10-28/"},{"i3":"CAF","iso2":"CF","n":"Central African Republic","r":"Sub-Saharan Africa","cur":"XAF","sym":"Fr","inf":1.002,"lend":11.79,"real":1.45,"unemp":6.251,"life":57.671,"a65":2.198,"gdp":556.1314,"gr":4.4995,"urb":44.5532,"net":13.7825,"tax":8.2063,"pop":5513282,"pol":4.5,"dep":2.45,"y10":11.75,"yr":2025,"dpst":2.45,"px":"lend,pol,y10","real_policy":3.5},{"i3":"TCD","iso2":"TD","n":"Chad","r":"Sub-Saharan Africa","cur":"XAF","sym":"Fr","inf":-3.912,"lend":11.79,"real":6.36,"unemp":1.057,"life":55.238,"a65":2.1189,"gdp":1022.3356,"gr":5.5899,"urb":27.5659,"net":12.6269,"tax":12.68,"pop":21003705,"pol":4.5,"dep":2.45,"y10":11.75,"yr":2025,"dpst":2.45,"px":"lend,pol,y10,tax","real_policy":8.41},{"i3":"CHL","iso2":"CL","n":"Chile","r":"Latin America & Caribbean","cur":"CLP","sym":"CLP$","inf":4.2129,"lend":4.178,"real":0.79,"unemp":8.974,"life":81.359,"a65":14.5897,"gdp":17994.5912,"gr":2.4593,"urb":89.1773,"net":95.5902,"tax":18.2646,"pop":19859921,"pol":4.75,"dep":5.0,"y10":5.5,"yr":2025,"dpst":6.0699,"px":"","real_policy":0.54},{"i3":"CHN","iso2":"CN","n":"China","r":"East Asia & Pacific","cur":"CNY","sym":"¥","inf":0.7,"lend":4.35,"real":0.8,"unemp":4.615,"life":78.017,"a65":14.9114,"gdp":13861.9702,"gr":4.9599,"urb":66.343,"net":91.6,"tax":7.0181,"pop":1406585000,"pol":3.0,"dep":1.5,"y10":1.8,"yr":2026,"dpst":1.5,"px":"","real_policy":2.3},{"i3":"COL","iso2":"CO","n":"Colombia","r":"Latin America & Caribbean","cur":"COP","sym":"COL$","inf":5.1422,"lend":14.3114,"real":2.86,"unemp":8.29,"life":77.913,"a65":10.2001,"gdp":8561.6209,"gr":2.642,"urb":78.7828,"net":79.3454,"tax":15.22,"pop":53425635,"pol":9.25,"dep":8.0,"y10":10.5,"yr":2025,"dpst":8.9584,"px":"","real_policy":4.11},{"i3":"COM","iso2":"KM","n":"Comoros","r":"Sub-Saharan Africa","cur":"KMF","sym":"Fr","inf":3.2491,"lend":8.0337,"real":-1.19,"unemp":3.819,"life":67.023,"a65":4.4543,"gdp":2055.7592,"gr":3.7544,"urb":33.9415,"net":32.5175,"tax":12.68,"pop":882847,"pol":8.38,"dep":2.06,"y10":11.75,"yr":2025,"dpst":2.0625,"px":"pol,y10,tax","real_policy":5.13},{"i3":"COD","iso2":"CD","n":"Congo, Dem. Rep.","r":"Sub-Saharan Africa","cur":"CDF","sym":"FC","inf":3.51,"lend":24.1061,"real":4.38,"unemp":4.434,"life":62.074,"a65":3.0839,"gdp":806.776,"gr":5.7592,"urb":45.1136,"net":19.6735,"tax":10.6623,"pop":112832473,"pol":8.38,"dep":7.89,"y10":11.75,"yr":2025,"dpst":7.8943,"px":"inf,pol,y10","real_policy":4.87},{"i3":"COG","iso2":"CG","n":"Congo, Rep.","r":"Sub-Saharan Africa","cur":"XAF","sym":"Fr","inf":2.4007,"lend":11.79,"real":0.05,"unemp":19.876,"life":66.001,"a65":3.0614,"gdp":2514.7339,"gr":3.0829,"urb":64.1237,"net":47.2516,"tax":6.5091,"pop":6484437,"pol":4.5,"dep":2.45,"y10":11.75,"yr":2025,"dpst":2.45,"px":"lend,pol,y10","real_policy":2.1},{"i3":"CRI","iso2":"CR","n":"Costa Rica","r":"Latin America & Caribbean","cur":"CRC","sym":"","inf":-0.0737,"lend":6.8779,"real":3.51,"unemp":6.843,"life":80.996,"a65":12.752,"gdp":19970.0989,"gr":4.5603,"urb":79.7268,"net":87.1702,"tax":13.4598,"pop":5152950,"pol":8.38,"dep":3.44,"y10":9.9,"yr":2025,"dpst":3.4396,"px":"pol,y10","real_policy":8.45},{"i3":"CIV","iso2":"CI","n":"Cote d'Ivoire","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":0.125,"lend":5.29,"real":6.79,"unemp":2.323,"life":62.11,"a65":2.6535,"gdp":3050.102,"gr":6.5,"urb":54.549,"net":41.4322,"tax":13.0372,"pop":32711547,"pol":3.5,"dep":6.92,"y10":11.75,"yr":2025,"dpst":6.925,"px":"pol,y10","real_policy":3.38},{"i3":"HRV","iso2":"HR","n":"Croatia","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":3.6915,"lend":8.58,"real":-2.34,"unemp":5.002,"life":78.9293,"a65":23.6096,"gdp":27103.9116,"gr":3.4031,"urb":57.8145,"net":83.6324,"tax":21.1835,"pop":3876200,"pol":2.5,"dep":1.35,"y10":3.85,"yr":2025,"dpst":null,"px":"","real_policy":-1.19,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"CUW","iso2":"CW","n":"Curacao","r":"Latin America & Caribbean","cur":"XCG","sym":"Cg","inf":2.6222,"lend":8.63,"real":0.82,"unemp":6.52,"life":76.989,"a65":17.3007,"gdp":22832.8955,"gr":5.0269,"urb":91.4728,"net":80.01,"tax":15.92,"pop":156263,"pol":8.38,"dep":3.44,"y10":9.9,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10,unemp,net,tax","real_policy":5.76},{"i3":"CYP","iso2":"CY","n":"Cyprus","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":0.1265,"lend":6.65,"real":2.98,"unemp":4.924,"life":81.821,"a65":14.9323,"gdp":41783.0898,"gr":3.7733,"urb":66.695,"net":89.601,"tax":23.9418,"pop":1370754,"pol":2.5,"dep":3.11,"y10":3.8,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":2.37,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"CZE","iso2":"CZ","n":"Czechia","r":"Europe & Central Asia","cur":"CZK","sym":"Kč","inf":2.46,"lend":4.6684,"real":-0.86,"unemp":2.825,"life":79.978,"a65":21.1801,"gdp":35917.2724,"gr":2.5805,"urb":72.8754,"net":87.6878,"tax":18.6482,"pop":10886878,"pol":3.5,"dep":1.6,"y10":4.0,"yr":2025,"dpst":1.5979,"px":"","real_policy":1.04},{"i3":"DNK","iso2":"DK","n":"Denmark","r":"Europe & Central Asia","cur":"DKK","sym":"kr","inf":1.8901,"lend":6.65,"real":0.11,"unemp":5.529,"life":82.2537,"a65":21.119,"gdp":76970.1535,"gr":2.9284,"urb":88.8458,"net":99.7692,"tax":33.3583,"pop":6009169,"pol":1.6,"dep":2.0,"y10":2.3,"yr":2025,"dpst":null,"px":"lend","real_policy":-0.29},{"i3":"DJI","iso2":"DJ","n":"Djibouti","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"DJF","sym":"Fr","inf":-0.3137,"lend":7.0,"real":4.46,"unemp":26.015,"life":66.202,"a65":4.9721,"gdp":3905.605,"gr":6.4955,"urb":72.9759,"net":65.2989,"tax":11.14,"pop":1184076,"pol":4.6,"dep":4.15,"y10":5.04,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10,tax","real_policy":4.91},{"i3":"DMA","iso2":"DM","n":"Dominica","r":"Latin America & Caribbean","cur":"XCD","sym":"$","inf":2.5339,"lend":5.7733,"real":-0.99,"unemp":6.52,"life":71.294,"a65":13.1984,"gdp":10989.0431,"gr":3.0524,"urb":73.9862,"net":82.0469,"tax":15.92,"pop":65871,"pol":8.38,"dep":1.54,"y10":9.9,"yr":2025,"dpst":1.5421,"px":"pol,y10,unemp,tax","real_policy":5.85},{"i3":"DOM","iso2":"DO","n":"Dominican Republic","r":"Latin America & Caribbean","cur":"DOP","sym":"$","inf":3.8731,"lend":15.2531,"real":5.9,"unemp":5.092,"life":73.868,"a65":8.1879,"gdp":11059.2082,"gr":2.1174,"urb":72.5177,"net":91.0022,"tax":14.7034,"pop":11520487,"pol":8.38,"dep":9.77,"y10":9.9,"yr":2025,"dpst":9.7706,"px":"pol,y10","real_policy":4.51},{"i3":"ECU","iso2":"EC","n":"Ecuador","r":"Latin America & Caribbean","cur":"USD","sym":"$","inf":0.7105,"lend":8.63,"real":4.58,"unemp":3.308,"life":77.579,"a65":8.5964,"gdp":7125.2762,"gr":3.7259,"urb":63.3918,"net":77.1727,"tax":13.0892,"pop":18289896,"pol":4.0,"dep":5.29,"y10":9.9,"yr":2025,"dpst":5.295,"px":"lend,pol,y10","real_policy":3.29},{"i3":"EGY","iso2":"EG","n":"Egypt, Arab Rep.","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"EGP","sym":"E£","inf":14.0735,"lend":24.2917,"real":5.93,"unemp":6.781,"life":71.806,"a65":5.2712,"gdp":3085.8071,"gr":4.392,"urb":42.9043,"net":74.6484,"tax":12.52,"pop":118365995,"pol":21.5,"dep":20.0,"y10":23.0,"yr":2025,"dpst":19.1583,"px":"","real_policy":7.43},{"i3":"SLV","iso2":"SV","n":"El Salvador","r":"Latin America & Caribbean","cur":"USD","sym":"$","inf":0.2576,"lend":8.63,"real":3.18,"unemp":3.303,"life":72.302,"a65":8.3091,"gdp":5766.7257,"gr":3.9059,"urb":75.5237,"net":66.4777,"tax":21.796,"pop":6365503,"pol":4.0,"dep":3.44,"y10":9.9,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10","real_policy":3.74},{"i3":"GNQ","iso2":"GQ","n":"Equatorial Guinea","r":"Sub-Saharan Africa","cur":"XAF","sym":"Fr","inf":2.9214,"lend":11.79,"real":-0.47,"unemp":8.337,"life":63.906,"a65":3.7641,"gdp":6615.2525,"gr":-5.8468,"urb":71.5761,"net":63.2993,"tax":6.596,"pop":1938431,"pol":4.5,"dep":2.45,"y10":11.75,"yr":2025,"dpst":2.45,"px":"lend,pol,y10","real_policy":1.58},{"i3":"EST","iso2":"EE","n":"Estonia","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":4.8289,"lend":6.65,"real":-1.72,"unemp":8.313,"life":79.2951,"a65":21.8016,"gdp":34417.6321,"gr":0.5843,"urb":70.7209,"net":92.238,"tax":22.668,"pop":1366475,"pol":2.5,"dep":3.11,"y10":3.92,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10","real_policy":-2.33,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"SWZ","iso2":"SZ","n":"Eswatini","r":"Sub-Saharan Africa","cur":"SZL","sym":"L","inf":2.598,"lend":10.875,"real":1.3,"unemp":34.202,"life":64.264,"a65":4.3459,"gdp":4108.2522,"gr":4.1939,"urb":26.7214,"net":63.4031,"tax":24.3477,"pop":1256174,"pol":8.38,"dep":3.9,"y10":11.75,"yr":2025,"dpst":3.9042,"px":"pol,y10","real_policy":5.78},{"i3":"ETH","iso2":"ET","n":"Ethiopia","r":"Sub-Saharan Africa","cur":"ETB","sym":"Br","inf":13.2296,"lend":8.0,"real":-8.55,"unemp":3.323,"life":67.603,"a65":3.2957,"gdp":932.7294,"gr":9.7715,"urb":24.1097,"net":21.9413,"tax":3.3982,"pop":135472051,"pol":8.38,"dep":4.68,"y10":11.75,"yr":2025,"dpst":null,"px":"pol,y10","real_policy":-4.85},{"i3":"FJI","iso2":"FJ","n":"Fiji","r":"East Asia & Pacific","cur":"FJD","sym":"$","inf":-1.3833,"lend":4.5643,"real":3.09,"unemp":5.347,"life":67.463,"a65":6.6349,"gdp":6642.0045,"gr":3.1955,"urb":59.5445,"net":74.7052,"tax":23.9464,"pop":933154,"pol":3.0,"dep":1.71,"y10":3.4,"yr":2025,"dpst":1.7106,"px":"pol,y10","real_policy":4.38},{"i3":"FIN","iso2":"FI","n":"Finland","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":0.3328,"lend":6.65,"real":2.78,"unemp":9.461,"life":82.3366,"a65":24.2019,"gdp":56148.5809,"gr":0.1734,"urb":74.5248,"net":93.7241,"tax":25.3282,"pop":5646436,"pol":2.5,"dep":3.11,"y10":3.7,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":2.17,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"FRA","iso2":"FR","n":"France","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":3.4,"lend":6.65,"real":-2.61,"unemp":7.542,"life":82.9805,"a65":22.5419,"gdp":48985.7308,"gr":0.8409,"urb":78.845,"net":88.6538,"tax":22.7785,"pop":68720337,"pol":2.5,"dep":0.79,"y10":3.4,"yr":2026,"dpst":0.7917,"px":"lend","real_policy":-0.9,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"GAB","iso2":"GA","n":"Gabon","r":"Sub-Saharan Africa","cur":"XAF","sym":"Fr","inf":1.7677,"lend":11.79,"real":0.68,"unemp":20.154,"life":68.511,"a65":4.1301,"gdp":8263.0332,"gr":2.4729,"urb":92.0877,"net":68.7209,"tax":9.4903,"pop":2593130,"pol":4.5,"dep":2.45,"y10":11.75,"yr":2025,"dpst":2.45,"px":"lend,pol,y10","real_policy":2.73},{"i3":"GMB","iso2":"GM","n":"Gambia, The","r":"Sub-Saharan Africa","cur":"GMD","sym":"D","inf":11.5611,"lend":22,"real":-5.06,"unemp":6.521,"life":66.057,"a65":3.185,"gdp":919.0604,"gr":5.8931,"urb":64.9885,"net":49.4943,"tax":12.68,"pop":2822093,"pol":8.38,"dep":6.5,"y10":11.75,"yr":2025,"dpst":6.5,"px":"pol,y10,tax","real_policy":-3.18},{"i3":"GEO","iso2":"GE","n":"Georgia","r":"Europe & Central Asia","cur":"GEL","sym":"","inf":3.8692,"lend":15.9121,"real":6.72,"unemp":12.097,"life":74.657,"a65":15.9913,"gdp":9691.5347,"gr":7.4616,"urb":61.1781,"net":83.7986,"tax":24.2582,"pop":3935766,"pol":2.75,"dep":10.59,"y10":3.92,"yr":2025,"dpst":10.5921,"px":"pol,y10","real_policy":-1.12},{"i3":"DEU","iso2":"DE","n":"Germany","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":2.8,"lend":6.65,"real":-0.3,"unemp":3.711,"life":80.7927,"a65":23.7032,"gdp":60496.4351,"gr":0.2396,"urb":82.1382,"net":93.5,"tax":10.8908,"pop":83491249,"pol":2.5,"dep":2.5,"y10":2.6,"yr":2026,"dpst":null,"px":"lend","real_policy":-0.3,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"GHA","iso2":"GH","n":"Ghana","r":"Sub-Saharan Africa","cur":"GHS","sym":"","inf":14.2047,"lend":11.79,"real":-3.7,"unemp":2.979,"life":65.695,"a65":3.7877,"gdp":3257.1589,"gr":5.9544,"urb":58.9247,"net":72.1757,"tax":12.3931,"pop":35064272,"pol":8.38,"dep":10.5,"y10":11.75,"yr":2025,"dpst":10.5,"px":"lend,pol,y10","real_policy":-5.82},{"i3":"GRC","iso2":"GR","n":"Greece","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":2.4816,"lend":6.65,"real":0.63,"unemp":8.54,"life":81.839,"a65":24.3999,"gdp":26948.007,"gr":2.0731,"urb":79.2246,"net":86.2697,"tax":27.3811,"pop":10413962,"pol":2.5,"dep":3.11,"y10":4.14,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":0.02,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"GRD","iso2":"GD","n":"Grenada","r":"Latin America & Caribbean","cur":"XCD","sym":"$","inf":0.6103,"lend":6.8607,"real":0.34,"unemp":6.52,"life":75.367,"a65":12.6254,"gdp":12106.879,"gr":4.412,"urb":36.6708,"net":70.1616,"tax":15.92,"pop":117303,"pol":8.38,"dep":0.95,"y10":9.9,"yr":2025,"dpst":0.9507,"px":"pol,y10,unemp,tax","real_policy":7.77},{"i3":"GTM","iso2":"GT","n":"Guatemala","r":"Latin America & Caribbean","cur":"GTQ","sym":"Q","inf":1.4884,"lend":12.8533,"real":3.62,"unemp":2.604,"life":72.746,"a65":4.9633,"gdp":6598.1803,"gr":4.28,"urb":56.2972,"net":60.2214,"tax":11.63,"pop":18687881,"pol":8.38,"dep":5.11,"y10":9.9,"yr":2025,"dpst":5.105,"px":"pol,y10","real_policy":6.89},{"i3":"GIN","iso2":"GN","n":"Guinea","r":"Sub-Saharan Africa","cur":"GNF","sym":"Fr","inf":3.571,"lend":12.88,"real":-0.24,"unemp":5.163,"life":60.904,"a65":3.473,"gdp":1877.2541,"gr":7.4471,"urb":38.5165,"net":33.3047,"tax":12.68,"pop":15099727,"pol":8.38,"dep":3.33,"y10":11.75,"yr":2025,"dpst":3.325,"px":"pol,y10,tax","real_policy":4.81},{"i3":"GNB","iso2":"GW","n":"Guinea-Bissau","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":0.8749,"lend":5.29,"real":6.05,"unemp":2.673,"life":64.254,"a65":3.2372,"gdp":1123.7668,"gr":5.8181,"urb":46.651,"net":29.7774,"tax":8.3038,"pop":2249515,"pol":3.5,"dep":6.92,"y10":11.75,"yr":2025,"dpst":6.925,"px":"pol,y10","real_policy":2.63},{"i3":"GUY","iso2":"GY","n":"Guyana","r":"Latin America & Caribbean","cur":"GYD","sym":"$","inf":3.3298,"lend":8.2326,"real":-2.55,"unemp":11.962,"life":70.319,"a65":6.9807,"gdp":32413.7931,"gr":19.336,"urb":26.4914,"net":83.0008,"tax":15.92,"pop":835986,"pol":8.38,"dep":0.78,"y10":9.9,"yr":2025,"dpst":0.775,"px":"pol,y10,tax","real_policy":5.05},{"i3":"HTI","iso2":"HT","n":"Haiti","r":"Latin America & Caribbean","cur":"HTG","sym":"G","inf":28.6428,"lend":13.0083,"real":-24.36,"unemp":14.944,"life":65.119,"a65":4.7917,"gdp":2694.1897,"gr":-2.7129,"urb":55.6149,"net":47.8614,"tax":15.92,"pop":11906095,"pol":8.38,"dep":4.28,"y10":9.9,"yr":2025,"dpst":4.2808,"px":"pol,y10,tax","real_policy":-20.26},{"i3":"HND","iso2":"HN","n":"Honduras","r":"Latin America & Caribbean","cur":"HNL","sym":"L","inf":4.5966,"lend":18.5835,"real":7.84,"unemp":4.92,"life":73.044,"a65":4.5421,"gdp":3598.2145,"gr":3.7514,"urb":59.2517,"net":58.6227,"tax":15.0661,"pop":11005850,"pol":8.38,"dep":12.44,"y10":9.9,"yr":2025,"dpst":12.4356,"px":"pol,y10","real_policy":3.78},{"i3":"HKG","iso2":"HK","n":"Hong Kong SAR, China","r":"East Asia & Pacific","cur":"HKD","sym":"$","inf":1.4363,"lend":5.1771,"real":-1.24,"unemp":2.799,"life":85.3927,"a65":23.6673,"gdp":56983.0663,"gr":3.4876,"urb":100,"net":95.7554,"tax":16.02,"pop":7498900,"pol":4.25,"dep":0.2,"y10":3.4,"yr":2025,"dpst":0.2008,"px":"y10,tax","real_policy":2.81},{"i3":"HUN","iso2":"HU","n":"Hungary","r":"Europe & Central Asia","cur":"HUF","sym":"Ft","inf":4.412,"lend":8.0115,"real":1.3,"unemp":4.521,"life":76.7244,"a65":21.1575,"gdp":25907.4743,"gr":0.5095,"urb":70.6937,"net":93.779,"tax":22.7431,"pop":9514251,"pol":6.5,"dep":5.71,"y10":7.0,"yr":2025,"dpst":5.709,"px":"","real_policy":2.09},{"i3":"ISL","iso2":"IS","n":"Iceland","r":"Europe & Central Asia","cur":"ISK","sym":"kr","inf":4.0909,"lend":11.008,"real":-0.98,"unemp":3.625,"life":82.8098,"a65":15.977,"gdp":98323.485,"gr":1.2795,"urb":94.2179,"net":98.2092,"tax":23.1575,"pop":392404,"pol":8.0,"dep":3.11,"y10":6.81,"yr":2025,"dpst":null,"px":"dep","real_policy":3.91},{"i3":"IND","iso2":"IN","n":"India","r":"South Asia","cur":"INR","sym":"₹","inf":6.1,"lend":8.5671,"real":0.4,"unemp":4.219,"life":72.235,"a65":7.3766,"gdp":2702.4799,"gr":7.5667,"urb":35.6892,"net":70,"tax":6.9337,"pop":1463865525,"pol":5.5,"dep":6.5,"y10":6.5,"yr":2026,"dpst":null,"px":"","real_policy":-0.6},{"i3":"IDN","iso2":"ID","n":"Indonesia","r":"East Asia & Pacific","cur":"IDR","sym":"Rp","inf":1.9133,"lend":8.5016,"real":3.59,"unemp":3.237,"life":71.288,"a65":7.5428,"gdp":5059.626,"gr":5.1081,"urb":59.3929,"net":72.7808,"tax":11.06,"pop":285721236,"pol":5.75,"dep":5.5,"y10":6.6,"yr":2025,"dpst":5.4075,"px":"","real_policy":3.84},{"i3":"IRN","iso2":"IR","n":"Iran, Islamic Rep.","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"IRR","sym":"","inf":42.1712,"lend":18.0,"real":-29.37,"unemp":8.301,"life":77.854,"a65":8.5811,"gdp":3924.3802,"gr":-2.826,"urb":77.3762,"net":85.3404,"tax":7.36,"pop":92417681,"pol":4.6,"dep":12.8,"y10":5.04,"yr":2025,"dpst":12.8,"px":"pol,y10","real_policy":-37.57},{"i3":"IRQ","iso2":"IQ","n":"Iraq","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"IQD","sym":"","inf":0.3035,"lend":12.29,"real":4.56,"unemp":15.485,"life":72.424,"a65":3.4492,"gdp":5409.679,"gr":-2.1557,"urb":69.9397,"net":81.4745,"tax":1.3446,"pop":47020774,"pol":4.6,"dep":4.86,"y10":5.04,"yr":2025,"dpst":4.8567,"px":"pol,y10","real_policy":4.3},{"i3":"IRL","iso2":"IE","n":"Ireland","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":2.2104,"lend":6.65,"real":0.9,"unemp":4.632,"life":83.0098,"a65":16.2081,"gdp":131592.4625,"gr":12.3376,"urb":64.5876,"net":97.1877,"tax":17.942,"pop":5484367,"pol":2.5,"dep":3.11,"y10":3.46,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":0.29,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"ISR","iso2":"IL","n":"Israel","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"ILS","sym":"₪","inf":3.0414,"lend":2.9582,"real":0.96,"unemp":3.489,"life":83.1976,"a65":12.6916,"gdp":60336.8478,"gr":2.9311,"urb":91.5783,"net":88.1824,"tax":23.2419,"pop":10122800,"pol":4.5,"dep":4.0,"y10":4.6,"yr":2025,"dpst":0.4356,"px":"","real_policy":1.46},{"i3":"ITA","iso2":"IT","n":"Italy","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":5.5,"lend":4.8925,"real":-2.39,"unemp":6.391,"life":83.9512,"a65":25.0981,"gdp":43308.6403,"gr":0.5396,"urb":69.6809,"net":89.2207,"tax":25.6045,"pop":58915656,"pol":2.5,"dep":3.11,"y10":3.8,"yr":2026,"dpst":null,"px":"dep","real_policy":-3.0,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"JAM","iso2":"JM","n":"Jamaica","r":"Latin America & Caribbean","cur":"JMD","sym":"$","inf":4.0046,"lend":12.1412,"real":1.16,"unemp":3.286,"life":71.606,"a65":8.5791,"gdp":8002.921,"gr":0.0816,"urb":59.4254,"net":90.1087,"tax":23.6737,"pop":2837077,"pol":8.38,"dep":5.16,"y10":9.9,"yr":2025,"dpst":5.1647,"px":"pol,y10","real_policy":4.38},{"i3":"JPN","iso2":"JP","n":"Japan","r":"East Asia & Pacific","cur":"JPY","sym":"¥","inf":2.5,"lend":0.99,"real":-2.3,"unemp":2.451,"life":84.0363,"a65":29.9941,"gdp":35951.045,"gr":1.1931,"urb":92.3001,"net":85.5415,"tax":16.02,"pop":123366734,"pol":1.25,"dep":0.2,"y10":1.6,"yr":2026,"dpst":0.3207,"px":"tax","real_policy":-1.25},{"i3":"JOR","iso2":"JO","n":"Jordan","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"JOD","sym":"","inf":1.7665,"lend":8.0958,"real":3.7,"unemp":16.535,"life":77.981,"a65":4.7536,"gdp":5347.7773,"gr":2.8266,"urb":93.2085,"net":95.6224,"tax":15.5196,"pop":11520684,"pol":6.0,"dep":5.47,"y10":9.48,"yr":2025,"dpst":5.4742,"px":"","real_policy":4.23},{"i3":"KAZ","iso2":"KZ","n":"Kazakhstan","r":"Europe & Central Asia","cur":"KZT","sym":"","inf":11.3789,"lend":6.65,"real":-8.27,"unemp":4.771,"life":74.531,"a65":9.0027,"gdp":14692.1332,"gr":6.5,"urb":62.3856,"net":93.3917,"tax":11.8925,"pop":20843754,"pol":15.75,"dep":3.11,"y10":13.78,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":4.37},{"i3":"KEN","iso2":"KE","n":"Kenya","r":"Sub-Saharan Africa","cur":"KES","sym":"KSh","inf":4.0693,"lend":16.5931,"real":3.93,"unemp":5.449,"life":63.834,"a65":3.021,"gdp":2362.8609,"gr":4.6326,"urb":32.2121,"net":34.9762,"tax":14.0631,"pop":57532493,"pol":9.75,"dep":8.0,"y10":13.0,"yr":2025,"dpst":11.9823,"px":"","real_policy":5.68},{"i3":"KIR","iso2":"KI","n":"Kiribati","r":"East Asia & Pacific","cur":"AUD","sym":"$","inf":6.5113,"lend":5.5,"real":-4.87,"unemp":2.8,"life":66.6,"a65":4.3751,"gdp":2558.6664,"gr":4.2216,"urb":63.3851,"net":89.4403,"tax":17.5319,"pop":136488,"pol":3.0,"dep":1.64,"y10":3.4,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10,unemp","real_policy":-3.51},{"i3":"KOR","iso2":"KR","n":"Korea, Rep.","r":"East Asia & Pacific","cur":"KRW","sym":"₩","inf":2.1231,"lend":4.1925,"real":0.68,"unemp":2.683,"life":83.6293,"a65":20.3304,"gdp":36226.9664,"gr":1.007,"urb":81.174,"net":97.8956,"tax":13.2937,"pop":51684564,"pol":2.5,"dep":2.8,"y10":3.0,"yr":2025,"dpst":2.7342,"px":"","real_policy":0.38},{"i3":"XKX","iso2":"XK","n":"Kosovo","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":3.8595,"lend":6.6541,"real":-2.55,"unemp":5.58,"life":78.222,"a65":10.51,"gdp":7899.4184,"gr":3.5922,"urb":50.9261,"net":89.443,"tax":20.99,"pop":1576876,"pol":2.75,"dep":1.31,"y10":3.92,"yr":2025,"dpst":1.3099,"px":"pol,y10,unemp,tax","real_policy":-1.11},{"i3":"KWT","iso2":"KW","n":"Kuwait","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"KWD","sym":"","inf":2.362,"lend":5.0309,"real":0.26,"unemp":2.181,"life":84.5805,"a65":3.1749,"gdp":32312.312,"gr":2.7318,"urb":100,"net":100,"tax":11.14,"pop":4865298,"pol":3.5,"dep":2.62,"y10":5.04,"yr":2025,"dpst":2.6194,"px":"y10,tax","real_policy":1.14},{"i3":"KGZ","iso2":"KG","n":"Kyrgyz Republic","r":"Europe & Central Asia","cur":"KGS","sym":"","inf":8.215,"lend":19.7836,"real":-6.54,"unemp":3.526,"life":72.4,"a65":5.9656,"gdp":3080.9689,"gr":11.096,"urb":34.7464,"net":92.0286,"tax":19.6153,"pop":7343064,"pol":2.75,"dep":1.67,"y10":3.92,"yr":2025,"dpst":1.6729,"px":"pol,y10","real_policy":-5.46},{"i3":"LAO","iso2":"LA","n":"Lao PDR","r":"East Asia & Pacific","cur":"LAK","sym":"","inf":7.7423,"lend":22.61,"real":-4.74,"unemp":1.187,"life":69.225,"a65":4.8081,"gdp":2324.7635,"gr":4.5376,"urb":40.313,"net":65.5927,"tax":12.1129,"pop":7873046,"pol":3.0,"dep":3.0,"y10":3.4,"yr":2025,"dpst":null,"px":"pol,y10","real_policy":-4.74},{"i3":"LVA","iso2":"LV","n":"Latvia","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":3.7458,"lend":6.65,"real":-0.64,"unemp":6.568,"life":76.4293,"a65":22.1951,"gdp":26311.9731,"gr":2.1379,"urb":68.6326,"net":92.7076,"tax":17.647,"pop":1847785,"pol":2.5,"dep":3.11,"y10":3.92,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10","real_policy":-1.25,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"LBN","iso2":"LB","n":"Lebanon","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"LBP","sym":"","inf":14.5976,"lend":10.5133,"real":-4.9,"unemp":10.985,"life":77.945,"a65":10.443,"gdp":4473.2713,"gr":-7.0799,"urb":90.9602,"net":80.634,"tax":11.1389,"pop":5849421,"pol":4.6,"dep":9.7,"y10":5.04,"yr":2025,"dpst":9.6967,"px":"pol,y10","real_policy":-10.0},{"i3":"LSO","iso2":"LS","n":"Lesotho","r":"Sub-Saharan Africa","cur":"LSL","sym":"L","inf":4.2701,"lend":11.2083,"real":-1.81,"unemp":16.315,"life":57.798,"a65":3.8805,"gdp":1088.9628,"gr":1.9826,"urb":44.6696,"net":51.7966,"tax":35.4195,"pop":2363325,"pol":8.38,"dep":2.46,"y10":11.75,"yr":2025,"dpst":2.4602,"px":"pol,y10","real_policy":4.11},{"i3":"LBR","iso2":"LR","n":"Liberia","r":"Sub-Saharan Africa","cur":"LRD","sym":"$","inf":8.3156,"lend":12.9942,"real":-4.52,"unemp":2.884,"life":62.324,"a65":3.3349,"gdp":915.329,"gr":5.0166,"urb":56.082,"net":32.2336,"tax":12.68,"pop":5731206,"pol":8.38,"dep":3.8,"y10":11.75,"yr":2025,"dpst":3.7975,"px":"pol,y10,tax","real_policy":0.06},{"i3":"LBY","iso2":"LY","n":"Libya","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"LYD","sym":"","inf":1.8417,"lend":6.0,"real":0.66,"unemp":18.758,"life":71.121,"a65":5.1916,"gdp":6448.8242,"gr":13.3717,"urb":87.9112,"net":81.9545,"tax":11.14,"pop":7458555,"pol":4.6,"dep":2.5,"y10":5.04,"yr":2025,"dpst":null,"px":"pol,y10,tax","real_policy":2.76},{"i3":"LTU","iso2":"LT","n":"Lithuania","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":3.7913,"lend":6.65,"real":-0.68,"unemp":6.731,"life":77.1951,"a65":20.7219,"gdp":32958.6706,"gr":2.9201,"urb":69.0816,"net":89.1612,"tax":21.8686,"pop":2888774,"pol":2.5,"dep":3.11,"y10":4.25,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":-1.29,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"LUX","iso2":"LU","n":"Luxembourg","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":2.2572,"lend":6.65,"real":0.85,"unemp":6.343,"life":83.1951,"a65":15.8124,"gdp":147252.1791,"gr":0.6379,"urb":94.8842,"net":99.129,"tax":28.6369,"pop":686970,"pol":2.5,"dep":3.11,"y10":3.92,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10","real_policy":0.24,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"MAC","iso2":"MO","n":"Macao SAR, China","r":"East Asia & Pacific","cur":"MOP","sym":"P","inf":0.3333,"lend":5.4511,"real":-0.01,"unemp":2.347,"life":83.3317,"a65":15.0948,"gdp":75901.7461,"gr":4.6711,"urb":100,"net":89.8264,"tax":27.4162,"pop":685900,"pol":4.25,"dep":0.32,"y10":3.4,"yr":2025,"dpst":0.3216,"px":"pol,y10","real_policy":3.92},{"i3":"MDG","iso2":"MG","n":"Madagascar","r":"Sub-Saharan Africa","cur":"MGA","sym":"Ar","inf":8.0505,"lend":60,"real":4.03,"unemp":3.041,"life":63.835,"a65":3.4729,"gdp":599.2653,"gr":3.0026,"urb":32.9017,"net":18.6779,"tax":10.9447,"pop":32740678,"pol":8.38,"dep":12.08,"y10":11.75,"yr":2025,"dpst":12.0767,"px":"pol,y10","real_policy":0.33},{"i3":"MWI","iso2":"MW","n":"Malawi","r":"Sub-Saharan Africa","cur":"MWK","sym":"MK","inf":28.3703,"lend":37.0642,"real":-22.7,"unemp":5.072,"life":67.561,"a65":2.5886,"gdp":671.5068,"gr":1.8852,"urb":17.595,"net":18.9616,"tax":15.5978,"pop":22216120,"pol":8.38,"dep":5.67,"y10":11.75,"yr":2025,"dpst":null,"px":"dep,pol,y10","real_policy":-19.99},{"i3":"MYS","iso2":"MY","n":"Malaysia","r":"East Asia & Pacific","cur":"MYR","sym":"RM","inf":1.3806,"lend":4.8247,"real":1.62,"unemp":3.764,"life":76.821,"a65":8.0332,"gdp":13124.5554,"gr":5.1713,"urb":77.3949,"net":98.0206,"tax":12.4305,"pop":35977838,"pol":2.75,"dep":3.0,"y10":3.7,"yr":2025,"dpst":2.4218,"px":"","real_policy":1.37},{"i3":"MDV","iso2":"MV","n":"Maldives","r":"South Asia","cur":"MVR","sym":"","inf":4.0058,"lend":11.6316,"real":-0.46,"unemp":4.514,"life":81.285,"a65":4.9582,"gdp":14614.7208,"gr":6.3109,"urb":42.5062,"net":85.24,"tax":19.4532,"pop":529676,"pol":6.75,"dep":3.55,"y10":9.5,"yr":2025,"dpst":3.553,"px":"pol,y10","real_policy":2.74},{"i3":"MLI","iso2":"ML","n":"Mali","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":3.2782,"lend":5.29,"real":3.64,"unemp":2.831,"life":60.675,"a65":2.3631,"gdp":1193.276,"gr":5.5995,"urb":32.2127,"net":36.8015,"tax":11.952,"pop":25198821,"pol":3.5,"dep":6.92,"y10":11.75,"yr":2025,"dpst":6.925,"px":"pol,y10","real_policy":0.22},{"i3":"MLT","iso2":"MT","n":"Malta","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"EUR","sym":"","inf":2.3635,"lend":4.71,"real":1.79,"unemp":2.896,"life":82.9561,"a65":20.5408,"gdp":47906.9,"gr":3.9616,"urb":95.6806,"net":93.8603,"tax":24.0778,"pop":579704,"pol":2.5,"dep":4.15,"y10":4.23,"yr":2025,"dpst":null,"px":"dep","real_policy":0.14,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"MRT","iso2":"MR","n":"Mauritania","r":"Sub-Saharan Africa","cur":"MRU","sym":"UM","inf":1.548,"lend":17.0,"real":4.12,"unemp":10.319,"life":68.713,"a65":3.2467,"gdp":2197.5105,"gr":4.0289,"urb":61.4888,"net":45.7794,"tax":12.68,"pop":5315065,"pol":8.38,"dep":5.67,"y10":11.75,"yr":2025,"dpst":5.6692,"px":"pol,y10,tax","real_policy":6.83},{"i3":"MUS","iso2":"MU","n":"Mauritius","r":"Sub-Saharan Africa","cur":"MUR","sym":"","inf":3.6736,"lend":9,"real":0.87,"unemp":5.635,"life":73.789,"a65":14.1146,"gdp":12991.2936,"gr":3.1516,"urb":39.037,"net":73.3079,"tax":20.5321,"pop":1243741,"pol":5.0,"dep":4.54,"y10":5.72,"yr":2025,"dpst":4.5375,"px":"","real_policy":1.33},{"i3":"MEX","iso2":"MX","n":"Mexico","r":"Latin America & Caribbean","cur":"MXN","sym":"MX$","inf":3.8096,"lend":8.7858,"real":5.19,"unemp":2.673,"life":75.264,"a65":8.5214,"gdp":13889.234,"gr":0.5617,"urb":80.0409,"net":83.1223,"tax":14.8241,"pop":131946900,"pol":6.5,"dep":9.0,"y10":9.3,"yr":2025,"dpst":2.5467,"px":"","real_policy":2.69,"pol_date":"2026-11-05","pol_instrument":"Overnight interbank target in force on the audit date; announced 6.25% takes effect 6 November","pol_source":"https://www.banxico.org.mx/publications-and-press/announcements-of-monetary-policy-decisions/%7B2E04D4F1-397A-2B77-F666-252D80D8EC69%7D.pdf"},{"i3":"FSM","iso2":"FM","n":"Micronesia, Fed. Sts.","r":"East Asia & Pacific","cur":"USD","sym":"$","inf":5.4087,"lend":12.62,"real":-5.37,"unemp":2.8,"life":67.357,"a65":6.183,"gdp":4414.0074,"gr":1.0626,"urb":22.4809,"net":39.5236,"tax":7.0312,"pop":113683,"pol":4.0,"dep":0.04,"y10":3.4,"yr":2025,"dpst":0.04,"px":"pol,y10,unemp","real_policy":-1.41},{"i3":"MDA","iso2":"MD","n":"Moldova","r":"Europe & Central Asia","cur":"MDL","sym":"L","inf":7.759,"lend":8.9853,"real":-3.0,"unemp":1.505,"life":71.332,"a65":16.8577,"gdp":8621.7172,"gr":2.4165,"urb":43.7336,"net":77.3688,"tax":18.7906,"pop":2360527,"pol":2.75,"dep":4.76,"y10":3.92,"yr":2025,"dpst":4.7573,"px":"pol,y10","real_policy":-5.01},{"i3":"MNG","iso2":"MN","n":"Mongolia","r":"East Asia & Pacific","cur":"MNT","sym":"","inf":8.6054,"lend":16.0068,"real":-2.01,"unemp":5.233,"life":72.398,"a65":5.4311,"gdp":7108.2274,"gr":6.8439,"urb":71.1451,"net":85.1235,"tax":16.8549,"pop":3568978,"pol":3.0,"dep":6.6,"y10":3.4,"yr":2025,"dpst":6.5997,"px":"pol,y10","real_policy":-5.61},{"i3":"MNE","iso2":"ME","n":"Montenegro","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":3.8992,"lend":6.3183,"real":-3.63,"unemp":13.572,"life":77.8902,"a65":18.294,"gdp":14816.838,"gr":2.7446,"urb":65.6085,"net":88.8826,"tax":20.99,"pop":623129,"pol":2.75,"dep":0.27,"y10":3.92,"yr":2025,"dpst":0.27,"px":"pol,y10,tax","real_policy":-1.15},{"i3":"MAR","iso2":"MA","n":"Morocco","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"MAD","sym":"","inf":0.7019,"lend":7.0,"real":1.98,"unemp":9,"life":75.493,"a65":8.4503,"gdp":4672.4683,"gr":4.5952,"urb":63.1279,"net":91.2,"tax":22.6813,"pop":38430770,"pol":2.25,"dep":2.68,"y10":3.78,"yr":2025,"dpst":2.6842,"px":"lend","real_policy":1.55},{"i3":"MOZ","iso2":"MZ","n":"Mozambique","r":"Sub-Saharan Africa","cur":"MZN","sym":"MT","inf":4.3685,"lend":17.5333,"real":1.4,"unemp":6.628,"life":63.797,"a65":2.7339,"gdp":626.9144,"gr":-0.5235,"urb":37.2078,"net":20.5273,"tax":21.8459,"pop":35631653,"pol":8.38,"dep":5.77,"y10":11.75,"yr":2025,"dpst":5.7708,"px":"pol,y10","real_policy":4.01},{"i3":"MMR","iso2":"MM","n":"Myanmar","r":"East Asia & Pacific","cur":"MMK","sym":"Ks","inf":8.8251,"lend":14.8333,"real":-3.0,"unemp":3.047,"life":67.095,"a65":7.5222,"gdp":1488.8753,"gr":-2.0118,"urb":30.5837,"net":45.4477,"tax":6.0177,"pop":54850648,"pol":3.0,"dep":5.83,"y10":3.4,"yr":2025,"dpst":5.8333,"px":"pol,y10","real_policy":-5.83},{"i3":"NAM","iso2":"NA","n":"Namibia","r":"Sub-Saharan Africa","cur":"NAD","sym":"$","inf":3.5107,"lend":10.9566,"real":1.87,"unemp":19.291,"life":67.516,"a65":3.793,"gdp":4875.9256,"gr":1.7302,"urb":50.8667,"net":64.8746,"tax":33.8715,"pop":3092816,"pol":7.0,"dep":5.38,"y10":9.92,"yr":2025,"dpst":5.3771,"px":"","real_policy":3.49},{"i3":"NPL","iso2":"NP","n":"Nepal","r":"South Asia","cur":"NPR","sym":"Rs","inf":2.6533,"lend":11.24,"real":3.85,"unemp":10.465,"life":70.636,"a65":6.6242,"gdp":1535.8778,"gr":4.4307,"urb":66.9994,"net":46.3219,"tax":13.9449,"pop":29618118,"pol":5.0,"dep":6.5,"y10":8.0,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":2.35},{"i3":"NLD","iso2":"NL","n":"Netherlands","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":3.2036,"lend":1.5,"real":-0.76,"unemp":3.874,"life":81.9659,"a65":20.8688,"gdp":73683.9171,"gr":1.7846,"urb":95.9386,"net":97.0068,"tax":25.2759,"pop":18087633,"pol":2.5,"dep":2.44,"y10":3.39,"yr":2025,"dpst":null,"px":"","real_policy":-0.7,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"NZL","iso2":"NZ","n":"New Zealand","r":"East Asia & Pacific","cur":"NZD","sym":"NZ$","inf":2.8398,"lend":0,"real":0.66,"unemp":5.076,"life":82.0098,"a65":17.6093,"gdp":49591.0406,"gr":0.4629,"urb":83.9979,"net":93.5193,"tax":29.5208,"pop":5324700,"pol":3.0,"dep":3.5,"y10":4.4,"yr":2025,"dpst":3.945,"px":"","real_policy":0.16},{"i3":"NIC","iso2":"NI","n":"Nicaragua","r":"Latin America & Caribbean","cur":"NIO","sym":"C$","inf":2.0813,"lend":9.1561,"real":0.19,"unemp":5.04,"life":75.1,"a65":5.6976,"gdp":3173.3372,"gr":4.9235,"urb":59.4436,"net":61.3955,"tax":20.0901,"pop":7007502,"pol":8.38,"dep":2.27,"y10":9.9,"yr":2025,"dpst":2.2651,"px":"pol,y10","real_policy":6.3},{"i3":"NER","iso2":"NE","n":"Niger","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":-4.4547,"lend":5.29,"real":11.37,"unemp":0.394,"life":61.433,"a65":2.618,"gdp":775.3536,"gr":7.0078,"urb":18.3741,"net":15.5576,"tax":12.68,"pop":27917831,"pol":3.5,"dep":6.92,"y10":11.75,"yr":2025,"dpst":6.925,"px":"pol,y10,tax","real_policy":7.95},{"i3":"NGA","iso2":"NG","n":"Nigeria","r":"Sub-Saharan Africa","cur":"NGN","sym":"₦","inf":23.0101,"lend":18.4536,"real":-4.01,"unemp":3.064,"life":54.635,"a65":3.0695,"gdp":1224.2541,"gr":4.0134,"urb":63.7754,"net":41.2114,"tax":12.68,"pop":237527782,"pol":27.5,"dep":19.0,"y10":19.0,"yr":2025,"dpst":11.2713,"px":"tax","real_policy":4.49},{"i3":"MKD","iso2":"MK","n":"North Macedonia","r":"Europe & Central Asia","cur":"MKD","sym":"den","inf":4.0725,"lend":5.4159,"real":-1.35,"unemp":12.256,"life":76.6166,"a65":18.5237,"gdp":10489.9255,"gr":3.4871,"urb":62.891,"net":93.1,"tax":18.7571,"pop":1820909,"pol":4.25,"dep":2.72,"y10":3.92,"yr":2025,"dpst":2.7232,"px":"y10","real_policy":0.18},{"i3":"NOR","iso2":"NO","n":"Norway","r":"Europe & Central Asia","cur":"NOK","sym":"kr","inf":3.0397,"lend":5.8775,"real":0.46,"unemp":4.637,"life":83.161,"a65":19.0802,"gdp":94594.193,"gr":1.0853,"urb":83.5706,"net":99,"tax":24.5425,"pop":5610870,"pol":4.25,"dep":3.5,"y10":3.6,"yr":2025,"dpst":3.205,"px":"","real_policy":1.21},{"i3":"OMN","iso2":"OM","n":"Oman","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"OMR","sym":"","inf":0.9677,"lend":5.4978,"real":3.18,"unemp":3.251,"life":80.246,"a65":2.687,"gdp":19947.3966,"gr":2.3979,"urb":79.4781,"net":95.2517,"tax":11.14,"pop":5494691,"pol":4.5,"dep":4.15,"y10":5.04,"yr":2025,"dpst":4.1515,"px":"pol,y10,tax","real_policy":3.53},{"i3":"PAK","iso2":"PK","n":"Pakistan","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"PKR","sym":"₨","inf":3.5456,"lend":8.666,"real":5.45,"unemp":5.42,"life":67.799,"a65":4.3619,"gdp":1595.9091,"gr":3.6984,"urb":39.5256,"net":57.253,"tax":11.14,"pop":255219554,"pol":11.0,"dep":9.0,"y10":12.0,"yr":2025,"dpst":5.7515,"px":"tax","real_policy":7.45},{"i3":"PLW","iso2":"PW","n":"Palau","r":"East Asia & Pacific","cur":"USD","sym":"$","inf":-0.4184,"lend":5.5,"real":2.06,"unemp":2.8,"life":69.383,"a65":11.833,"gdp":19532.3558,"gr":6.2864,"urb":79.2836,"net":83.9255,"tax":18.0813,"pop":17663,"pol":4.0,"dep":1.64,"y10":3.4,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10,unemp","real_policy":4.42},{"i3":"PAN","iso2":"PA","n":"Panama","r":"Latin America & Caribbean","cur":"PAB","sym":"B/.","inf":-0.188,"lend":6.9075,"real":2.99,"unemp":8.36,"life":79.775,"a65":9.657,"gdp":19789.7309,"gr":4.3503,"urb":66.1501,"net":72.7715,"tax":7.1776,"pop":4571189,"pol":4.0,"dep":2.8,"y10":9.9,"yr":2025,"dpst":null,"px":"pol,y10","real_policy":4.19},{"i3":"PNG","iso2":"PG","n":"Papua New Guinea","r":"East Asia & Pacific","cur":"PGK","sym":"K","inf":4.4214,"lend":8.29,"real":-4.16,"unemp":2.571,"life":66.256,"a65":3.5881,"gdp":3019.5309,"gr":5.6379,"urb":15.7797,"net":18.8116,"tax":15.5435,"pop":10762817,"pol":3.0,"dep":0.26,"y10":3.4,"yr":2025,"dpst":0.2625,"px":"pol,y10","real_policy":-1.42},{"i3":"PRY","iso2":"PY","n":"Paraguay","r":"Latin America & Caribbean","cur":"PYG","sym":"","inf":4.0381,"lend":12.5097,"real":-0.62,"unemp":4.803,"life":73.982,"a65":6.7186,"gdp":7026.6191,"gr":6.6426,"urb":70.3898,"net":81.5781,"tax":11.3333,"pop":7013078,"pol":8.38,"dep":3.42,"y10":9.9,"yr":2025,"dpst":3.4244,"px":"pol,y10","real_policy":4.34},{"i3":"PER","iso2":"PE","n":"Peru","r":"Latin America & Caribbean","cur":"PEN","sym":"S/","inf":1.5313,"lend":12.5973,"real":2.97,"unemp":5.117,"life":77.941,"a65":9.4666,"gdp":9684.4117,"gr":3.4306,"urb":85.5963,"net":81.9571,"tax":15.9189,"pop":34576665,"pol":4.25,"dep":4.5,"y10":5.6,"yr":2025,"dpst":4.8211,"px":"","real_policy":2.72},{"i3":"PHL","iso2":"PH","n":"Philippines","r":"East Asia & Pacific","cur":"PHP","sym":"₱","inf":1.6587,"lend":7.0958,"real":2.84,"unemp":2.235,"life":69.946,"a65":5.724,"gdp":4170.7235,"gr":4.4024,"urb":55.7733,"net":67.263,"tax":14.3697,"pop":116786962,"pol":5.25,"dep":4.5,"y10":6.0,"yr":2025,"dpst":4.0837,"px":"","real_policy":3.59},{"i3":"POL","iso2":"PL","n":"Poland","r":"Europe & Central Asia","cur":"PLN","sym":"zł","inf":3.8142,"lend":6.65,"real":0.19,"unemp":2.976,"life":78.4098,"a65":20.7538,"gdp":28419.5777,"gr":3.5727,"urb":60.0853,"net":88.585,"tax":17.3897,"pop":36435861,"pol":4.75,"dep":4.0,"y10":5.5,"yr":2025,"dpst":null,"px":"lend","real_policy":0.94},{"i3":"PRT","iso2":"PT","n":"Portugal","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":2.336,"lend":6.65,"real":0.77,"unemp":6.164,"life":82.3829,"a65":24.9426,"gdp":32081.8106,"gr":1.8645,"urb":61.4953,"net":88.487,"tax":22.3473,"pop":10804871,"pol":2.5,"dep":3.11,"y10":3.73,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":0.16,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"QAT","iso2":"QA","n":"Qatar","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"QAR","sym":"","inf":1.2673,"lend":4.7539,"real":3.41,"unemp":0.13,"life":82.522,"a65":1.7008,"gdp":72524.9066,"gr":2.9017,"urb":99.3593,"net":98.0854,"tax":11.14,"pop":2972215,"pol":4.6,"dep":4.68,"y10":5.48,"yr":2025,"dpst":4.6799,"px":"tax","real_policy":3.33},{"i3":"ROU","iso2":"RO","n":"Romania","r":"Europe & Central Asia","cur":"RON","sym":"lei","inf":7.189,"lend":8.5216,"real":-1.96,"unemp":5.992,"life":76.4585,"a65":20.1384,"gdp":22537.9532,"gr":0.6778,"urb":52.1729,"net":91.2905,"tax":16.2064,"pop":19020271,"pol":6.5,"dep":5.23,"y10":6.8,"yr":2025,"dpst":5.226,"px":"","real_policy":-0.69},{"i3":"RUS","iso2":"RU","n":"Russian Federation","r":"Europe & Central Asia","cur":"RUB","sym":"₽","inf":6.9,"lend":17.0925,"real":9.1,"unemp":2.133,"life":73.4405,"a65":17.7918,"gdp":17546.6094,"gr":1.0012,"urb":75.2507,"net":94.365,"tax":10.8719,"pop":143513328,"pol":14.0,"dep":16.0,"y10":14.0,"yr":2026,"dpst":14.6192,"px":"","real_policy":7.1},{"i3":"RWA","iso2":"RW","n":"Rwanda","r":"Sub-Saharan Africa","cur":"RWF","sym":"Fr","inf":5.913,"lend":16.0167,"real":4.42,"unemp":11.363,"life":68.017,"a65":4.0242,"gdp":1123.7387,"gr":9.3758,"urb":30.9134,"net":31.7033,"tax":12.6925,"pop":14569341,"pol":8.38,"dep":10.33,"y10":11.75,"yr":2025,"dpst":10.3308,"px":"pol,y10","real_policy":2.47},{"i3":"WSM","iso2":"WS","n":"Samoa","r":"East Asia & Pacific","cur":"WST","sym":"T","inf":2.212,"lend":8.3858,"real":-0.63,"unemp":4.996,"life":71.826,"a65":6.0689,"gdp":5872.7833,"gr":4.2044,"urb":17.5064,"net":84.64,"tax":23.9563,"pop":219306,"pol":3.0,"dep":1.58,"y10":3.4,"yr":2025,"dpst":1.5823,"px":"pol,y10,net","real_policy":0.79},{"i3":"SMR","iso2":"SM","n":"San Marino","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":2.2952,"lend":4.6158,"real":-0.75,"unemp":5.58,"life":85.817,"a65":23.1484,"gdp":59871.3288,"gr":0.4019,"urb":97.187,"net":97.3522,"tax":17.2694,"pop":34109,"pol":2.75,"dep":1.55,"y10":3.92,"yr":2025,"dpst":1.5473,"px":"pol,y10,unemp","real_policy":0.45},{"i3":"STP","iso2":"ST","n":"Sao Tome and Principe","r":"Sub-Saharan Africa","cur":"STN","sym":"Db","inf":11.0474,"lend":17.7439,"real":-8.68,"unemp":9.132,"life":69.905,"a65":3.9446,"gdp":4084.4006,"gr":1.0285,"urb":69.1722,"net":59.1176,"tax":12.68,"pop":240254,"pol":8.38,"dep":2.37,"y10":11.75,"yr":2025,"dpst":2.3662,"px":"pol,y10,tax","real_policy":-2.67},{"i3":"SAU","iso2":"SA","n":"Saudi Arabia","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"SAR","sym":"SR","inf":2.0356,"lend":7.0,"real":2.46,"unemp":3.038,"life":78.982,"a65":3.0568,"gdp":34536.6555,"gr":4.5025,"urb":84.6123,"net":100,"tax":8.0912,"pop":36973555,"pol":5.0,"dep":4.5,"y10":4.6,"yr":2025,"dpst":null,"px":"lend","real_policy":2.96},{"i3":"SEN","iso2":"SN","n":"Senegal","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":1.459,"lend":5.29,"real":5.46,"unemp":2.735,"life":68.924,"a65":3.6462,"gdp":1954.7117,"gr":6.6823,"urb":55.7672,"net":60.1178,"tax":19.5371,"pop":18931966,"pol":3.5,"dep":6.92,"y10":11.75,"yr":2025,"dpst":6.925,"px":"pol,y10","real_policy":2.04},{"i3":"SRB","iso2":"RS","n":"Serbia","r":"Europe & Central Asia","cur":"RSD","sym":"","inf":3.8904,"lend":4.76,"real":7.31,"unemp":7.123,"life":75.9683,"a65":23.0504,"gdp":15262.0464,"gr":2.0304,"urb":62.638,"net":87.6907,"tax":23.893,"pop":6549143,"pol":5.75,"dep":11.2,"y10":5.58,"yr":2025,"dpst":null,"px":"","real_policy":1.86},{"i3":"SYC","iso2":"SC","n":"Seychelles","r":"Sub-Saharan Africa","cur":"SCR","sym":"","inf":0.2976,"lend":9.8522,"real":2.17,"unemp":5.16,"life":76.2951,"a65":8.7454,"gdp":19449.3836,"gr":5.798,"urb":45.4828,"net":87.818,"tax":22.08,"pop":122730,"pol":8.38,"dep":2.47,"y10":11.75,"yr":2025,"dpst":2.4695,"px":"pol,y10,unemp","real_policy":8.08},{"i3":"SLE","iso2":"SL","n":"Sierra Leone","r":"Sub-Saharan Africa","cur":"SLE","sym":"Le","inf":7.4875,"lend":21.4352,"real":-0.45,"unemp":3.15,"life":61.964,"a65":3.2836,"gdp":846.2962,"gr":4.6087,"urb":45.9268,"net":25.105,"tax":12.68,"pop":8819794,"pol":8.38,"dep":7.04,"y10":11.75,"yr":2025,"dpst":7.0353,"px":"pol,y10,tax","real_policy":0.89},{"i3":"SGP","iso2":"SG","n":"Singapore","r":"East Asia & Pacific","cur":"SGD","sym":"S$","inf":0.903,"lend":5.25,"real":1.6,"unemp":2.818,"life":83.3463,"a65":14.211,"gdp":98813.9788,"gr":5.0259,"urb":100,"net":94.3776,"tax":13.5603,"pop":6111175,"pol":2.0,"dep":2.5,"y10":2.4,"yr":2025,"dpst":0.1217,"px":"","real_policy":1.1},{"i3":"SVK","iso2":"SK","n":"Slovak Republic","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":4.0004,"lend":6.65,"real":-0.89,"unemp":5.359,"life":78.3707,"a65":19.0363,"gdp":28543.6653,"gr":0.8074,"urb":53.194,"net":89.8251,"tax":19.1423,"pop":5413813,"pol":2.5,"dep":3.11,"y10":4.23,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":-1.5,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"SVN","iso2":"SI","n":"Slovenia","r":"Europe & Central Asia","cur":"EUR","sym":"","inf":2.3742,"lend":6.65,"real":0.74,"unemp":3.175,"life":82.2854,"a65":22.2111,"gdp":37376.2216,"gr":1.0599,"urb":55.9907,"net":90.7636,"tax":20.9851,"pop":2130986,"pol":2.5,"dep":3.11,"y10":3.84,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":0.13,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"SLB","iso2":"SB","n":"Solomon Islands","r":"East Asia & Pacific","cur":"SBD","sym":"$","inf":3.3646,"lend":5.1757,"real":-2.95,"unemp":1.431,"life":70.694,"a65":3.6687,"gdp":2086.1896,"gr":3.6172,"urb":31.3093,"net":29.0407,"tax":23.2738,"pop":838645,"pol":3.0,"dep":0.41,"y10":3.4,"yr":2025,"dpst":0.4076,"px":"pol,y10","real_policy":-0.36},{"i3":"ZAF","iso2":"ZA","n":"South Africa","r":"Sub-Saharan Africa","cur":"ZAR","sym":"R","inf":3.2055,"lend":10.6875,"real":4.29,"unemp":32.391,"life":66.312,"a65":6.885,"gdp":6597.7145,"gr":1.1146,"urb":63.8154,"net":78.3576,"tax":25.8776,"pop":64747319,"pol":7.0,"dep":7.5,"y10":10.5,"yr":2025,"dpst":7.4767,"px":"","real_policy":3.79},{"i3":"SSD","iso2":"SS","n":"South Sudan","r":"Sub-Saharan Africa","cur":"SSP","sym":"","inf":91.4408,"lend":14.2916,"real":-91.36,"unemp":12.374,"life":57.738,"a65":3.0753,"gdp":1383.9,"gr":4.61,"urb":21.6844,"net":6.671,"tax":12.68,"pop":12188788,"pol":8.38,"dep":0.08,"y10":11.75,"yr":2025,"dpst":0.0831,"px":"pol,y10,gdp,gr,tax","real_policy":-83.06},{"i3":"ESP","iso2":"ES","n":"Spain","r":"Europe & Central Asia","cur":"EUR","sym":"€","inf":2.6733,"lend":6.65,"real":0.44,"unemp":10.376,"life":83.8878,"a65":21.6421,"gdp":38627.2472,"gr":2.825,"urb":80.5149,"net":95.7575,"tax":14.9344,"pop":49355143,"pol":2.5,"dep":3.11,"y10":3.3,"yr":2025,"dpst":null,"px":"lend,dep","real_policy":-0.17,"pol_date":"2026-09-16","pol_instrument":"ECB deposit facility","pol_source":"https://www.ecb.europa.eu/stats/policy_and_exchange_rates/key_ecb_interest_rates/html/index.en.html"},{"i3":"LKA","iso2":"LK","n":"Sri Lanka","r":"South Asia","cur":"LKR","sym":"Rs","inf":-4.7639,"lend":11.2442,"real":13.76,"unemp":4.005,"life":77.672,"a65":12.4747,"gdp":5002.079,"gr":4.9534,"urb":20.4501,"net":54.59,"tax":9.8789,"pop":21756000,"pol":8.0,"dep":9.0,"y10":11.0,"yr":2025,"dpst":8.7146,"px":"","real_policy":12.76},{"i3":"KNA","iso2":"KN","n":"St. Kitts and Nevis","r":"Latin America & Caribbean","cur":"XCD","sym":"$","inf":3.5571,"lend":6.5235,"real":-1.41,"unemp":6.52,"life":72.281,"a65":11.7206,"gdp":25223.0258,"gr":2.6886,"urb":31.8988,"net":76.884,"tax":15.0424,"pop":46922,"pol":8.38,"dep":2.15,"y10":9.9,"yr":2025,"dpst":2.1497,"px":"pol,y10,unemp","real_policy":4.82},{"i3":"LCA","iso2":"LC","n":"St. Lucia","r":"Latin America & Caribbean","cur":"XCD","sym":"$","inf":2.0271,"lend":6.2512,"real":-0.85,"unemp":9.452,"life":72.846,"a65":9.9637,"gdp":14745.8184,"gr":-0.5741,"urb":29.0966,"net":68.205,"tax":18.23,"pop":180149,"pol":8.38,"dep":1.18,"y10":9.9,"yr":2025,"dpst":1.1812,"px":"pol,y10","real_policy":6.35},{"i3":"VCT","iso2":"VC","n":"St. Vincent and the Grenadines","r":"Latin America & Caribbean","cur":"XCD","sym":"$","inf":0.8153,"lend":7.0591,"real":0.42,"unemp":18.003,"life":71.382,"a65":12.2502,"gdp":12561.7692,"gr":3.3922,"urb":47.981,"net":76.1901,"tax":23.8,"pop":99924,"pol":8.38,"dep":1.24,"y10":9.9,"yr":2025,"dpst":1.2399,"px":"pol,y10","real_policy":7.56},{"i3":"SDN","iso2":"SD","n":"Sudan","r":"Sub-Saharan Africa","cur":"SDG","sym":"PT","inf":138.8085,"lend":11.79,"real":-133.14,"unemp":7.53,"life":66.521,"a65":3.387,"gdp":1164.5399,"gr":3.0643,"urb":34.9349,"net":36.8,"tax":7.39,"pop":51662147,"pol":8.38,"dep":5.67,"y10":11.75,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10,net","real_policy":-130.43},{"i3":"SUR","iso2":"SR","n":"Suriname","r":"Latin America & Caribbean","cur":"SRD","sym":"$","inf":9.2055,"lend":14.4956,"real":-2.52,"unemp":7.834,"life":73.757,"a65":8.1913,"gdp":7069.8723,"gr":1.7917,"urb":65.7887,"net":87.4,"tax":15.92,"pop":639850,"pol":8.38,"dep":6.69,"y10":9.9,"yr":2025,"dpst":6.6857,"px":"pol,y10,tax","real_policy":-0.83},{"i3":"SWE","iso2":"SE","n":"Sweden","r":"Europe & Central Asia","cur":"SEK","sym":"kr","inf":0.679,"lend":3.68,"real":1.32,"unemp":8.694,"life":84.0634,"a65":20.9128,"gdp":63133.2127,"gr":1.5432,"urb":89.0779,"net":95.7663,"tax":27.2263,"pop":10596620,"pol":1.75,"dep":2.0,"y10":2.3,"yr":2025,"dpst":null,"px":"","real_policy":1.07},{"i3":"CHE","iso2":"CH","n":"Switzerland","r":"Europe & Central Asia","cur":"CHF","sym":"CHF","inf":0.1544,"lend":2.822,"real":0.35,"unemp":4.873,"life":84.4073,"a65":20.4321,"gdp":114769.0123,"gr":1.3001,"urb":85.7272,"net":97.321,"tax":9.4507,"pop":9092436,"pol":0.0,"dep":0.5,"y10":0.4,"yr":2025,"dpst":0.0826,"px":"","real_policy":-0.15},{"i3":"SYR","iso2":"SY","n":"Syrian Arab Republic","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"SYP","sym":"","inf":13.4176,"lend":7.0,"real":-9.27,"unemp":13.569,"life":72.56,"a65":4.8392,"gdp":1056.7826,"gr":-0.2025,"urb":72.0836,"net":33.77,"tax":11.14,"pop":25620427,"pol":4.6,"dep":4.15,"y10":5.04,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10,tax","real_policy":-8.82},{"i3":"TJK","iso2":"TJ","n":"Tajikistan","r":"Europe & Central Asia","cur":"TJS","sym":"","inf":3.3888,"lend":23.5497,"real":1.79,"unemp":6.931,"life":71.927,"a65":4.0678,"gdp":1637.2543,"gr":8.4,"urb":26.1648,"net":55.7934,"tax":10.7111,"pop":10786734,"pol":2.75,"dep":5.18,"y10":3.92,"yr":2025,"dpst":5.1752,"px":"pol,y10","real_policy":-0.64},{"i3":"TZA","iso2":"TZ","n":"Tanzania","r":"Sub-Saharan Africa","cur":"TZS","sym":"Sh","inf":3.327,"lend":16.6795,"real":3.35,"unemp":1.572,"life":67.212,"a65":3.0418,"gdp":1318.8192,"gr":5.8529,"urb":36.8833,"net":31.1621,"tax":12.2609,"pop":70545865,"pol":8.38,"dep":6.68,"y10":11.75,"yr":2025,"dpst":6.6819,"px":"pol,y10","real_policy":5.05},{"i3":"THA","iso2":"TH","n":"Thailand","r":"East Asia & Pacific","cur":"THB","sym":"฿","inf":-0.1336,"lend":4.9875,"real":1.83,"unemp":0.781,"life":76.564,"a65":16.0174,"gdp":8056.5636,"gr":2.4425,"urb":62.7993,"net":90.8672,"tax":15.175,"pop":71619863,"pol":1.5,"dep":1.7,"y10":2.6,"yr":2025,"dpst":1.1542,"px":"","real_policy":1.63},{"i3":"TLS","iso2":"TL","n":"Timor-Leste","r":"East Asia & Pacific","cur":"USD","sym":"$","inf":0.4283,"lend":10.4149,"real":0.03,"unemp":1.592,"life":67.904,"a65":5.2293,"gdp":1340.964,"gr":6.9754,"urb":28.7864,"net":35.042,"tax":21.6431,"pop":1418517,"pol":4.0,"dep":0.46,"y10":3.4,"yr":2025,"dpst":0.4647,"px":"pol,y10","real_policy":3.57},{"i3":"TGO","iso2":"TG","n":"Togo","r":"Sub-Saharan Africa","cur":"XOF","sym":"Fr","inf":0.4332,"lend":5.29,"real":6.49,"unemp":1.995,"life":62.935,"a65":3.4769,"gdp":1383.8997,"gr":6.3103,"urb":44.395,"net":39.4832,"tax":13.9214,"pop":8591626,"pol":3.5,"dep":6.92,"y10":11.75,"yr":2025,"dpst":6.925,"px":"pol,y10","real_policy":3.07},{"i3":"TON","iso2":"TO","n":"Tonga","r":"East Asia & Pacific","cur":"TOP","sym":"T$","inf":5.5928,"lend":7.5647,"real":-4.08,"unemp":2.008,"life":73.07,"a65":6.8506,"gdp":6547.1865,"gr":2.8,"urb":21.1561,"net":67.4417,"tax":20.4539,"pop":103742,"pol":3.0,"dep":1.51,"y10":3.4,"yr":2025,"dpst":1.5057,"px":"pol,y10","real_policy":-2.59},{"i3":"TTO","iso2":"TT","n":"Trinidad and Tobago","r":"Latin America & Caribbean","cur":"TTD","sym":"$","inf":0.9945,"lend":7.5,"real":0.51,"unemp":3.329,"life":73.617,"a65":12.9255,"gdp":18967.2705,"gr":-0.7878,"urb":53.9696,"net":82.1599,"tax":16.7568,"pop":1367764,"pol":8.38,"dep":1.5,"y10":9.9,"yr":2025,"dpst":1.5,"px":"pol,y10","real_policy":7.39},{"i3":"TUN","iso2":"TN","n":"Tunisia","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"TND","sym":"","inf":5.151,"lend":7.0,"real":-1.0,"unemp":15.108,"life":76.711,"a65":9.9377,"gdp":4656.6382,"gr":2.4931,"urb":70.7029,"net":76.5,"tax":20.12,"pop":12348573,"pol":4.6,"dep":4.15,"y10":5.04,"yr":2025,"dpst":null,"px":"lend,dep,pol,y10","real_policy":-0.55},{"i3":"TUR","iso2":"TR","n":"Turkiye","r":"Europe & Central Asia","cur":"TRY","sym":"₺","inf":34.8812,"lend":6.65,"real":10.12,"unemp":8.52,"life":77.421,"a65":10.5709,"gdp":18599.4421,"gr":3.6046,"urb":89.4941,"net":89.7702,"tax":17.6239,"pop":85878556,"pol":39.5,"dep":45.0,"y10":32.0,"yr":2025,"dpst":57.6042,"px":"lend","real_policy":4.62},{"i3":"UGA","iso2":"UG","n":"Uganda","r":"Sub-Saharan Africa","cur":"UGX","sym":"Sh","inf":3.5808,"lend":19.8466,"real":5.8,"unemp":2.746,"life":68.487,"a65":2.2285,"gdp":1206.3045,"gr":6.3318,"urb":31.94,"net":8.9498,"tax":12.6256,"pop":51384894,"pol":12.0,"dep":9.38,"y10":17.12,"yr":2025,"dpst":9.385,"px":"","real_policy":8.42},{"i3":"UKR","iso2":"UA","n":"Ukraine","r":"Europe & Central Asia","cur":"UAH","sym":"₴","inf":12.7303,"lend":19.7002,"real":0.27,"unemp":9.834,"life":74.692,"a65":18.9717,"gdp":5865.8848,"gr":1.8215,"urb":69.5955,"net":82.4749,"tax":21.0178,"pop":38980376,"pol":15.5,"dep":13.0,"y10":16.0,"yr":2025,"dpst":9.9541,"px":"","real_policy":2.77},{"i3":"ARE","iso2":"AE","n":"United Arab Emirates","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"AED","sym":"DH","inf":1.2509,"lend":7.0,"real":2.75,"unemp":2.174,"life":83.069,"a65":1.7923,"gdp":50273.5126,"gr":3.9918,"urb":85.9618,"net":100,"tax":0.6475,"pop":11513149,"pol":4.4,"dep":4.0,"y10":4.2,"yr":2025,"dpst":null,"px":"lend","real_policy":3.15},{"i3":"GBR","iso2":"GB","n":"United Kingdom","r":"Europe & Central Asia","cur":"GBP","sym":"£","inf":3.6,"lend":0.5,"real":0.9,"unemp":4.746,"life":81.3869,"a65":19.7027,"gdp":57601.9621,"gr":1.3884,"urb":83.3236,"net":95.4721,"tax":26.889,"pop":69487000,"pol":4.0,"dep":4.5,"y10":4.6,"yr":2026,"dpst":null,"px":"","real_policy":0.4},{"i3":"USA","iso2":"US","n":"United States","r":"North America","cur":"USD","sym":"$","inf":3.7,"lend":3.25,"real":0.6,"unemp":4.198,"life":78.8902,"a65":18.3872,"gdp":90026.5163,"gr":2.1614,"urb":80.1922,"net":94.6938,"tax":10.7695,"pop":341784857,"pol":3.875,"dep":4.3,"y10":4.2,"yr":2026,"dpst":null,"px":"","real_policy":0.17},{"i3":"URY","iso2":"UY","n":"Uruguay","r":"Latin America & Caribbean","cur":"UYU","sym":"$","inf":4.6503,"lend":10.062,"real":2.65,"unemp":7.516,"life":78.287,"a65":16.2819,"gdp":25215.8238,"gr":1.7847,"urb":95.6537,"net":91.9911,"tax":17.862,"pop":3384688,"pol":8.38,"dep":7.3,"y10":9.9,"yr":2025,"dpst":7.2963,"px":"pol,y10","real_policy":3.73},{"i3":"UZB","iso2":"UZ","n":"Uzbekistan","r":"Europe & Central Asia","cur":"UZS","sym":"so'm","inf":8.7963,"lend":23.1339,"real":9.32,"unemp":4.622,"life":72.528,"a65":6.0693,"gdp":3968.272,"gr":7.6996,"urb":51.0173,"net":89.5055,"tax":11.0059,"pop":37053428,"pol":2.75,"dep":18.12,"y10":3.92,"yr":2025,"dpst":18.1216,"px":"pol,y10","real_policy":-6.05},{"i3":"VUT","iso2":"VU","n":"Vanuatu","r":"East Asia & Pacific","cur":"VUV","sym":"Vt","inf":0.6565,"lend":8.4489,"real":-0.35,"unemp":5.073,"life":71.654,"a65":4.3788,"gdp":4038.7352,"gr":3.0536,"urb":22.322,"net":84.64,"tax":16.5024,"pop":335169,"pol":3.0,"dep":0.31,"y10":3.4,"yr":2025,"dpst":0.3089,"px":"pol,y10,net","real_policy":2.34},{"i3":"VNM","iso2":"VN","n":"Viet Nam","r":"East Asia & Pacific","cur":"VND","sym":"₫","inf":3.31,"lend":9.323,"real":1.69,"unemp":1.523,"life":74.736,"a65":9.4945,"gdp":5065.9909,"gr":8.0188,"urb":38.8299,"net":84.15,"tax":16.02,"pop":101598527,"pol":4.5,"dep":5.0,"y10":3.4,"yr":2025,"dpst":4.781,"px":"tax","real_policy":1.19},{"i3":"PSE","iso2":"PS","n":"West Bank and Gaza","r":"Middle East, North Africa, Afghanistan & Pakistan","cur":"EGP","sym":"","inf":9.8084,"lend":5.5552,"real":-7.57,"unemp":24.42,"life":69.213,"a65":3.8517,"gdp":3171.1084,"gr":4.3444,"urb":87.3819,"net":86.6377,"tax":11.14,"pop":5413596,"pol":4.6,"dep":2.24,"y10":5.04,"yr":2025,"dpst":2.2381,"px":"pol,y10,tax","real_policy":-5.21},{"i3":"ZMB","iso2":"ZM","n":"Zambia","r":"Sub-Saharan Africa","cur":"ZMW","sym":"ZK","inf":13.9099,"lend":9.4792,"real":-5.19,"unemp":5.918,"life":66.528,"a65":2.0001,"gdp":1317.8777,"gr":3.7577,"urb":45.9172,"net":17.101,"tax":18.8305,"pop":21913874,"pol":10.75,"dep":8.72,"y10":14.75,"yr":2025,"dpst":8.7159,"px":"","real_policy":-3.16},{"i3":"ZWE","iso2":"ZW","n":"Zimbabwe","r":"Sub-Saharan Africa","cur":"BWP","sym":"P","inf":104.7052,"lend":46.3632,"real":-98.47,"unemp":9.293,"life":63.064,"a65":3.5615,"gdp":3021.4302,"gr":8.1067,"urb":40.4951,"net":41.6428,"tax":7.2148,"pop":16950795,"pol":4.0,"dep":6.24,"y10":11.75,"yr":2025,"dpst":6.2433,"px":"pol,y10","real_policy":-100.71}];
  var DATA = {}, ORDER = [], ISO2TO = {};
  ROWS.forEach(function (r) {
    DATA[r.n] = r; ORDER.push(r.n);
    if (r.iso2) ISO2TO[r.iso2.toUpperCase()] = r.n;
  });
  ORDER.sort(function (a, b) { return a < b ? -1 : a > b ? 1 : 0; });
  var FIXED = 'India';
  var HOME = 'United States';   /* the one country that starts on the plates, and can be removed */
  /* the ten biggest economies in the world on this data set (output per head x people) */
  var TOP10 = ['United States', 'China', 'Germany', 'Japan', 'United Kingdom',
               'France', 'Italy', 'Russian Federation', 'Canada', 'Brazil'];

  var SHORT = {
    'United States': 'United States', 'United Kingdom': 'United Kingdom', 'Turkiye': 'T\u00fcrkiye',
    'Viet Nam': 'Vietnam', 'Korea, Rep.': 'South Korea', 'Iran, Islamic Rep.': 'Iran',
    'Egypt, Arab Rep.': 'Egypt', 'Russian Federation': 'Russia', 'Slovak Republic': 'Slovakia',
    'Bahamas, The': 'Bahamas', 'Gambia, The': 'Gambia', 'Hong Kong SAR, China': 'Hong Kong',
    'Czechia': 'Czechia', 'Cote d\'Ivoire': 'C\u00f4te d\'Ivoire'
  };
  function nm(n) { return SHORT[n] || n; }
  function row(n) { return DATA[n] || DATA[FIXED]; }
  function norm(s) { return String(s || '').toLowerCase().replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim(); }
  function flag(r) { return (r && r.iso2 ? r.iso2 : '--').toUpperCase(); }

  /* ---------------- state ---------------- */
  var state = { base: FIXED, picks: ['United States'], you: null, metric: 'inf', sortDir: 1, showAll: false };

  /* ---------------- metrics ---------------- */
  var METRICS = [
    { k: 'inf',   label: 'Inflation',     unit: '%',   sub: 'how fast prices are rising',        dp: 1, of: function (r) { return r.inf; } },
    { k: 'lend',  label: 'Lending rate',  unit: '%',   sub: 'what borrowing costs',              dp: 1, of: function (r) { return r.lend; } },
    { k: 'dep',   label: 'Deposit rate',  unit: '%',   sub: 'what one year of savings pays',     dp: 1, of: function (r) { return r.dep; } },
    { k: 'pol',   label: 'Policy rate',   unit: '%',   sub: 'the central bank rate',             dp: 2, of: function (r) { return r.pol; } },
    { k: 'y10',   label: '10-yr bond',    unit: '%',   sub: 'what the government pays to borrow',dp: 1, of: function (r) { return r.y10; } },
    { k: 'gdp',   label: 'GDP per head',  unit: '$',   sub: 'output per person, USD a year',     dp: 0, of: function (r) { return r.gdp; }, money: 1 },
    { k: 'gr',    label: 'Growth',        unit: '%',   sub: 'how fast the economy is growing',   dp: 1, of: function (r) { return r.gr; } },
    { k: 'unemp', label: 'Unemployment',  unit: '%',   sub: 'share of the workforce out of work',dp: 1, of: function (r) { return r.unemp; } },
    { k: 'life',  label: 'Life expectancy', unit: 'yrs', sub: 'how long a life lasts there',     dp: 1, of: function (r) { return r.life; } },
    { k: 'net',   label: 'Internet users', unit: '%',  sub: 'share of people online',            dp: 0, of: function (r) { return r.net; } }
  ];
  function metric() {
    for (var i = 0; i < METRICS.length; i++) { if (METRICS[i].k === state.metric) return METRICS[i]; }
    return METRICS[0];
  }
  function fmt(m, v) {
    if (v === null || v === undefined) return '\u2014';
    if (m.money) return '$' + Math.round(v).toLocaleString();
    if (m.k === 'life') return v.toFixed(1) + ' yrs';
    return (m.k === 'gr' && v > 0 ? '+' : '') + v.toFixed(m.dp) + (m.unit === '%' ? '%' : '');
  }

  var C = { base: '#BC5B33', fixed: '#C9962E', p1: '#3E7C4F', p2: '#8C4A5E', p3: '#241610', other: '#D8C6A4',
            ink: '#241610', mut: '#7A6A58', faint: '#A08B6C', track: '#F1E6D2', grid: 'rgba(36,22,16,.1)' };

  function mk(tag, at, parent) {
    var e = d.createElementNS(NS, tag);
    for (var k in at) { e.setAttribute(k, at[k]); }
    if (parent) parent.appendChild(e);
    return e;
  }
  /* a chart drawn in its own units shrinks its labels with it; give the box the
     drawing width back so every label renders at the size it was set to */
  function fitSvg(svg, units) {
    try {
      var box = svg.parentNode; var want = box && box.clientWidth ? box.clientWidth : w.innerWidth || 0;
      if (units > 0 && want >= units) { svg.style.width = units + 'px'; svg.style.height = 'auto'; svg.style.maxWidth = '100%'; }
    } catch (err) {}
    return svg;
  }
  /* one measured label size for every figure on the desk: the drawing space is
     set from the real width, so these numbers are the pixels a reader sees */
  var TXT = 12.5;
  function tsvg(parent, x, y, s, size, fill, anchor, weight) {
    /* 'd' is the hard text length in the drawing space, so two bars whose
       labels differ in length do not get two different type sizes */
    var t = mk('text', { x: x, y: y, 'font-size': size, fill: fill, 'text-anchor': anchor || 'start', 'font-weight': weight || '700', textLength: null }, parent);
    t.removeAttribute('textLength');
    t.textContent = s; return t;
  }
  function clear(n) { while (n && n.firstChild) { n.removeChild(n.firstChild); } }

  /* ---------------- the countries on the wall ---------------- */
  function wall() {
    var out = [{ n: FIXED, role: 'fixed', c: C.fixed }];
    if (state.base !== FIXED) { out.push({ n: state.base, role: 'base', c: C.base }); }
    state.picks.forEach(function (p, i) {
      if (p === state.base || p === FIXED) { return; }
      out.push({ n: p, role: 'p' + i, c: i === 0 ? C.p1 : i === 1 ? C.p2 : C.p3 });
    });
    return out;
  }

  /* ---------------- chart: one measure, one bar per country ---------------- */
  function drawChart() {
    var host = d.getElementById('ka-chart'); if (!host) { return; }
    var m = metric(), list = wall();
    clear(host);

    var phone = (w.innerWidth || 1024) <= 760;
    /* the drawing space matches the room the chart actually gets, so 1 unit is
       1 pixel and the type inside renders at the size it is set to */
    var W = Math.max(240, Math.round(host.clientWidth || (phone ? 330 : 720)));
    var rowH = phone ? 46 : 44, top = 4;
    var H = top + list.length * rowH + 4;
    var svg = fitSvg(mk('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img' }, host), W);
    svg.setAttribute('aria-label', m.label + ' for ' + list.length + ' countries');

    var vals = list.map(function (s) { var v = m.of(row(s.n)); return (v === null || v === undefined) ? null : v; });
    var known = vals.filter(function (v) { return v !== null; });
    var lo = known.length ? Math.min.apply(null, known) : 0;
    var hi = known.length ? Math.max.apply(null, known) : 1;
    if (m.k === 'inf' || m.k === 'gr') { lo = Math.min(lo, 0); }
    if (hi === lo) { hi = lo + 1; }
    var span = hi - lo;

    var nameW = phone ? 92 : 150, valW = phone ? 56 : 70;
    var barX = nameW, barW = W - nameW - valW;
    var CHART_SHORT = { 'United States': 'US', 'United Kingdom': 'UK', 'Russian Federation': 'Russia', 'United Arab Emirates': 'UAE' };

    list.forEach(function (s, i) {
      var y = top + i * rowH;
      var v = vals[i];
      var name = CHART_SHORT[s.n] || nm(s.n);
      if (name.length > (phone ? 12 : 19)) {
        var cut = name.lastIndexOf(' ', phone ? 12 : 19);
        if (cut > 4) { name = name.slice(0, cut); }
        else { name = name.slice(0, phone ? 11 : 18) + '.'; }
      }

      tsvg(svg, 0, y + 21, name, TXT, C.ink, 'start', '800');

      mk('rect', { x: barX, y: y + 11, width: barW, height: 14, rx: 7, fill: '#F4EAD8' }, svg);
      if (v !== null) {
        var f0 = Math.min(1, Math.max(0, (Math.min(0, v) - lo) / span));
        var f1 = Math.min(1, Math.max(0, (Math.max(0, v) - lo) / span));
        var x0 = barX + barW * f0;
        var wid = Math.min(barX + barW - x0, Math.max(5, barW * (f1 - f0)));
        var r = mk('rect', { x: x0, y: y + 11, width: 0, height: 14, rx: 7, fill: s.c }, svg);
        if (reduce) { r.setAttribute('width', wid); }
        else {
          r.style.transition = 'width .7s cubic-bezier(.22,.7,.3,1) ' + (i * 70) + 'ms';
          setTimeout(function (rr, ww) { return function () { rr.setAttribute('width', ww); }; }(r, wid), 40 + i * 70);
        }
      } else {
        tsvg(svg, barX + 6, y + 21, 'no data', TXT - 1.5, C.faint, 'start', '600');
      }
      tsvg(svg, W, y + 21, fmt(m, v), TXT, v === null ? C.faint : C.ink, 'end', '800');
    });

    /* the scale, once per row */
    if (!phone) {
      tsvg(svg, barX, H - 1, fmt(m, lo), TXT - 3, C.faint, 'start', '600');
      tsvg(svg, barX + barW, H - 1, fmt(m, hi), TXT - 3, C.faint, 'end', '600');
    }

    var ttl = d.getElementById('ka-mtitle'), sub = d.getElementById('ka-msub'), unit = d.getElementById('ka-munit');
    if (ttl) { ttl.textContent = m.label; }
    if (sub) { sub.textContent = m.sub; }
    if (unit) { unit.textContent = m.unit; }
  }

  /* ---------------- metric strip ---------------- */
  function buildMetricBar() {
    var host = d.getElementById('ka-metrics'); if (!host) { return; }
    clear(host);
    METRICS.forEach(function (m) {
      var b = d.createElement('button');
      b.type = 'button'; b.className = 'at-mbtn'; b.setAttribute('role', 'tab');
      b.setAttribute('data-k', m.k);
      b.setAttribute('aria-selected', m.k === state.metric ? 'true' : 'false');
      b.textContent = m.label;
      b.addEventListener('click', function () {
        if (state.metric === m.k) { return; }
        state.metric = m.k;
        [].slice.call(host.children).forEach(function (c) { c.setAttribute('aria-selected', c === b ? 'true' : 'false'); });
        drawChart(); drawRank();
      });
      host.appendChild(b);
    });
  }

  /* ---------------- combobox ---------------- */
  function combo(host, opts) {
    var wrap = d.createElement('div'); wrap.className = 'ac';
    var box = d.createElement('div'); box.className = 'ac-in';
    var input = d.createElement('input');
    input.type = 'text'; input.autocomplete = 'off'; input.spellcheck = false;
    input.placeholder = opts.placeholder || 'Search a country';
    input.setAttribute('aria-label', opts.placeholder || 'Search a country');
    var caret = d.createElement('span'); caret.className = 'ac-caret'; caret.textContent = '\u25bc';
    box.appendChild(input); box.appendChild(caret);
    wrap.appendChild(box);
    host.appendChild(wrap);

    /* the list lives at the end of <body> so no card, table or wrapper can clip it */
    var list = d.createElement('div');
    list.className = 'ac-pop';
    list.setAttribute('role', 'listbox');
    d.body.appendChild(list);

    var open = false, exclude = opts.exclude || [];

    function place() {
      var r = box.getBoundingClientRect();
      var room = w.innerHeight - r.bottom - 14;
      var below = room > 200 || room >= r.top;
      var width = Math.max(220, r.width);
      list.style.width = width + 'px';
      list.style.left = Math.min(Math.max(8, r.left), (w.innerWidth - width - 8)) + 'px';
      list.style.maxHeight = Math.min(340, Math.max(180, below ? room : r.top - 16)) + 'px';
      list.style.top = below ? (r.bottom + w.pageYOffset + 6) + 'px' : (r.top + w.pageYOffset - Math.min(340, r.top - 16) - 6) + 'px';
    }

    function build(q) {
      clear(list);
      var k = norm(q);
      var pool = ORDER.filter(function (n) {
        if (exclude.indexOf(n) >= 0) { return false; }
        if (!k) { return true; }
        return norm(n).indexOf(k) >= 0 || norm(nm(n)).indexOf(k) >= 0;
      });
      pool.sort(function (a, b) {
        var an = norm(nm(a)), bn = norm(nm(b));
        var as = k && an.indexOf(k) === 0 ? 0 : 1, bs = k && bn.indexOf(k) === 0 ? 0 : 1;
        if (as !== bs) { return as - bs; }
        return an < bn ? -1 : 1;
      });
      if (!pool.length) {
        var e = d.createElement('div'); e.className = 'ac-empty';
        e.textContent = 'Nothing matches \u201c' + q + '\u201d.'; list.appendChild(e); return;
      }
      pool.slice(0, 80).forEach(function (n) {
        var r = DATA[n];
        var o = d.createElement('div'); o.className = 'ac-opt'; o.setAttribute('data-n', n);
        o.setAttribute('role', 'option');
        var f = d.createElement('span'); f.className = 'at-fl'; f.textContent = flag(r);
        var t = d.createElement('span'); t.textContent = nm(n);
        var sm = d.createElement('small');
        sm.textContent = (r.inf === null || r.inf === undefined ? '\u2014' : r.inf.toFixed(1) + '% inf');
        o.appendChild(f); o.appendChild(t); o.appendChild(sm);
        o.addEventListener('mousedown', function (ev) { ev.preventDefault(); choose(n); });
        list.appendChild(o);
      });
    }
    function show(q) {
      build(typeof q === 'string' ? q : input.value);
      place();
      list.classList.add('open');
      wrap.classList.add('open');
      open = true;
    }
    function hide() {
      list.classList.remove('open');
      wrap.classList.remove('open');
      open = false;
    }
    function choose(n) {
      if (!n || !DATA[n]) { return; }
      input.value = nm(n);
      hide();
      if (opts.onPick) { opts.onPick(n); }
    }
    input.addEventListener('focus', function () { input.select(); show(''); });
    input.addEventListener('click', function () { if (!open) { input.select(); show(''); } });
    input.addEventListener('input', function () { show(input.value); });
    input.addEventListener('keydown', function (ev) {
      var items = [].slice.call(list.querySelectorAll('.ac-opt'));
      var cur = list.querySelector('.ac-opt.cur');
      var i = items.indexOf(cur);
      if (ev.key === 'ArrowDown' || ev.key === 'ArrowUp') {
        ev.preventDefault();
        if (!open) { show(input.value); }
        if (!items.length) { return; }
        i = (i + (ev.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length;
        items.forEach(function (o) { o.classList.remove('cur'); });
        items[i].classList.add('cur');
        if (items[i].scrollIntoView) { items[i].scrollIntoView({ block: 'nearest' }); }
      } else if (ev.key === 'Enter') {
        ev.preventDefault();
        var pickEl = cur || items[0];
        if (pickEl) { choose(pickEl.getAttribute('data-n')); }
      } else if (ev.key === 'Escape') { hide(); input.blur(); }
    });
    var closer = function (ev) { if (!wrap.contains(ev.target) && !list.contains(ev.target)) { hide(); } };
    d.addEventListener('click', closer);
    w.addEventListener('scroll', function () { if (open) { place(); } }, { passive: true });
    w.addEventListener('resize', function () { if (open) { place(); } });
    if (opts.value) { input.value = nm(opts.value); }
    return {
      set: function (n) { input.value = n ? nm(n) : ''; },
      focus: function () { input.focus(); },
      input: input, wrap: wrap,
      destroy: function () { hide(); if (list.parentNode) { list.parentNode.removeChild(list); } d.removeEventListener('click', closer); }
    };
  }

  /* ---------------- side panel: base + picks + geo ---------------- */
  var ctl = {};
  function buildSide() {
    var baseHost = d.getElementById('ka-base');
    if (baseHost) {
      clear(baseHost);
      ctl.base = combo(baseHost, {
        placeholder: 'Search any of the 186 countries',
        value: state.base,
        onPick: function (n) { setBase(n); }
      });
    }
    renderPicks();
  }

  function renderPicks() {
    var host = d.getElementById('ka-picks'); if (!host) { return; }
    clear(host);

    /* India: first on the wall, never removable */
    var pin = d.createElement('span'); pin.className = 'at-chip pin locked';
    pin.innerHTML = '<span class="at-fl">IN</span><span>India</span><i class="lock"></i>';
    pin.title = 'India is the fixed benchmark \u2014 it stays on the wall';
    host.appendChild(pin);

    /* the base country: on the wall, and it can be dropped */
    if (state.base !== FIXED) {
      var b = d.createElement('span'); b.className = 'at-chip slot base';
      var bf = d.createElement('span'); bf.className = 'at-fl'; bf.textContent = flag(DATA[state.base] || {});
      var bt = d.createElement('span'); bt.textContent = nm(state.base);
      var bt2 = d.createElement('em'); bt2.textContent = 'base'; bt2.className = 'at-chip-tag';
      var bx = d.createElement('i'); bx.textContent = '\u00d7'; bx.title = 'remove ' + nm(state.base);
      bx.addEventListener('click', function () { clearBase(); });
      b.appendChild(bf); b.appendChild(bt); b.appendChild(bt2); b.appendChild(bx);
      host.appendChild(b);
    }

    /* countries you added yourself */
    state.picks.forEach(function (p) {
      var c = d.createElement('span'); c.className = 'at-chip slot';
      var f = d.createElement('span'); f.className = 'at-fl'; f.textContent = flag(DATA[p] || {});
      var t = d.createElement('span'); t.textContent = nm(p);
      var x = d.createElement('i'); x.textContent = '\u00d7'; x.title = 'remove ' + nm(p);
      x.addEventListener('click', function () {
        state.picks = state.picks.filter(function (y) { return y !== p; });
        renderPicks(); drawChart(); drawRank(); drawBoard(); buildGrid(); buildNote();
      });
      c.appendChild(f); c.appendChild(t); c.appendChild(x);
      host.appendChild(c);
    });

    sidePage();

    /* room for two more, chosen by the reader and nobody else */
    var slots = 2 - state.picks.length;
    for (var i = 0; i < slots; i++) {
      var add = d.createElement('button');
      add.type = 'button'; add.className = 'at-chip add';
      add.textContent = '+ add a country';
      add.setAttribute('aria-label', 'Add a country to the comparison');
      add.addEventListener('click', function () { openAdder(host, this); });
      host.appendChild(add);
    }
  }

  function openAdder(host, btn) {
    if (btn) { btn.remove(); }
    var holder = d.createElement('div');
    holder.style.cssText = 'flex:1 1 100%;margin-top:4px;position:relative';
    host.appendChild(holder);
    combo(holder, {
      placeholder: 'Type a country name',
      exclude: [FIXED, state.base].concat(state.picks),
      onPick: function (n) {
        if (state.picks.indexOf(n) < 0 && state.picks.length < 2) { state.picks.push(n); }
        renderPicks(); drawChart(); drawRank(); drawBoard(); buildGrid(); buildNote();
      }
    }).focus();
  }

  function clearBase() {
    state.base = FIXED;
    if (ctl.base) { ctl.base.set(FIXED); }

    renderPicks(); drawChart(); drawRank(); drawBoard(); paintGeo(); buildNote();
  }

  function setBase(n) {
    if (!DATA[n]) { return; }
    state.base = n;
    state.picks = state.picks.filter(function (p) { return p !== n && p !== FIXED; });

    if (ctl.base) { ctl.base.set(n); }
    renderPicks();
    drawChart(); drawRank(); drawBoard(); buildGrid();
    buildNote();
  }

  /* ---------------- ips: who is looking ---------------- */
  function nearest(n, count) {
    var t = DATA[n]; if (!t) { return []; }
    function z(v, lo, hi) { if (v === null || v === undefined) { return null; } return Math.max(0, Math.min(1, (v - lo) / (hi - lo))); }
    var tg = Math.log10(Math.max(200, t.gdp || 200));
    var out = [];
    ORDER.forEach(function (o) {
      if (o === n || o === FIXED) { return; }
      var r = DATA[o];
      var d1 = Math.abs(Math.log10(Math.max(200, r.gdp || 200)) - tg);
      var d2 = (r.inf === null || t.inf === null) ? 1 : Math.min(3, Math.abs(r.inf - t.inf) / 12);
      var d3 = (r.life === null || t.life === null) ? 1 : Math.min(3, Math.abs(r.life - t.life) / 12);
      out.push({ n: o, s: d1 * 1.6 + d2 + d3 });
    });
    out.sort(function (a, b) { return a.s - b.s; });
    return out.slice(0, count).map(function (x) { return x.n; });
  }

  /* The atlas shows every reader the same 186 rows in the same order. It used to
     call ipwho.is and get.geojs.io to guess the reader's country and tag that row
     "you" — three third-party requests, and a wrong label whenever the guess was
     wrong. Removed on 5 November 2026 by decision: no guessing, no geolocation on
     this page. countryHint() reads the one thing the browser already tells us,
     which is the regional spelling in navigator.language, and never leaves the tab. */
  function countryHint() {
    var lang = '';
    try { lang = (navigator.languages && navigator.languages[0]) || navigator.language || ''; } catch (e) {}
    var m = /[-_]([A-Za-z]{2})$/.exec(lang || '');
    return m ? (ISO2TO[m[1].toUpperCase()] || null) : null;
  }

  function detect() {
    var n = countryHint();
    // a hint only, never a claim: it lights the row, it never reorders the table
    if (n) { state.you = n; }
    paintGeo(); buildNote();
    drawRank(); drawBoard();
  }

  function paintGeo(msg) {
    var host = d.getElementById('ka-geo'), text = d.getElementById('ka-geotext');
    if (!host || !text) { return; }
    host.classList.toggle('off', !state.you);
    if (msg) { text.innerHTML = msg; return; }
    var you = state.you;
    if (!you) { text.innerHTML = 'No country is assumed here. Every reader sees the same 186 rows in the same order \u2014 pick yours above and it stays lit.'; return; }
    var onWall = you === FIXED || you === state.base || state.picks.indexOf(you) >= 0;
    text.innerHTML = 'Your browser\u2019s language setting suggests <b>' + nm(you) + '</b>, so that row is lit \u2014 nothing was sent anywhere to guess it, and the table order never changes. ' +
      (onWall ? 'It is on the wall.' : 'It is not on the wall \u2014 add it above if you want to compare it.');
  }

  /* ---------------- the sticky note in the hero ---------------- */
  var noteGo = null, noteIdx = 0;
  function buildNote() {
    var host = d.getElementById('ka-note'); if (!host) { return; }
    clear(host);

    function slide(build) {
      var s = d.createElement('div'); s.className = 'at-sl';
      build(s); return s;
    }
    function head(s, b, cav) {
      var h = d.createElement('div'); h.className = 'at-note-head';
      var t = d.createElement('b'); t.textContent = b;
      h.appendChild(t);
      if (cav) { var c = d.createElement('span'); c.className = 'at-note-cav'; c.textContent = cav; h.appendChild(c); }
      s.appendChild(h);
    }
    function row(s, left, right, onClick) {
      var r = d.createElement(onClick ? 'button' : 'div');
      if (onClick) { r.type = 'button'; } else { r.className = 'flat'; }
      r.className = 'at-nrow' + (onClick ? '' : ' flat');
      var l = d.createElement('span'); l.textContent = left;
      var v = d.createElement('b'); v.textContent = right;
      r.appendChild(l); r.appendChild(v);
      if (onClick) { r.addEventListener('click', onClick); }
      s.appendChild(r);
      return r;
    }
    function fine(s, txt) {
      var p = d.createElement('p'); p.className = 'at-note-fine'; p.textContent = txt; s.appendChild(p);
    }
    function med(k) {
      var arr = ORDER.map(function (n) { return DATA[n][k]; }).filter(function (v) { return v !== null && v !== undefined && isFinite(v); });
      arr.sort(function (x, y) { return x - y; });
      return arr.length ? arr[Math.floor(arr.length / 2)] : null;
    }
    function top(k) {
      var best = null;
      ORDER.forEach(function (n) {
        var v = DATA[n][k];
        if (v === null || v === undefined || !isFinite(v)) { return; }
        if (!best || v > best.v) { best = { n: n, v: v }; }
      });
      return best;
    }

    /* 1 \u2014 the plates, live */
    var plates = slide(function (s) {
      head(s, 'on the plates', wall().length + (wall().length === 1 ? ' economy' : ' economies') + ', side by side');
      wall().forEach(function (it) {
        var r = row(s, nm(it.n) + (it.role === 'fixed' ? ' (pinned)' : it.role === 'base' ? ' (your base)' : ''), '', null);
        var v = r.querySelector('b');
        var m = metric();
        var val = m.of(DATA[it.n] || {});
        v.textContent = val === null || val === undefined ? 'no data' : fmt(m, val);
      });
      fine(s, 'World Bank, latest year on file. India is locked on; the other rows are yours to change.');
    });

    /* 2 \u2014 the ledger */
    var ledger = slide(function (s) {
      head(s, 'the ledger', 'what moves a currency');
      row(s, 'Rate cuts', 'currency softens', null);
      row(s, 'Inflation high', 'currency erodes', null);
      row(s, 'Exports strong', 'demand rises', null);
      row(s, 'Panic days', 'flight to the dollar', null);
      fine(s, 'The live desk up top is these forces, ticking in real time.');
    });

    /* 3 \u2014 the interesting extremes, one tap away from the chart */
    var picks = slide(function (s) {
      head(s, 'onto the desk', 'tap one to chart it');
      var t = top('dep'), hot = top('inf');
      var g = med('gdp'), l = top('life');
      if (t) { row(s, t.n + ' deposit', t.v.toFixed(1) + '%', function () { setBase(t.n); jump('atlas-desk'); }); }
      if (hot) { row(s, hot.n + ' inflation', hot.v.toFixed(1) + '%', function () { setBase(hot.n); jump('atlas-desk'); }); }
      if (l) { row(s, l.n + ' life', l.v.toFixed(1) + ' yrs', function () { setBase(l.n); jump('atlas-desk'); }); }
      if (g) { row(s, 'median GDP / head', '$' + Math.round(g).toLocaleString(), null); }
      fine(s, 'Every row here is a real published figure, not a forecast.');
    });

    /* 4 \u2014 the unhedged truth */
    var truth = slide(function (s) {
      var c = d.createElement('span'); c.className = 'at-note-cav'; c.textContent = 'the unhedged truth'; s.appendChild(c);
      row(s, 'High yield is usually high risk in disguise', '', null);
      row(s, 'Currency swings can eat the whole gap', '', null);
      row(s, 'Carry trades unwind without warning', '', null);
      row(s, 'Compare real returns, not sticker rates', '', null);
      fine(s, carryLine());
    });

    /* 5 \u2014 where to go next */
    var next = slide(function (s) {
      head(s, 'the wider desk', '\u2733');
      row(s, 'Understand the question', 'Plain guides', function () { jump('atlas-desk'); });
      row(s, 'Test the assumptions', 'Calculators', function () { jump('atlas-rank'); });
      row(s, 'Read the context', 'Markets + Atlas', function () { jump('atlas-board'); });
      row(s, 'Plan a business case', 'For Corporate', function () { jump('atlas-board'); });
      fine(s, 'Everything on this page is arithmetic on public data.');
    });

    var slides = [plates, ledger, picks, truth, next];
    var hub = d.createElement('div'); hub.className = 'at-note-hub';
    var track = d.createElement('div'); track.className = 'at-note-track';
    slides.forEach(function (s) { track.appendChild(s); });
    hub.appendChild(track);
    var dots = d.createElement('div'); dots.className = 'at-note-dots';
    var prog = d.createElement('div'); prog.className = 'at-note-prog';
    var bar = d.createElement('i'); prog.appendChild(bar);
    host.appendChild(hub); host.appendChild(prog); host.appendChild(dots);

    var k = 0, n = slides.length, timer = null, dotsBtns = [];
    slides.forEach(function (_, i) {
      var b = d.createElement('button');
      b.type = 'button'; b.setAttribute('aria-label', 'Note ' + (i + 1) + ' of ' + n);
      b.setAttribute('aria-current', i === 0 ? 'true' : 'false');
      b.addEventListener('click', function () { noteGo(i); restart(); });
      dots.appendChild(b); dotsBtns.push(b);
    });

    function barRun() {
      bar.style.transition = 'none'; bar.style.width = reduce ? '100%' : '0%';
      void bar.offsetWidth;
      if (!reduce) { bar.style.transition = 'width 5.2s linear'; bar.style.width = '100%'; }
    }
    function sizeHub() {
      if (!slides[k]) { return; }
      var hh = slides[k].offsetHeight;
      if (hh) { hub.style.height = hh + 'px'; }
    }
    function noteGo(x) {
      k = (x + n) % n; noteIdx = k;
      track.style.transform = 'translateX(-' + (k * 100) + '%)';
      sizeHub();
      dotsBtns.forEach(function (b, i) { b.setAttribute('aria-current', i === k ? 'true' : 'false'); });
      barRun();
    }
    function restart() {
      if (timer) { clearInterval(timer); timer = null; }
      if (!reduce) { timer = setInterval(function () { noteGo(k + 1); }, 5200); }
      if (w.__atNoteTimer) { clearInterval(w.__atNoteTimer); }
      w.__atNoteTimer = timer;
    }
    noteGo = noteGo;

    var x0 = null;
    hub.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    hub.addEventListener('touchend', function (e) {
      if (x0 === null) { return; }
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (dx < -40) { noteGo(k + 1); restart(); } else if (dx > 40) { noteGo(k - 1); restart(); }
    }, { passive: true });
    hub.addEventListener('mouseenter', function () { if (timer) { clearInterval(timer); timer = null; } });
    hub.addEventListener('mouseleave', restart);
    w.addEventListener('resize', function () { setTimeout(sizeHub, 140); });

    noteGo(noteIdx); sizeHub(); setTimeout(sizeHub, 120); restart();
  }

  function jump(id) {
    var el = d.getElementById(id); if (!el) { return; }
    w.scrollTo({ top: el.getBoundingClientRect().top + w.pageYOffset - 16, behavior: reduce ? 'auto' : 'smooth' });
  }


  /* ======================================================================
     THE COMPARISON GRID - every measure as its own card, all visible at once
     ====================================================================== */
  var ALL_M = [
    { k: 'inf',   label: 'Inflation',         dp: 1, u: '%',    sub: 'how fast prices are rising',        neg: 1, kind: 'col' },
    { k: 'lend',  label: 'Lending rate',      dp: 1, u: '%',    sub: 'what borrowing costs',              kind: 'ring' },
    { k: 'dep',   label: 'Deposit rate',      dp: 1, u: '%',    sub: 'what one year of savings pays',     kind: 'col' },
    { k: 'pol',   label: 'Policy rate',       dp: 2, u: '%',    sub: 'the central bank rate',             kind: 'table' },
    { k: 'y10',   label: '10-yr bond',        dp: 1, u: '%',    sub: 'what the government pays to borrow', kind: 'range' },
    { k: 'gdp',   label: 'GDP per head',      dp: 0, u: '', money: 1, sub: 'output per person, USD a year', kind: 'area' },
    { k: 'gr',    label: 'Growth',            dp: 1, u: '%',    sub: 'how fast the economy is growing', neg: 1, kind: 'wsign' },
    { k: 'unemp', label: 'Unemployment',      dp: 1, u: '%',    sub: 'share of the workforce out of work', kind: 'dot' },
    { k: 'life',  label: 'Life expectancy',   dp: 1, u: ' yrs', sub: 'how long a life lasts there',       kind: 'range', lo: 50, hi: 90 },
    { k: 'net',   label: 'Internet users',    dp: 0, u: '%',    share: 1, kind: 'donut' },
    { k: 'real',  label: 'Real return',       dp: 1, u: '%',    sub: 'deposit rate minus inflation', neg: 1, kind: 'wsign' },
    { k: 'tax',   label: 'Tax revenue',       dp: 1, u: '%',    sub: 'tax as a share of the economy',     kind: 'table' },
    { k: 'pop',   label: 'Population',        dp: 0, u: '', pop: 1, sub: 'people in the country',       kind: 'block' },
    { k: 'a65',   label: 'Aged 65 and over',  dp: 1, u: '%',    share: 1, kind: 'gauge' },
    { k: 'urb',   label: 'Urban',             dp: 0, u: '%',    share: 1, kind: 'waffle' }
  ];

  function mVal(r, c) {
    var kk = c.of ? null : c.k;
    var v = c.of ? c.of(r) : r[kk];
    if (v === null || v === undefined || !isFinite(v)) { return null; }
    return v;
  }
  function mFmt(c, v) {
    if (v === null) { return '\u2014'; }
    if (c.pop) {
      if (v >= 1e9) { return (v / 1e9).toFixed(2) + 'B'; }
      if (v >= 1e6) { return (v / 1e6).toFixed(1) + 'M'; }
      if (v >= 1e3) { return Math.round(v / 1e3) + 'k'; }
      return String(Math.round(v));
    }
    if (c.money) { return '$' + Math.round(v).toLocaleString(); }
    var sg = ((c.k === 'gr' || c.k === 'real') && v > 0) ? '+' : '';
    return sg + v.toFixed(c.dp) + c.u;
  }
  function worldVals(c) {
    var out = [];
    ORDER.forEach(function (n) { var v = mVal(DATA[n], c); if (v !== null) { out.push(v); } });
    return out;
  }
  function lowHigh(arr) {
    var lo = Infinity, hi = -Infinity;
    for (var i = 0; i < arr.length; i++) { if (arr[i] < lo) { lo = arr[i]; } if (arr[i] > hi) { hi = arr[i]; } }
    return { lo: lo, hi: hi };
  }
  function whoExt(c, dir) {
    var best = null;
    ORDER.forEach(function (n) {
      var v = mVal(DATA[n], c);
      if (v === null) { return; }
      if (!best || (dir > 0 ? v > best.v : v < best.v)) { best = { n: n, v: v }; }
    });
    return best;
  }
  function svgEl(tag, at, parent) {
    var e = d.createElementNS(NS, tag);
    for (var k in at) { e.setAttribute(k, at[k]); }
    if (parent) { parent.appendChild(e); }
        return e;
  }
  function svgTxt(parent, x, y, str, size, fill, anchor, weight) {
    var t = svgEl('text', { x: x, y: y, 'font-size': size, fill: fill, 'text-anchor': anchor || 'middle',
      'font-weight': weight || '700', 'font-family': 'Inter,Arial,sans-serif' }, parent);
    t.textContent = str; return t;
  }

  /* ---------------- the ten full country pages ----------------
     Ten economies have a page of their own under /money-atlas/<slug>/. Every
     place in the atlas that names one of them offers that page as a link, so a
     reader can leave the workbench without hunting for a way out. */
  var PAGE = {
    'India': 'india',
    'United States': 'united-states',
    'China': 'china',
    'Germany': 'germany',
    'Japan': 'japan',
    'United Kingdom': 'united-kingdom',
    'France': 'france',
    'Russia': 'russia',
    'Italy': 'italy',
    'Brazil': 'brazil'
  };
  function pageUrl(n) { var sl = PAGE[n] || PAGE[nm(n)]; return sl ? '/money-atlas/' + sl + '/' : null; }

  /* the side card names the page for the country you are reading beside India */
  function sidePage() {
    var host = d.getElementById('ka-sidepage'); if (!host) { return; }
    clear(host);
    var list = [];
    if (state.base !== FIXED) { list.push(state.base); }
    list.push(FIXED);
    var any = false;
    list.forEach(function (n) {
      var u = pageUrl(n); if (!u) { return; }
      var a = d.createElement('a');
      a.className = 'at-sidepage-a'; a.href = u;
      a.innerHTML = 'Read the <b>' + nm(n) + '</b> full page <span aria-hidden="true">\u2197</span>';
      host.appendChild(a); any = true;
    });
    if (any) {
      var cap = d.createElement('p'); cap.className = 'at-sidepage-cap';
      cap.textContent = 'Policy rate, prices, the tax bands and one salary carried to net pay \u2014 each with its source and its date.';
      host.appendChild(cap);
    }
  }
  /* a country name, linked when that country has a full page */
  function nameNode(n, cls) {
    var t = d.createTextNode(nm(n));
    var u = pageUrl(n);
    if (!u) { return t; }
    var a = d.createElement('a');
    a.className = 'at-clink' + (cls ? ' ' + cls : '');
    a.href = u;
    a.title = nm(n) + ' \u2014 the full country page';
    a.appendChild(d.createTextNode(nm(n)));
    var g = d.createElement('span'); g.className = 'at-clink-go'; g.setAttribute('aria-hidden', 'true');
    g.textContent = '\u2197';
    a.appendChild(g);
    return a;
  }

  /* one card per measure */
  function cardFor(c, i) {
    var card = d.createElement('article');
    card.className = 'at-mcard at-rv' + ((c.k === 'pop' || c.k === 'a65' || c.k === 'urb') ? ' at-third' : '');
    card.setAttribute('data-k', c.k);
    card.setAttribute('tabindex', '0');

    var head = d.createElement('div'); head.className = 'at-mc-head';
    var h = d.createElement('h3'); h.className = 'at-mc-title'; h.textContent = c.label;
    var u = d.createElement('span'); u.className = 'at-mc-unit';
    u.textContent = c.money ? '$' : (c.pop ? 'ppl' : (c.k === 'life' ? 'yrs' : '%'));
    head.appendChild(h); head.appendChild(u);
    card.appendChild(head);
    card.appendChild(figFor(c));

    var base0 = (state.base && state.base !== FIXED) ? state.base : null;
    card.addEventListener('click', function () { if (base0) { setBase(base0); } });
    card.addEventListener('keydown', function (e) {
      if ((e.key === 'Enter' || e.key === ' ') && base0) { e.preventDefault(); setBase(base0); }
    });
    return card;
  }

  function gapTxt(c, v, base) {
    if (v === null || base === null) { return ''; }
    var dv = base - v;
    if (Math.abs(dv) < 0.0001) { return 'level'; }
    var mag = c.money ? '$' + Math.round(Math.abs(dv)).toLocaleString()
                      : (c.pop ? mFmt(c, Math.abs(dv)) : Math.abs(dv).toFixed(c.dp) + (c.u || ''));
    return (dv > 0 ? '+' : '\u2212') + mag;
  }

  /* which countries this grid is showing */
  function gridWall() {
    var base = state.base === FIXED ? null : state.base;
    var others = state.picks.filter(function (p) { return p !== FIXED && p !== base; });
    var list = [{ n: FIXED, role: 'fixed', c: C.fixed }];
    if (base) { list.push({ n: base, role: 'base', c: C.base }); }
    others.forEach(function (p, i) {
      list.push({ n: p, role: 'p' + i, c: i === 0 ? C.p1 : i === 1 ? C.p2 : C.p3 });
    });
    return list;
  }

  /* exactly three presentations: bars, a pie, or a table */
  function figFor(c) {
    var list = gridWall();          /* India, then the base, then the countries added */
    var vals = list.map(function (s) { var v = mVal(DATA[s.n], c); return v; });
    var kn = vals.filter(function (v) { return v !== null; });
    if (kn.length < 2) { return tableFor(c, list, vals); }
    var kind = c.kind || 'bars';
    if (kind === 'pie') { return pieFor(c, list, vals); }
    if (kind === 'gauge') { return gaugeFor(c, list, vals); }
    if (kind === 'waffle') { return waffleFor(c, list, vals); }
    if (kind === 'block') { return blockFor(c, list, vals); }
    if (kind === 'range') { return rangeFor(c, list, vals); }
    if (kind === 'col') { return colFor(c, list, vals); }
    if (kind === 'area') { return areaFor(c, list, vals); }
    if (kind === 'wsign') { return wsignFor(c, list, vals); }
    if (kind === 'dot') { return dotFor(c, list, vals); }
    if (kind === 'donut') { return donutFor(c, list, vals); }
    if (kind === 'ring') { return ringFor(c, list, vals); }
    if (kind === 'table') { return tableFor(c, list, vals); }
    return barsFor(c, list, vals);
  }

  /* --- colour helpers --- */
  function shade(hex, amt) {
    var n = parseInt(String(hex).replace('#', ''), 16);
    var r = (n >> 16) & 255, g = (n >> 8) & 255, bb = n & 255;
    r = Math.round(r + (amt > 0 ? (255 - r) * amt : r * amt));
    g = Math.round(g + (amt > 0 ? (255 - g) * amt : g * amt));
    bb = Math.round(bb + (amt > 0 ? (255 - bb) * amt : bb * amt));
    return 'rgb(' + r + ',' + g + ',' + bb + ')';
  }
  function animWidth(el, target, delay) {
    if (reduce) { el.setAttribute('width', target); return; }
    el.style.transition = 'width .8s cubic-bezier(.22,.7,.3,1) ' + (delay || 0) + 'ms';
    setTimeout(function () { el.setAttribute('width', target); }, 60);
  }
  function animDash(el, circ, to, delay) {
    if (reduce) { el.setAttribute('stroke-dashoffset', to); return; }
    el.style.transition = 'stroke-dashoffset 1s cubic-bezier(.22,.7,.3,1) ' + (delay || 0) + 'ms';
    setTimeout(function () { el.setAttribute('stroke-dashoffset', to); }, 60);
  }
  function growUp(el, h, y, delay) {          /* for taller column charts */
    if (reduce) { el.setAttribute('y', y); el.setAttribute('height', h); return; }
    el.style.transition = 'y .75s cubic-bezier(.22,.7,.3,1) ' + (delay || 0) + 'ms, height .75s cubic-bezier(.22,.7,.3,1) ' + (delay || 0) + 'ms';
    setTimeout(function () { el.setAttribute('y', y); el.setAttribute('height', h); }, 60);
  }

  /* --- vertical columns, with a soft gradient and value labels --- */
  function colFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, base = H - 20, n = list.length;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var mx = Math.max.apply(null, vals.map(function (v) { return v === null ? 0 : v; })) || 1;
    var gap = n > 3 ? 8 : 10, slot = (W - 12) / n, bw = Math.min(46, slot - gap);
    svgEl('line', { x1: 4, x2: W - 4, y1: base, y2: base, stroke: '#EADCC8', 'stroke-width': 1.2 }, svg);
    list.forEach(function (s, i) {
      var v = vals[i] === null ? 0 : Math.max(0, vals[i]);
      var h = Math.max(3, (v / mx) * (base - 18));
      var x = 6 + i * slot + (slot - bw) / 2;
      var col = svgEl('rect', { x: x, y: base, width: bw, height: 0, rx: 5, fill: shade(s.c, .12) }, svg);
      growUp(col, h, base - h, i * 90);
      var lab = nm(s.n); if (lab.length > 9) { lab = lab.slice(0, 8) + '.'; }
      svgTxt(svg, x + bw / 2, base + 13, lab, 8.4, '#6E5D4B', 'middle', '700');
      svgTxt(svg, x + bw / 2, base - h - 5, mFmt(c, vals[i]), 8.8, '#241610', 'middle', '800');
    });
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- filled area: the world's distribution as a ridge, with a pin per country --- */
  function areaFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, pad = 8, base = H - 26;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var world = worldVals(c).slice().sort(function (a, b) { return a - b; });
    var mx = world[world.length - 1] || 1;
    var bins = 26, counts = [], i;
    for (i = 0; i < bins; i++) { counts[i] = 0; }
    world.forEach(function (v) { var k = Math.min(bins - 1, Math.floor((v / mx) * bins)); counts[k]++; });
    var cmax = Math.max.apply(null, counts) || 1;
    var top = base - 8;
    var pts = counts.map(function (ct, k) {
      return (pad + (k / (bins - 1)) * (W - pad * 2)) + ',' + (base - 3 - (ct / cmax) * (top - 16));
    });
    var grad = svgEl('linearGradient', { id: 'atg-' + c.k, x1: 0, y1: 0, x2: 0, y2: 1 }, svg);
    svgEl('stop', { offset: '0%', 'stop-color': '#BC5B33', 'stop-opacity': .34 }, grad);
    svgEl('stop', { offset: '100%', 'stop-color': '#BC5B33', 'stop-opacity': .04 }, grad);
    var path = 'M' + pad + ',' + base + ' L' + pts.join(' L') + ' L' + (W - pad) + ',' + base + ' Z';
    var area = svgEl('path', { d: path, fill: 'url(#atg-' + c.k + ')', stroke: 'none' }, svg);
    var line = svgEl('path', { d: 'M' + pts.join(' L'), fill: 'none', stroke: '#BC5B33', 'stroke-width': 1.7,
      'stroke-linejoin': 'round' }, svg);
    if (!reduce) {
      [area, line].forEach(function (el, k2) {
        el.style.opacity = 0;
        el.style.transition = 'opacity .7s ease ' + (k2 * 130 + 60) + 'ms';
        setTimeout(function () { el.style.opacity = 1; }, 60);
      });
    }
    svgEl('line', { x1: pad, x2: W - pad, y1: base, y2: base, stroke: '#EADCC8', 'stroke-width': 1 }, svg);
    /* a pin per country, sitting on the baseline, its value written above it */
    list.forEach(function (s, i2) {
      var v = vals[i2];
      if (v === null) { return; }
      var x = pad + Math.min(1, v / mx) * (W - pad * 2);
      var pin = svgEl('circle', { cx: x, cy: base, r: 4.4, fill: '#FFFDF8', stroke: s.c, 'stroke-width': 2.2 }, svg);
      if (!reduce) { pin.style.opacity = 0; pin.style.transition = 'opacity .45s ease ' + (i2 * 120 + 420) + 'ms';
        setTimeout(function () { pin.style.opacity = 1; }, 60); }
      var lab = nm(s.n); if (lab.length > 10) { lab = lab.slice(0, 9) + '.'; }
      var right = x > W * 0.55;
      var tx = Math.min(W - 10, Math.max(10, right ? x - 10 : x + 10));
      var ty = base + 11 + (i2 % 2) * 10;
      svgEl('line', { x1: x, x2: right ? tx + 2 : tx - 2, y1: base + 3, y2: ty - 9, stroke: s.c, 'stroke-width': 1, opacity: .35 }, svg);
      svgTxt(svg, tx, ty, lab + ' ' + mFmt(c, v), 8.2, s.c, right ? 'end' : 'start', '800');
    });
    svgTxt(svg, W - pad, H - 2, 'max ' + mFmt(c, mx), 7.6, '#B8A488', 'end', '600');
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- diverging columns around zero, for anything that can go negative --- */
  function wsignFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, n = list.length;
    var anyNeg = vals.some(function (v) { return v !== null && v < 0; });
    var mid = anyNeg ? 52 : H - 26;
    var room = anyNeg ? mid - 16 : mid - 16;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var mx = 1;
    vals.forEach(function (v) { if (v !== null) { mx = Math.max(mx, Math.abs(v)); } });
    var slot = (W - 12) / n, bw = Math.min(52, slot - 14);
    svgEl('line', { x1: 4, x2: W - 4, y1: mid, y2: mid, stroke: '#DCC9A8', 'stroke-width': 1.2, 'stroke-dasharray': '3 3' }, svg);
    list.forEach(function (s, i) {
      var v = vals[i] === null ? 0 : vals[i];
      var h = Math.max(4, (Math.abs(v) / mx) * room);
      var x = 6 + i * slot + (slot - bw) / 2;
      var y = v >= 0 ? mid - h : mid;
      var col = svgEl('rect', { x: x, y: mid, width: bw, height: 0, rx: 5,
        fill: v >= 0 ? shade(s.c, .12) : shade(s.c, -.25) }, svg);
      growUp(col, h, y, i * 90);
      var lab = nm(s.n); if (lab.length > 11) { lab = lab.slice(0, 10) + '.'; }
      if (vals[i] !== null) {
        svgTxt(svg, x + bw / 2, v >= 0 ? mid - h - 7 : mid + h + 13, mFmt(c, vals[i]), 9.6, '#241610', 'middle', '800');
      } else {
        svgTxt(svg, x + bw / 2, mid - 8, 'no data', 8, '#B8A488', 'middle', '700');
      }
      svgTxt(svg, x + bw / 2, H - 6, lab, 8.6, '#6E5D4B', 'middle', '700');
    });
    svgTxt(svg, 4, mid - 4, '0', 7.6, '#A08B6C', 'start', '600');
    wrap.appendChild(svg);
    return wrap;
  }

  /* row geometry shared by the runner-style cards, so 2, 3 or 4 countries all fit */
  function rowsFor(n) {
    var top = n > 2 ? 20 : 26, bottom = n > 2 ? 12 : 18;
    var rowH = Math.min(n > 2 ? 30 : 44, (116 - top - bottom) / Math.max(1, n));
    return { top: top, rowH: rowH, barH: n > 2 ? 8 : 9, sub: n <= 2 };
  }

  /* --- thermometer: each country inside the world's full range --- */
  function rangeFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, n = list.length, x0 = 12, x1 = W - 12, g = rowsFor(n);
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var world = worldVals(c).filter(function (v) { return v !== null && !isNaN(v); }).sort(function (a, b) { return a - b; });
    var lo = world.length ? world[0] : 0, hi = world.length ? world[world.length - 1] : 1;
    var span = Math.max(0.0001, hi - lo), gid = 'atr-' + c.k;
    var lg = svgEl('linearGradient', { id: gid, x1: 0, y1: 0, x2: 1, y2: 0 }, svg);
    svgEl('stop', { offset: '0%', 'stop-color': '#EADCC8' }, lg);
    svgEl('stop', { offset: '100%', 'stop-color': '#D9BE93' }, lg);
    list.forEach(function (s, i) {
      var v = vals[i], y = g.top + i * g.rowH;
      var lab = nm(s.n); if (lab.length > 13) { lab = lab.slice(0, 12) + '.'; }
      svgTxt(svg, x0, y - 5, lab, 8.4, s.c, 'start', '800');
      svgTxt(svg, x1, y - 5, mFmt(c, v), 9.6, '#241610', 'end', '800');
      svgEl('rect', { x: x0, y: y, width: x1 - x0, height: g.barH, rx: g.barH / 2, fill: 'url(#' + gid + ')' }, svg);
      if (v === null) { return; }
      var frac = Math.max(0, Math.min(1, (v - lo) / span)), px = x0 + frac * (x1 - x0);
      var fill = svgEl('rect', { x: x0, y: y, width: 0, height: g.barH, rx: g.barH / 2, fill: shade(s.c, .1) }, svg);
      animWidth(fill, Math.max(5, px - x0), i * 130);
      var pin = svgEl('circle', { cx: px, cy: y + g.barH / 2, r: 5, fill: '#FFFDF8', stroke: s.c, 'stroke-width': 2.3, opacity: 0 }, svg);
      var beat = 0; world.forEach(function (wv) { if (wv < v) { beat++; } });
      if (!reduce) { pin.style.transition = 'opacity .45s ease ' + (i * 130 + 620) + 'ms'; setTimeout(function () { pin.style.opacity = 1; }, 60); }
      else { pin.setAttribute('opacity', 1); }
      if (g.sub) { svgTxt(svg, x1, y + 17, 'ahead of ' + (world.length ? Math.round((beat / world.length) * 100) : 0) + '%', 7.4, '#A08B6C', 'end', '700'); }
    });
    svgTxt(svg, x0, H - 2, 'world low ' + mFmt(c, lo), 7.4, '#B8A488', 'start', '600');
    svgTxt(svg, x1, H - 2, 'world high ' + mFmt(c, hi), 7.4, '#B8A488', 'end', '600');
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- rank ribbons: where each pick sits inside the world's whole spread --- */
  function dotFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, n = list.length, x0 = 10, x1 = W - 10, g = rowsFor(n);
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var world = worldVals(c).filter(function (v) { return v !== null && !isNaN(v); });
    world.sort(function (x, y) { return x - y; });
    var mx = world[world.length - 1] || 1;
    list.forEach(function (s, i2) {
      var v = vals[i2], y = g.top + i2 * g.rowH;
      var lab = nm(s.n); if (lab.length > 13) { lab = lab.slice(0, 12) + '.'; }
      svgTxt(svg, x0, y - 5, lab, 8.4, s.c, 'start', '800');
      svgTxt(svg, x1, y - 5, mFmt(c, v), 9.6, '#241610', 'end', '800');
      svgEl('rect', { x: x0, y: y, width: x1 - x0, height: g.barH, rx: g.barH / 2, fill: '#F4EAD8' }, svg);
      if (v === null) { return; }
      var frac = Math.max(0, Math.min(1, v / mx));
      var fillW = Math.max(6, (x1 - x0) * frac);
      var bar = svgEl('rect', { x: x0, y: y, width: 0, height: g.barH, rx: g.barH / 2, fill: shade(s.c, .1) }, svg);
      animWidth(bar, fillW, i2 * 130);
      var beat = 0;
      world.forEach(function (wv) { if (wv < v) { beat++; } });
      var pin = svgEl('circle', { cx: x0 + fillW, cy: y + g.barH / 2, r: 4.6, fill: '#FFFDF8', stroke: s.c, 'stroke-width': 2.2, opacity: 0 }, svg);
      if (!reduce) { pin.style.transition = 'opacity .45s ease ' + (i2 * 130 + 620) + 'ms'; setTimeout(function () { pin.style.opacity = 1; }, 60); }
      else { pin.setAttribute('opacity', 1); }
      if (g.sub) { svgTxt(svg, x0 + fillW, y + 17, 'ahead of ' + (world.length ? Math.round((beat / world.length) * 100) : 0) + '%', 7.4, '#A08B6C', 'middle', '700'); }
    });
    svgTxt(svg, x0, H - 2, 'world max ' + mFmt(c, mx), 7.4, '#B8A488', 'start', '600');
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- blocks: each country drawn as a square scaled to its size --- */
  function blockFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, n = list.length, slot = W / n;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var mx = 1;
    vals.forEach(function (v) { if (v !== null && v > mx) { mx = v; } });
    var base = H - 20, maxSide = n > 2 ? 58 : 70;
    list.forEach(function (s, i) {
      var v = vals[i] === null ? 0 : Math.max(0, vals[i]);
      var side = Math.max(16, Math.sqrt(v / mx) * maxSide);
      var cx = slot * i + slot / 2;
      var r = svgEl('rect', { x: cx - side / 2, y: base - side, width: side, height: side, rx: 6,
        fill: shade(s.c, .1), opacity: 0 }, svg);
      if (!reduce) {
        r.style.transformOrigin = (cx) + 'px ' + base + 'px';
        r.style.transition = 'opacity .6s ease ' + (i * 120) + 'ms';
        setTimeout(function () { r.setAttribute('opacity', 1); }, 60);
      } else { r.setAttribute('opacity', 1); }
      if (side > 40) {
        svgTxt(svg, cx, base - side / 2 + 4, mFmt(c, v), side > 52 ? 11 : 9.4, '#FFFDF8', 'middle', '800');
      } else {
        svgTxt(svg, cx, base - side - 5, mFmt(c, v), 9, '#241610', 'middle', '800');
      }
      var lab = ({ 'United States': 'US', 'United Kingdom': 'UK' })[s.n] || nm(s.n);
      if (lab.length > 11) { lab = lab.slice(0, 10) + '.'; }
      svgTxt(svg, cx, H - 6, lab, 8.6, s.c, 'middle', '800');
    });
    svgEl('line', { x1: 8, x2: W - 8, y1: base + 1, y2: base + 1, stroke: '#EADCC8', 'stroke-width': 1 }, svg);
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- gauge: a half ring per country, so a share reads at a glance --- */
  function gaugeFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, n = list.length, slot = W / n, r = 32, sw = 11;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var len = Math.PI * r;
    list.forEach(function (s, i) {
      var v = vals[i] === null ? 0 : Math.max(0, Math.min(100, vals[i]));
      var cx = slot * i + slot / 2, cy = 78;
      svgEl('path', { d: 'M' + (cx - r) + ' ' + cy + ' A' + r + ' ' + r + ' 0 0 1 ' + (cx + r) + ' ' + cy,
        fill: 'none', stroke: '#F4EAD8', 'stroke-width': sw, 'stroke-linecap': 'round' }, svg);
      var arc = svgEl('path', { d: 'M' + (cx - r) + ' ' + cy + ' A' + r + ' ' + r + ' 0 0 1 ' + (cx + r) + ' ' + cy,
        fill: 'none', stroke: s.c, 'stroke-width': sw, 'stroke-linecap': 'round',
        'stroke-dasharray': len, 'stroke-dashoffset': len }, svg);
      animDash(arc, len, len - len * (v / 100), i * 120);
      svgTxt(svg, cx, cy - 14, mFmt(c, vals[i]), 12.5, '#241610', 'middle', '800');
      svgTxt(svg, cx - r, cy + 15, '0', 7.8, '#C6B49A', 'middle', '600');
      svgTxt(svg, cx + r, cy + 15, '100', 7.8, '#C6B49A', 'middle', '600');
      var lab = ({ 'United States': 'US', 'United Kingdom': 'UK' })[s.n] || nm(s.n);
      if (lab.length > 12) { lab = lab.slice(0, 11) + '.'; }
      svgTxt(svg, cx, H - 3, lab, 9.2, s.c, 'middle', '800');
    });
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- waffle: 100 dots per country, filled in proportion --- */
  function waffleFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 116, n = list.length, cell = n > 2 ? 6.2 : 7.4, cols = 10;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var gw = cols * cell, slot = W / n;
    list.forEach(function (s, i) {
      var v = Math.round(vals[i] === null ? 0 : Math.max(0, Math.min(100, vals[i])));
      var ox = slot * i + (slot - gw) / 2, oy = n > 2 ? 10 : 14;
      var k = 0;
      for (var row = 0; row < cols; row++) {
        for (var col = 0; col < cols; col++) {
          var on = k < v;
          var dot = svgEl('circle', { cx: ox + col * cell + cell / 2, cy: oy + row * cell + cell / 2,
            r: on ? cell * .35 : cell * .28, fill: on ? shade(s.c, .08) : '#EFE3CF' }, svg);
          if (!reduce && on) {
            dot.style.opacity = 0;
            (function (el, d) { setTimeout(function () { el.style.opacity = 1; }, 40 + d); })(dot, i * 80 + k * 4);
          }
          k++;
        }
      }
      var lab = ({ 'United States': 'US', 'United Kingdom': 'UK' })[s.n] || nm(s.n);
      if (lab.length > 11) { lab = lab.slice(0, 10) + '.'; }
      svgTxt(svg, ox + gw / 2, H - 4, lab + ' ' + mFmt(c, vals[i]), 8.2, s.c, 'middle', '800');
    });
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- stacked donut bars: one ring per country, split by value --- */
  function donutFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 104, n = list.length;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var slot = W / n, r = 26;
    list.forEach(function (s, i) {
      var v = vals[i] === null ? 0 : Math.max(0, Math.min(100, vals[i]));
      var cx = slot * i + slot / 2, cy = 42;
      svgEl('circle', { cx: cx, cy: cy, r: r, fill: 'none', stroke: '#F4EAD8', 'stroke-width': 9 }, svg);
      var circ = 2 * Math.PI * r;
      var arc = svgEl('circle', { cx: cx, cy: cy, r: r, fill: 'none', stroke: s.c, 'stroke-width': 9,
        'stroke-linecap': 'round', 'stroke-dasharray': circ, 'stroke-dashoffset': circ,
        transform: 'rotate(-90 ' + cx + ' ' + cy + ')' }, svg);
      animDash(arc, circ, circ - circ * (v / 100), i * 110);
      svgTxt(svg, cx, cy + 3.5, mFmt(c, vals[i]), 9.4, '#241610', 'middle', '800');
      var lab = nm(s.n); if (lab.length > 10) { lab = lab.slice(0, 9) + '.'; }
      svgTxt(svg, cx, 82, lab, 8.2, s.c, 'middle', '800');
    });
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- progress rings with the value inside --- */
  function ringFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-fig-big';
    var W = 240, H = 104, n = list.length;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var loS = c.lo || 0;
    var mx = (c.hi || Math.max.apply(null, vals.map(function (v) { return v === null ? 0 : v; })) || 1);
    var slot = W / n, r = 24;
    list.forEach(function (s, i) {
      var v = vals[i] === null ? 0 : vals[i];
      var cx = slot * i + slot / 2, cy = 44;
      svgEl('circle', { cx: cx, cy: cy, r: r, fill: 'none', stroke: '#F4EAD8', 'stroke-width': 9 }, svg);
      var circ = 2 * Math.PI * r;
      var arc = svgEl('circle', { cx: cx, cy: cy, r: r, fill: 'none', stroke: s.c, 'stroke-width': 9,
        'stroke-linecap': 'round', 'stroke-dasharray': circ, 'stroke-dashoffset': circ,
        transform: 'rotate(-90 ' + cx + ' ' + cy + ')' }, svg);
      var frac = Math.max(0.04, Math.min(1, (v - loS) / Math.max(0.0001, mx - loS)));
      animDash(arc, circ, circ - circ * frac, i * 110);
      svgTxt(svg, cx, cy + 3.4, mFmt(c, vals[i]), 9.2, '#241610', 'middle', '800');
      var lab = nm(s.n); if (lab.length > 10) { lab = lab.slice(0, 9) + '.'; }
      svgTxt(svg, cx, 84, lab, 8.2, s.c, 'middle', '800');
    });
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- 1. bars: one bar per country, each in its own colour, scaled 0..max --- */
  function barsFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig';
    var W = 260, n = list.length, rowH = n > 3 ? 17 : 20, top = 6;
    var H = Math.max(64, top + n * rowH + 10);
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var mx = 0;
    vals.forEach(function (v) { if (v !== null && v > mx) { mx = v; } });
    if (mx <= 0) { mx = 1; }
    var nameW = 84, valW = 50, barX = nameW + 4, barW = W - nameW - valW - 8;
    list.forEach(function (s, i) {
      var y = top + i * rowH + 10;
      var lab = nm(s.n);
      if (lab.length > 13) { lab = lab.slice(0, 12) + '.'; }
      svgTxt(svg, 0, y, lab, 8.6, s.c, 'start', '800');
      svgEl('rect', { x: barX, y: y - 7, width: barW, height: 8, rx: 4, fill: '#F4EAD8' }, svg);
      var v = vals[i];
      if (v === null) {
        svgTxt(svg, barX + 4, y, 'no data', 7.6, '#A08B6C', 'start', '600');
      } else {
        var wid = Math.max(4, barW * Math.min(1, Math.max(0, v) / mx));
        svgEl('rect', { x: barX, y: y - 7, width: wid, height: 8, rx: 4, fill: s.c }, svg);
      }
      svgTxt(svg, W, y, mFmt(c, v), 8.6, '#241610', 'end', '800');
    });
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- 2. pie: one slice per country in its own colour --- */
  function pieFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-mc-fig-pie';
    var tot = 0;
    vals.forEach(function (v) { if (v !== null && v > 0) { tot += v; } });
    if (!tot) { return tableFor(c, list, vals); }
    var W = 260, H = 74, r = 26, cx = 32, cy = H / 2;
    var svg = svgEl('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'at-mc-svg' }, wrap);
    var ang = -Math.PI / 2;
    list.forEach(function (s, i) {
      var v = vals[i];
      if (v === null || v <= 0) { return; }
      var frac = v / tot;
      var a2 = ang + frac * Math.PI * 2;
      var large = frac > .5 ? 1 : 0;
      var x1 = cx + r * Math.cos(ang), y1 = cy + r * Math.sin(ang);
      var x2 = cx + r * Math.cos(a2), y2 = cy + r * Math.sin(a2);
      var d1 = 'M' + cx + ' ' + cy + ' L' + x1 + ' ' + y1 + ' A' + r + ' ' + r + ' 0 ' + large + ' 1 ' + x2 + ' ' + y2 + ' Z';
      svgEl('path', { d: d1, fill: s.c, stroke: '#FFFDF8', 'stroke-width': 1.5 }, svg);
      ang = a2;
    });
    /* legend */
    list.forEach(function (s, i) {
      var v = vals[i];
      if (v === null) { return; }
      var y = 18 + i * 13;
      var lab = nm(s.n);
      if (lab.length > 15) { lab = lab.slice(0, 14) + '.'; }
      svgEl('rect', { x: 72, y: y - 6, width: 7, height: 7, rx: 2, fill: s.c }, svg);
      svgTxt(svg, 84, y, lab, 8.4, '#6E5D4B', 'start', '700');
      svgTxt(svg, W, y, ((v / tot) * 100).toFixed(0) + '%', 8.6, '#241610', 'end', '800');
    });
    wrap.appendChild(svg);
    return wrap;
  }

  /* --- 3. table: a small, tidy set of numbers --- */
  function tableFor(c, list, vals) {
    var wrap = d.createElement('div'); wrap.className = 'at-mc-fig at-mc-fig-table';
    var known = vals.filter(function (v) { return v !== null; });
    var mx = known.length ? Math.max.apply(null, known) : 1;
    var mn = known.length ? Math.min.apply(null, known) : 0;
    var tb = d.createElement('table'); tb.className = 'at-mt';
    var mxName = '';
    list.forEach(function (s, i) { if (vals[i] === mx) { mxName = nm(s.n); } });
    list.forEach(function (s, i) {
      var tr = d.createElement('tr');
      var th = d.createElement('th'); th.scope = 'row';
      var v = vals[i];
      var w = v === null ? 0 : Math.max(4, Math.min(100, ((Math.max(0, v) - mn * 0) / (mx || 1)) * 100));
      th.innerHTML = '<i style="background:' + s.c + '"></i>' + nm(s.n) +
        '<b class="at-mt-bar"><span style="width:' + w.toFixed(1) + '%;background:' + s.c + '"></span></b>';
      var td = d.createElement('td'); td.textContent = mFmt(c, v);
      tr.appendChild(th); tr.appendChild(td); tb.appendChild(tr);
    });
    wrap.appendChild(tb);
    /* a plain-language bottom line, so the card carries a reading, not just numbers */
    var foot = d.createElement('p'); foot.className = 'at-mt-foot';
    var diff = Math.abs(mx - mn);
    foot.innerHTML = '<b>' + (mxName || '') + '</b> is higher by ' + mFmt(c, diff);
    wrap.appendChild(foot);
    return wrap;
  }

  /* the grid plus its own controls, built once */
  function buildGrid() {
    var host = d.getElementById('ka-grid'); if (!host) { return; }
    clear(host);
    ALL_M.forEach(function (c, i) { host.appendChild(cardFor(c, i)); });
    gridHint();
    revealAll();
  }

  function gridHint() {
    var host = d.getElementById('ka-gridhint'); if (!host) { return; }
    var w2 = gridWall();
    var names = w2.map(function (x) { return nm(x.n); });
    host.innerHTML = 'Each card is one measure on its own: <b>India</b> in gold against the range of all ' +
      ORDER.length + ' economies, with <b>' + names.slice(1).join(', ') + '</b> marked in colour.';
  }

  /* ---------------- ranking wall ---------------- */
  /* the wall shows a short list, never the whole world:
     India, the base country, the countries you added, and the world's ten biggest economies */
  function wallList() {
    var out = [FIXED];
    if (state.base !== FIXED) { out.push(state.base); }
    state.picks.forEach(function (p) { if (out.indexOf(p) < 0) { out.push(p); } });
    TOP10.forEach(function (p) { if (out.indexOf(p) < 0) { out.push(p); } });
    return out;
  }
  function ranked() {
    var m = metric();
    var arr = wallList().map(function (n) { return { n: n, v: m.of(DATA[n]) }; })
      .filter(function (x) { return x.v !== null && x.v !== undefined; });
    arr.sort(function (a, b) { return state.sortDir * (a.v - b.v) * -1; });
    return arr;
  }

  function drawRank() {
    var host = d.getElementById('ka-rank'); if (!host) { return; }
    var m = metric(), arr = ranked();
    var all = ORDER.map(function (n) { return m.of(DATA[n]); })
      .filter(function (v) { return v !== null && v !== undefined && isFinite(v); });
    all.sort(function (a, b) { return b - a; });
    var lo = Math.min.apply(null, all), hi = Math.max.apply(null, all);
    var span = (hi - lo) || 1;
    var shown = arr;

    clear(host);
    shown.forEach(function (x, i) {
      var r = DATA[x.n];
      var rowEl = d.createElement('div');
      rowEl.className = 'at-rrow' + (x.n === state.you ? ' mine' : '') + (x.n === FIXED ? ' pin' : '');
      rowEl.setAttribute('data-n', x.n);
      rowEl.setAttribute('title', 'Chart ' + nm(x.n));

      var pos = d.createElement('span'); pos.className = 'at-rpos';
      var wr = 1;
      for (var q = 0; q < all.length; q++) { if (all[q] > x.v) { wr++; } }
      pos.textContent = wr;
      var nameWrap = d.createElement('span'); nameWrap.className = 'at-rname';
      var f = d.createElement('span'); f.className = 'at-fl'; f.textContent = flag(r);
      nameWrap.appendChild(f);
      nameWrap.appendChild(nameNode(x.n));
      if (x.n === state.you) { nameWrap.insertAdjacentHTML('beforeend', '<span class="at-rtag you">suggested</span>'); }
      if (x.n === FIXED) { nameWrap.insertAdjacentHTML('beforeend', '<span class="at-rtag pin">pinned</span>'); }
      if (x.n === state.base) { nameWrap.insertAdjacentHTML('beforeend', '<span class="at-rtag base">base</span>'); }
      var barWrap = d.createElement('span'); barWrap.className = 'at-rbar';
      var bar = d.createElement('i');
      var frac = (x.v - lo) / span;
      bar.style.width = (3 + frac * 97).toFixed(1) + '%';
      bar.style.background = x.n === FIXED ? C.fixed
        : (x.n === state.base ? C.base : (x.n === state.you ? '#B3352A' : 'rgba(188,91,51,.45)'));
      bar.style.animationDelay = (i * 22) + 'ms';
      barWrap.appendChild(bar);
      var val = d.createElement('span'); val.className = 'at-rval'; val.textContent = fmt(m, x.v);

      rowEl.appendChild(pos); rowEl.appendChild(nameWrap); rowEl.appendChild(barWrap); rowEl.appendChild(val);
      rowEl.addEventListener('click', function () {
        setBase(x.n);
        var desk = d.getElementById('atlas-desk');
        if (desk) { w.scrollTo({ top: desk.getBoundingClientRect().top + w.pageYOffset - 20, behavior: reduce ? 'auto' : 'smooth' }); }
      });
      host.appendChild(rowEl);
    });

    var foot = d.getElementById('ka-rankfoot');
    if (foot) {
      clear(foot);
      var note = d.createElement('span');
      note.innerHTML = '<b>' + shown.length + '</b> economies: India, ' +
        (state.base === FIXED ? '' : 'your base ' + nm(state.base) + ', ') +
        (state.picks.length ? 'the countries you added, ' : '') +
        "the world's ten biggest. Bars share one world scale, <b>" + fmt(m, lo) + '</b> to <b>' + fmt(m, hi) + '</b>.';
      foot.appendChild(note);
    }
  }

  function buildSortToggle() {
    var host = d.getElementById('ka-sorttoggle'); if (!host) { return; }
    [].slice.call(host.querySelectorAll('button')).forEach(function (b) {
      var on = Number(b.getAttribute('data-dir')) === state.sortDir;
      b.classList.toggle('on', on);
      b.addEventListener('click', function () {
        state.sortDir = Number(b.getAttribute('data-dir'));
        [].slice.call(host.querySelectorAll('button')).forEach(function (o) { o.classList.toggle('on', o === b); });
        drawRank();
      });
    });
  }

  /* ---------------- the big board ---------------- */
  var COLS = [
    { k: 'n', label: 'Country' },
    { k: 'cur', label: 'Currency' },
    { k: 'pol', label: 'Policy rate', dp: 2, u: '%' },
    { k: 'inf', label: 'Inflation', dp: 1, u: '%' },
    { k: 'dep', label: '1-yr deposit', dp: 1, u: '%' },
    { k: 'lend', label: 'Lending rate', dp: 1, u: '%' },
    { k: 'real', label: 'Real return', dp: 1, u: '%', signed: 1 },
    { k: 'y10', label: '10-yr bond', dp: 1, u: '%' },
    { k: 'gdp', label: 'GDP per head', money: 1 },
    { k: 'gr', label: 'Growth', dp: 1, u: '%', signed: 1 },
    { k: 'unemp', label: 'Unemployment', dp: 1, u: '%' },
    { k: 'life', label: 'Life expectancy', dp: 1, u: ' yrs' },
    { k: 'a65', label: 'Aged 65+', dp: 1, u: '%' },
    { k: 'urb', label: 'Urban', dp: 0, u: '%' },
    { k: 'net', label: 'Internet', dp: 0, u: '%' },
    { k: 'pop', label: 'Population', money: 1, plain: 1 }
  ];
  var boardSort = { k: 'n', dir: 1 };

  function cellText(c, r) {
    if (c.k === 'n') { return nm(r.n); }
    if (c.k === 'cur') { return r.cur ? r.cur : '\u2014'; }
    var v = r[c.k];
    if (v === null || v === undefined) { return '\u2014'; }
    if (c.money) {
      if (c.plain) {
        if (v >= 1e9) { return (v / 1e9).toFixed(1) + 'B'; }
        if (v >= 1e6) { return (v / 1e6).toFixed(1) + 'M'; }
        if (v >= 1e3) { return Math.round(v / 1e3) + 'k'; }
        return String(Math.round(v));
      }
      return '$' + Math.round(v).toLocaleString();
    }
    var s = v.toFixed(c.dp);
    if (c.signed && v > 0) { s = '+' + s; }
    return s + (c.u || '');
  }

  // The side note used to hardcode "Brazil pays 14% while Japan pays 0.2%". Those were
  // 2025 figures; once the researched pages refreshed the dataset it read as stale on a
  // page full of current numbers. Read them from ROWS instead, so it is never wrong.
  function carryLine() {
    function pol(name) {
      var r = DATA[name];
      return (r && r.pol !== null && r.pol !== undefined) ? r.pol : null;
    }
    var b = pol('Brazil'), j = pol('Japan');
    if (b === null || j === null) {
      return 'One economy pays far less for money than another \u2014 that spread IS the risk premium.';
    }
    return 'Brazil pays ' + (Math.round(b * 100) / 100) + '% while Japan pays '
      + (Math.round(j * 100) / 100) + '% \u2014 that spread IS the risk premium.';
  }

  var BOARD_ROWS = 12;
  function boardRows() { return Math.min(BOARD_ROWS, rows.length); }
  function buildBoard() {
    var head = d.getElementById('ka-thead'); if (!head) { return; }
    clear(head);
    var tr = d.createElement('tr');
    COLS.forEach(function (c) {
      var th = d.createElement('th');
      th.setAttribute('scope', 'col');
      th.setAttribute('data-k', c.k);
      th.innerHTML = c.label + '<span class="ar">\u25b4\u25be</span>';
      th.addEventListener('click', function () {
        if (boardSort.k === c.k) { boardSort.dir = -boardSort.dir; }
        else { boardSort.k = c.k; boardSort.dir = c.k === 'n' || c.k === 'cur' ? 1 : 1; }
        drawBoard();
      });
      tr.appendChild(th);
    });
    head.appendChild(tr);
  }

  function drawBoard() {
    var body = d.getElementById('ka-body'); if (!body) { return; }
    var q = norm((d.getElementById('ka-search') || {}).value || '');
    var c = null;
    for (var i = 0; i < COLS.length; i++) { if (COLS[i].k === boardSort.k) { c = COLS[i]; } }
    var rows = ORDER.filter(function (n) {
      return !q || norm(n).indexOf(q) >= 0 || norm(nm(n)).indexOf(q) >= 0;
    }).map(function (n) { return DATA[n]; });
    rows.sort(function (a, b) {
      if (boardSort.k === 'n') {
        // the suggested row is lit, never floated: the order must be the same
        // for every reader, which is the whole point of the decision behind it
        var pri = function (r) { return r.n === FIXED ? 0 : 1; };
        var d0 = pri(a) - pri(b);
        if (d0) { return d0; }
        return boardSort.dir * (nm(a.n) < nm(b.n) ? -1 : 1);
      }
      if (boardSort.k === 'cur') {
        var ac = a.cur || '\uffff', bc = b.cur || '\uffff';
        return boardSort.dir * (ac < bc ? -1 : ac > bc ? 1 : 0);
      }
      var av = a[boardSort.k], bv = b[boardSort.k];
      if (av === null || av === undefined) { return 1; }
      if (bv === null || bv === undefined) { return -1; }
      return boardSort.dir * (av - bv) * -1;
    });

    /* header arrow state */
    [].slice.call(d.querySelectorAll('#ka-thead th')).forEach(function (th) {
      var on = th.getAttribute('data-k') === boardSort.k;
      th.setAttribute('data-on', on ? '1' : '0');
      var ar = th.querySelector('.ar');
      if (ar) {
        var asc = boardSort.k === 'n' || boardSort.k === 'cur';
        ar.textContent = on ? ((boardSort.dir === 1) === asc ? '\u25b4' : '\u25be') : '\u25b4\u25be';
      }
    });

    clear(body);
    var frag = d.createDocumentFragment();
    rows.forEach(function (r, i) {
      var tr = d.createElement('tr');
      if (r.n === state.you) { tr.className = 'mine'; }
      COLS.forEach(function (col) {
        var td = d.createElement('td');
        if (col.k === 'n') {
          var wrap = d.createElement('div'); wrap.className = 'at-cn';
          var f = d.createElement('span'); f.className = 'at-fl'; f.textContent = flag(r);
          wrap.appendChild(f);
          wrap.appendChild(nameNode(r.n));
          if (r.n === state.you) { wrap.insertAdjacentHTML('beforeend', '<span class="at-tag you">suggested</span>'); }
          if (r.n === FIXED && state.base === FIXED) { wrap.insertAdjacentHTML('beforeend', '<span class="at-tag base">base</span>'); }
          td.appendChild(wrap);
        } else {
          var v = r[col.k];
          if (v === null || v === undefined || (col.k === 'cur' && !v)) { td.className = 'nd'; }
          td.textContent = cellText(col, r);
          if ((r.px || '').split(',').indexOf(col.k) >= 0) {
            td.className = 'px';
            td.setAttribute('title', col.label + ' for ' + nm(r.n) +
              ': no direct print, so this is the regional median (World Bank / central-bank data)');
          }
        }
        tr.appendChild(td);
      });
      tr.addEventListener('click', function () { setBase(r.n); });
      tr.setAttribute('title', 'Chart ' + nm(r.n));
      frag.appendChild(tr);
      /* staggered reveal, but never leave a row hidden */
      if (reduce) { tr.className += ' in'; }
      else { setTimeout(function (rr) { if (rr) { rr.classList.add('in'); } }, Math.min(i, 30) * 18, tr); }
    });
    body.appendChild(frag);
    if (!reduce) {
      setTimeout(function () {
        [].slice.call(body.children).forEach(function (tr) { tr.classList.add('in'); });
      }, 900);
    }

    var note = d.getElementById('ka-bbnote');
    if (note) {
      note.innerHTML = '<b>' + rows.length + '</b> of ' + ORDER.length + ' economies' +
        (state.you ? ' \u00b7 your row is lit' : '') +
        ' \u00b7 scroll inside the box for the rest';
    }

    /* a name in the board is a link when that economy has a full page. A click
       on the link navigates; a click anywhere else on the row still charts it. */
    [].slice.call(body.querySelectorAll('a.at-clink')).forEach(function (a) {
      a.addEventListener('click', function (e) { e.stopPropagation(); });
    });

    /* the footer under the board names the countries this table can take you to */
    var linksHost = d.getElementById('ka-boardlinks');
    if (linksHost) {
      clear(linksHost);
      var withPage = rows.filter(function (r) { return pageUrl(r.n); });
      var lead = d.createElement('span'); lead.className = 'at-bl-lead';
      lead.textContent = withPage.length
        ? 'Open the full page for any of these ' + withPage.length + ':'
        : 'No full page among these rows \u2014 clear the filter to find one.';
      linksHost.appendChild(lead);
      withPage.forEach(function (r) {
        var a = d.createElement('a'); a.className = 'at-bl-a'; a.href = pageUrl(r.n);
        a.textContent = nm(r.n);
        linksHost.appendChild(a);
      });
    }
  }

  /* ---------------- live desk ---------------- */
  var fx = null;
  function loadFx() {
    try {
      fetch('https://open.er-api.com/v6/latest/USD').then(function (r) { return r.json(); })
        .then(function (j) { fx = { rates: j.rates, date: (j.time_last_update_utc || '').slice(5, 16) }; paintTick(); })
        .catch(function () {
          return fetch('https://api.frankfurter.dev/v1/latest?base=USD').then(function (r) { return r.json(); })
            .then(function (j) { fx = { rates: j.rates, date: j.date }; paintTick(); });
        }).catch(function () { paintIdle(); });
    } catch (e) { paintIdle(); }
  }
  /* the FX desk is a nicety, not a promise: when both feeds are quiet the
     ticker says so in plain words instead of waiting forever on a spinner */
  function paintIdle() {
    var t = d.getElementById('ka-tick');
    if (t) { t.innerHTML = '<b>FX desk quiet</b> reference rates are on each country page'; }
    var badge = d.getElementById('ka-live');
    if (badge) { badge.innerHTML = 'FX DESK QUIET'; badge.className = 'at-live off'; }
  }
  function paintTick() {
    var t = d.getElementById('ka-tick'); if (!t || !fx || !fx.rates) { return; }
    var r = fx.rates;
    function seg(label, val) { return '<span>' + (label ? label + ' ' : '') + '<b>' + val + '</b></span>'; }
    var out = seg('', '\u20b9' + (r.INR ? r.INR.toFixed(1) : '?') + ' = $1') +
      seg('', '\u20ac' + (r.EUR ? r.EUR.toFixed(2) : '?') + ' = $1') +
      seg('', '\u00a3' + (r.GBP ? r.GBP.toFixed(2) : '?') + ' = $1') +
      seg('', '\u00a5' + (r.JPY ? r.JPY.toFixed(0) : '?') + ' = $1') +
      seg('India repo', '5.50%') + seg('Japan policy', '0.50%') + seg('desk', fx.date);
    t.innerHTML = out + out;
    var badge = d.getElementById('ka-live');
    if (badge) { badge.innerHTML = 'LIVE FX \u00b7 ' + fx.date; }
  }

  /* ---------------- reveal (nothing may stay hidden) ---------------- */
  function revealAll() {
    var nodes = [].slice.call(d.querySelectorAll('.at-rv'));
    nodes.forEach(function (n) { n.classList.add('on'); });
    if ('IntersectionObserver' in w && !reduce) {
      try {
        var io = new IntersectionObserver(function (es) {
          es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('on'); io.unobserve(en.target); } });
        }, { threshold: .06 });
        nodes.forEach(function (n) { io.observe(n); });
      } catch (e) {}
    }
    [].slice.call(d.querySelectorAll('.kp-num')).forEach(function (el) {
      var to = el.getAttribute('data-n');
      if (!to) { return; }
      if (reduce) { el.textContent = to; return; }
      var t0 = null, target = Number(to), dur = 900;
      var iv = w.setInterval(function () {
        if (t0 === null) { t0 = Date.now(); }
        var p = Math.min(1, (Date.now() - t0) / dur);
        el.textContent = Math.round(target * (0.5 - 0.5 * Math.cos(p * Math.PI)));
        if (p >= 1) { el.textContent = to; w.clearInterval(iv); }
      }, 32);
    });
  }

  /* ---------------- boot ---------------- */
  /* ---------- board: a clean fade at the edges so a cut column reads as "scroll me" ---------- */
  function boardEdges() {
    var sc = d.querySelector('.at-scroll'); if (!sc || sc.parentNode.classList.contains('at-scrollwrap')) { return; }
    var wrap = d.createElement('div'); wrap.className = 'at-scrollwrap';
    sc.parentNode.insertBefore(wrap, sc); wrap.appendChild(sc);
    var l = d.createElement('i'); l.className = 'at-fade l';
    var r = d.createElement('i'); r.className = 'at-fade r';
    wrap.appendChild(l); wrap.appendChild(r);
    function upd() {
      var max = sc.scrollWidth - sc.clientWidth;
      wrap.classList.toggle('more-l', sc.scrollLeft > 4);
      wrap.classList.toggle('more-r', sc.scrollLeft < max - 4);
    }
    sc.addEventListener('scroll', upd, { passive: true });
    w.addEventListener('resize', function () { setTimeout(upd, 120); });
    setTimeout(upd, 60);
    upd();
  }

  function boot() {
    var root = d.getElementById('ka-root');
    if (!root) { return; }
    boardEdges();
    buildMetricBar();
    buildSide();
    buildSortToggle();
    buildBoard();
    buildGrid();
    drawChart();
    drawRank();
    drawBoard();
    paintGeo();
    buildNote();
    revealAll();
    loadFx();

    var find = d.getElementById('ka-find');
    if (find) {
      find.addEventListener('input', function () {
        var q = norm(find.value);
        var rows = [].slice.call(d.querySelectorAll('#ka-rank .at-rrow'));
        var hit = 0;
        rows.forEach(function (r) {
          var n = r.getAttribute('data-n') || '';
          var ok = !q || norm(n).indexOf(q) >= 0;
          r.style.display = ok ? '' : 'none';
          if (ok) { hit++; }
        });
        var foot = d.getElementById('ka-rankfoot');
        if (foot && q) { foot.firstChild.innerHTML = hit + ' match\u2019 on \u201c' + find.value + '\u201d.'; }
        else if (foot && !q) { drawRank(); }
      });
    }
    var bs = d.getElementById('ka-search');
    if (bs) {
      bs.addEventListener('input', function () { clearTimeout(bs.__t); bs.__t = setTimeout(drawBoard, 110); });
    }
    var reTimer = 0, wasPhone = (w.innerWidth || 1024) <= 760;
    w.addEventListener('resize', function () {
      clearTimeout(reTimer);
      reTimer = setTimeout(function () {
        var now = (w.innerWidth || 1024) <= 760;
        if (now !== wasPhone) { wasPhone = now; drawChart(); }
      }, 180);
    });
    /* anything still hidden after the page settles is shown */
    setTimeout(revealAll, 1400);
    setTimeout(function () { detect(); }, 60);
  }

  if (d.readyState === 'loading') { d.addEventListener('DOMContentLoaded', boot); }
  else { boot(); }
})();
