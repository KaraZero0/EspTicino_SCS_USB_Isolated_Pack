import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["VCC1"],
  pin2: ["GND12"],
  pin3: ["INA"],
  pin4: ["INB"],
  pin5: ["OUTC"],
  pin6: ["NC2"],
  pin7: ["EN1"],
  pin8: ["GND11"],
  pin9: ["GND21"],
  pin10: ["EN2"],
  pin11: ["NC1"],
  pin12: ["INC"],
  pin13: ["OUTB"],
  pin14: ["OUTA"],
  pin15: ["GND22"],
  pin16: ["VCC2"]
} as const

const pinAttributes = {
  pin1: {requiresPower: true},
  pin2: {requiresGround: true},
  pin6: {doNotConnect: true},
  pin8: {requiresGround: true},
  pin9: {requiresGround: true},
  pin11: {doNotConnect: true},
  pin15: {requiresGround: true},
  pin16: {requiresPower: true}
} as const

export const ISO7731FDWR = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C2865127"
  ]
}}
      manufacturerPartNumber="ISO7731FDWR"
      footprint={<footprint>
        <smtpad portHints={["pin9"]} pcbX="4.445mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin10"]} pcbX="3.175mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin11"]} pcbX="1.905mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin12"]} pcbX="0.635mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin13"]} pcbX="-0.635mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin14"]} pcbX="-1.905mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin15"]} pcbX="-3.175mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin16"]} pcbX="-4.445mm" pcbY="4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin8"]} pcbX="4.445mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin7"]} pcbX="3.175mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin6"]} pcbX="1.905mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin5"]} pcbX="0.635mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin4"]} pcbX="-0.635mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin3"]} pcbX="-1.905mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin2"]} pcbX="-3.175mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<smtpad portHints={["pin1"]} pcbX="-4.445mm" pcbY="-4.750308mm" width="0.5739892mm" height="2.4005032mm" radius="0.2869946mm" shape="pill" />
<silkscreenpath route={[{"x":-5.226329400000054,"y":-3.321456399999988},{"x":-5.226329400000054,"y":3.321354799999881},{"x":5.226126199999953,"y":3.321354799999881},{"x":5.226126199999953,"y":-3.321456399999988},{"x":-5.226329400000054,"y":-3.321456399999988}]} />
<silkscreencircle pcbX="-5.184394mm" pcbY="-4.750308mm" radius="0.150114mm" />
<silkscreencircle pcbX="-4.445mm" pcbY="-2.568956mm" radius="0.150114mm" />
<silkscreentext text="{NAME}" pcbX="-0.04191mm" pcbY="6.66674mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-5.400078600000029,"y":6.20055960000002},{"x":5.399900799999955,"y":6.20055960000002},{"x":5.399900799999955,"y":-6.20055960000002},{"x":-5.400078600000029,"y":-6.20055960000002},{"x":-5.400078600000029,"y":6.20055960000002}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2865127.obj?uuid=5644beb2c0c64364a5b4a33ecb7f76d3",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2865127.step?uuid=5644beb2c0c64364a5b4a33ecb7f76d3",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0.0000889000000370288, y: 0.00005080000005364127, z: -1.4 },
      }}
      {...props}
    />
  )
}