<!-- RNNsearch (encoder-decoder with attention), Bahdanau, Cho & Bengio (2015), Fig. 1.
     Original vector figure from the paper's arXiv source (figures/rnnsearch.svg),
     Inkscape metadata removed and cropped; text, boxes and arrows are editable SVG. -->
<template>
  <svg class="rnnsearch-figure" viewBox="44 141 183 246" xmlns="http://www.w3.org/2000/svg" role="img"
    aria-label="Bidirectional RNN encoder with hidden states h1 to hT; attention weights alpha combine them into the input of decoder state s_t that generates y_t">
  <defs
    >
    <marker
       orient="auto"
       refY="0.0"
       refX="0.0"
       id="bahdanau-Arrow1Mstart"
       style="overflow:visible">
      <path
         d="M 0.0,0.0 L 5.0,-5.0 L -12.5,0.0 L 5.0,5.0 L 0.0,0.0 z "
         style="fill-rule:evenodd;stroke:#000000;stroke-width:1.0pt;marker-start:none"
         transform="scale(0.4) translate(10,0)" />
    </marker>
    <marker
       orient="auto"
       refY="0.0"
       refX="0.0"
       id="bahdanau-Arrow1Mend"
       style="overflow:visible;">
      <path
         d="M 0.0,0.0 L 5.0,-5.0 L -12.5,0.0 L 5.0,5.0 L 0.0,0.0 z "
         style="fill-rule:evenodd;stroke:#000000;stroke-width:1.0pt;marker-start:none;"
         transform="scale(0.4) rotate(180) translate(10,0)" />
    </marker>
    <marker
       orient="auto"
       refY="0.0"
       refX="0.0"
       id="bahdanau-Arrow1Send"
       style="overflow:visible;">
      <path
         d="M 0.0,0.0 L 5.0,-5.0 L -12.5,0.0 L 5.0,5.0 L 0.0,0.0 z "
         style="fill-rule:evenodd;stroke:#000000;stroke-width:1.0pt;marker-start:none;"
         transform="scale(0.2) rotate(180) translate(6,0)" />
    </marker>
  </defs>
  <g
    >
    <rect
       y="282.36218"
       x="60"
       height="34"
       width="20"
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate" />
    <rect
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       width="20"
       height="34"
       x="96"
       y="282.36218" />
    <rect
       y="282.36218"
       x="132"
       height="34"
       width="20"
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate" />
    <rect
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       width="20"
       height="34"
       x="196"
       y="282.36218" />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 80,297.36218 15,0"
       />
    <path
       d="m 116,297.36218 15,0"
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)" />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 152,297.36218 15,0"
       />
    <path
       d="m 180,297.36218 15,0"
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)" />
    <rect
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       width="20"
       height="34"
       x="60"
       y="322.36218" />
    <rect
       y="322.36218"
       x="96"
       height="34"
       width="20"
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate" />
    <rect
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       width="20"
       height="34"
       x="132"
       y="322.36218" />
    <rect
       y="322.36218"
       x="196"
       height="34"
       width="20"
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate" />
    <path
       d="m 95.75,337.36218 -15,0"
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)" />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 131.75,337.36218 -15,0"
       />
    <path
       d="m 167.75,337.36218 -15,0"
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)" />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 195.75,337.36218 -15,0"
       />
    <text
       xml:space="preserve"
       style="font-size:17.6050663px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="63.225739"
       y="375.23862"
      ><tspan
         x="63.225739"
         y="375.23862">x</tspan></text>
    <text
       y="378.9552"
       x="71.532318"
       style="font-size:10.01376343px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="378.9552"
         x="71.532318"
        >1</tspan></text>
    <text
       y="375.23862"
       x="99.225739"
       style="font-size:17.6050663px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="375.23862"
         x="99.225739"
        >x</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:10.01376343px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="107.53232"
       y="378.9552"
      ><tspan
         x="107.53232"
         y="378.9552">2</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:17.6050663px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="135.22574"
       y="375.23862"
      ><tspan
         x="135.22574"
         y="375.23862">x</tspan></text>
    <text
       y="378.9552"
       x="143.53232"
       style="font-size:10.01376343px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="378.9552"
         x="143.53232"
        >3</tspan></text>
    <text
       y="375.23862"
       x="199.22574"
       style="font-size:17.6050663px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="375.23862"
         x="199.22574"
        >x</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:10.01376343px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="207.53232"
       y="378.9552"
      ><tspan
         x="207.53232"
         y="378.9552">T</tspan></text>
    <rect
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:1,0.5;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       width="30"
       height="85"
       x="55"
       y="277.36218" />
    <rect
       y="277.36218"
       x="91"
       height="85"
       width="30"
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:1, 0.5;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate" />
    <rect
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:1, 0.5;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       width="30"
       height="85"
       x="127"
       y="277.36218" />
    <rect
       y="277.36218"
       x="191"
       height="85"
       width="30"
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:1, 0.5;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate" />
    <path
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       d="m 130,232.36218 a 5,5 0 1 1 -10,0 5,5 0 1 1 10,0 z" />
    <text
       xml:space="preserve"
       style="font-size:15.88857269px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="118.30049"
       y="237.36218"
      ><tspan
         x="118.30049"
         y="237.36218">+</tspan></text>
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 70,277.36218 55,-40"
       />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 105,277.36218 20,-40"
       />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 140,277.36218 -15,-40"
       />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 205,277.36218 -80,-40"
       />
    <text
       xml:space="preserve"
       style="font-size:10.63489437px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="74.45713"
       y="274.42896"
       transform="scale(1.0861752,0.92066179)"><tspan
         x="74.45713"
         y="274.42896">α</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="87.57225"
       y="255.09122"
      ><tspan
         x="87.57225"
         y="255.09122">t,1</tspan></text>
    <text
       transform="scale(1.0861752,0.92066179)"
       y="291.34558"
       x="84.549637"
       style="font-size:10.10314941px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="291.34558"
         x="84.549637"
        >α</tspan></text>
    <text
       y="270.54391"
       x="98.199516"
       style="font-size:6.99298429px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="270.54391"
         x="98.199516"
        >t,2</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:10.10314941px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="127.64228"
       y="293.51794"
       transform="scale(1.0861752,0.92066179)"><tspan
         x="127.64228"
         y="293.51794">α</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:6.99298429px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="145.00571"
       y="272.54391"
      ><tspan
         x="145.00571"
         y="272.54391">t,3</tspan></text>
    <text
       transform="scale(1.0861752,0.92066179)"
       y="276.94498"
       x="148.08948"
       style="font-size:10.10314941px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="276.94498"
         x="148.08948"
        >α</tspan></text>
    <text
       y="257.28586"
       x="167.21498"
       style="font-size:6.99298429px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="257.28586"
         x="167.21498"
        >t,T</tspan></text>
    <rect
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate"
       width="20"
       height="34"
       x="100"
       y="172.36218" />
    <text
       xml:space="preserve"
       style="font-size:17.6050663px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="102"
       y="163.36218"
      ><tspan
         x="102"
         y="163.36218">y</tspan></text>
    <text
       y="167.07877"
       x="110.30658"
       style="font-size:10.01376343px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="167.07877"
         x="110.30658"
        >t-1</tspan></text>
    <path
       d="m 84,187.36218 15,0"
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)" />
    <rect
       y="172.36218"
       x="150"
       height="34"
       width="20"
       style="color:#000000;fill:none;stroke:#000000;stroke-width:0.58309519;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;stroke-dashoffset:0;marker:none;visibility:visible;display:inline;overflow:visible;enable-background:accumulate" />
    <text
       y="163.36218"
       x="152"
       style="font-size:17.6050663px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="163.36218"
         x="152"
        >y</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:10.01376343px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="160.30658"
       y="167.07877"
      ><tspan
         x="160.30658"
         y="167.07877">t</tspan></text>
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 120,187.36218 30,0"
       />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 125,227.36218 c 0,0 0.46891,-17.81032 5,-25 4.4431,-7.05006 20,-15 20,-15"
       />
    <path
       style="fill:none;stroke:#000000;stroke-width:1px;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;marker-mid:none;marker-end:url(#bahdanau-Arrow1Mend)"
       d="m 170,187.36218 15,0"
       />
    <text
       y="344.38318"
       x="64.585747"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="344.38318"
         x="64.585747"
        >h</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="72.591843"
       y="347.11517"
      ><tspan
         x="72.591843"
         y="347.11517">1</tspan></text>
    <path
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)"
       d="m 65,331.36218 10,0"
       />
    <text
       xml:space="preserve"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="100.78574"
       y="344.38318"
      ><tspan
         x="100.78574"
         y="344.38318">h</tspan></text>
    <text
       y="347.11517"
       x="108.79184"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="347.11517"
         x="108.79184"
        >2</tspan></text>
    <path
       d="m 101,331.36218 10,0"
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)" />
    <text
       y="344.38318"
       x="136.98575"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="344.38318"
         x="136.98575"
        >h</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="144.99185"
       y="347.11517"
      ><tspan
         x="144.99185"
         y="347.11517">3</tspan></text>
    <path
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)"
       d="m 137,331.36218 10,0"
       />
    <text
       xml:space="preserve"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="199.78575"
       y="344.38318"
      ><tspan
         x="199.78575"
         y="344.38318">h</tspan></text>
    <text
       y="347.11517"
       x="207.79184"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="347.11517"
         x="207.79184"
        >T</tspan></text>
    <path
       d="m 201,331.36218 10,0"
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)" />
    <text
       xml:space="preserve"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="64.585747"
       y="304.38318"
      ><tspan
         x="64.585747"
         y="304.38318">h</tspan></text>
    <text
       y="307.11517"
       x="72.591843"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="307.11517"
         x="72.591843"
        >1</tspan></text>
    <path
       d="m 74.625,291.36218 -10,0"
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)" />
    <text
       y="304.38318"
       x="100.78574"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="304.38318"
         x="100.78574"
        >h</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="108.79184"
       y="307.11517"
      ><tspan
         x="108.79184"
         y="307.11517">2</tspan></text>
    <path
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)"
       d="m 110.625,291.36218 -10,0"
       />
    <text
       xml:space="preserve"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="136.98575"
       y="304.38318"
      ><tspan
         x="136.98575"
         y="304.38318">h</tspan></text>
    <text
       y="307.11517"
       x="144.99185"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="307.11517"
         x="144.99185"
        >3</tspan></text>
    <path
       d="m 146.625,291.36218 -10,0"
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)" />
    <text
       y="304.38318"
       x="199.78575"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="304.38318"
         x="199.78575"
        >h</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="207.79184"
       y="307.11517"
      ><tspan
         x="207.79184"
         y="307.11517">T</tspan></text>
    <path
       style="fill:none;stroke:#000000;stroke-width:0.5;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:none;marker-start:url(#bahdanau-Arrow1Mstart)"
       d="m 210.625,291.36218 -10,0"
       />
    <path
       style="fill:none;stroke:#000000;stroke-width:1;stroke-linecap:butt;stroke-linejoin:miter;stroke-opacity:1;stroke-miterlimit:4;stroke-dasharray:1,8;stroke-dashoffset:0"
       d="m 75,187.36218 c -25,0 -25,0 -25,0"
       />
    <path
       d="m 213,187.36218 c -25,0 -25,0 -25,0"
       style="fill:none;stroke:#000000;stroke-width:1;stroke-linecap:butt;stroke-linejoin:miter;stroke-miterlimit:4;stroke-opacity:1;stroke-dasharray:1, 8;stroke-dashoffset:0" />
    <text
       y="190.36218"
       x="101"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="190.36218"
         x="101"
        >s</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="109.0061"
       y="193.09418"
      ><tspan
         x="109.0061"
         y="193.09418">t-1</tspan></text>
    <text
       xml:space="preserve"
       style="font-size:12.9413414px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       x="155"
       y="190.36218"
      ><tspan
         x="155"
         y="190.36218">s</tspan></text>
    <text
       y="193.09418"
       x="163.0061"
       style="font-size:7.3610363px;font-style:normal;font-weight:normal;line-height:125%;letter-spacing:0px;word-spacing:0px;fill:#000000;fill-opacity:1;stroke:none;font-family:'Exo 2', Arial, sans-serif"
       xml:space="preserve"><tspan
         y="193.09418"
         x="163.0061"
        >t</tspan></text>
  </g>
  </svg>
</template>
