import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["GND"],
  pin2: ["Vin"],
  pin4: ["0V"],
  pin5: ["Vo_POS"],
  pin8: ["NC"]
} as const

const pinAttributes = {
  pin1: {requiresGround: true},
  pin2: {requiresPower: true},
  pin8: {doNotConnect: true}
} as const

export const B0505XT_1WR3 = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      pinAttributes={pinAttributes}
      supplierPartNumbers={{
  "jlcpcb": [
    "C19188495"
  ]
}}
      manufacturerPartNumber="B0505XT-1WR3"
      footprint={<footprint>
        <smtpad portHints={["pin8"]} pcbX="-3.81mm" pcbY="5.08mm" width="0.999998mm" height="2.0999958mm" shape="rect" />
<smtpad portHints={["pin5"]} pcbX="3.81mm" pcbY="5.08mm" width="0.999998mm" height="2.0999958mm" shape="rect" />
<smtpad portHints={["pin4"]} pcbX="3.81mm" pcbY="-5.08mm" width="0.999998mm" height="2.0999958mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="-1.27mm" pcbY="-5.08mm" width="0.999998mm" height="2.0999958mm" shape="rect" />
<smtpad portHints={["pin1"]} pcbX="-3.81mm" pcbY="-5.08mm" width="0.999998mm" height="2.0999958mm" shape="rect" />
<silkscreenpath route={[{"x":6.604000000000042,"y":4.191000000000145},{"x":6.604000000000042,"y":-4.190999999999917}]} />
<silkscreenpath route={[{"x":4.541139000000044,"y":-4.190999999999917},{"x":6.604000000000042,"y":-4.190999999999917}]} />
<silkscreenpath route={[{"x":-0.5388609999998835,"y":-4.190999999999917},{"x":3.078861000000188,"y":-4.190999999999917}]} />
<silkscreenpath route={[{"x":-3.0788609999999608,"y":-4.190999999999917},{"x":-2.001138999999853,"y":-4.190999999999917}]} />
<silkscreenpath route={[{"x":-6.6039999999998145,"y":-4.190999999999917},{"x":-4.54113899999993,"y":-4.190999999999917}]} />
<silkscreenpath route={[{"x":-6.6039999999998145,"y":4.191000000000145},{"x":-6.6039999999998145,"y":-4.190999999999917}]} />
<silkscreenpath route={[{"x":4.541139000000044,"y":4.191000000000145},{"x":6.604000000000042,"y":4.191000000000145}]} />
<silkscreenpath route={[{"x":-3.0788609999999608,"y":4.191000000000145},{"x":3.078861000000188,"y":4.191000000000145}]} />
<silkscreenpath route={[{"x":-6.6039999999998145,"y":4.191000000000145},{"x":-4.54113899999993,"y":4.191000000000145}]} />
<silkscreencircle pcbX="-5.207mm" pcbY="-5.08mm" radius="0.127mm" />
<silkscreentext text="{NAME}" pcbX="-0.0127mm" pcbY="7.1214mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-6.849986799999897,"y":6.379997900000035},{"x":6.849986800000124,"y":6.379997900000035},{"x":6.849986800000124,"y":-6.379997899999921},{"x":-6.849986799999897,"y":-6.379997899999921},{"x":-6.849986799999897,"y":6.379997900000035}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C19188495.obj?uuid=0cf725260d2343b5a8f5aa3ee9ea9cc8",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C19188495.step?uuid=0cf725260d2343b5a8f5aa3ee9ea9cc8",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: 0, z: -3.25 },
      }}
      {...props}
    />
  )
}