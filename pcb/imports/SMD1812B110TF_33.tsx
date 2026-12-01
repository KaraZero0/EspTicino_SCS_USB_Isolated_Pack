import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["pin1"],
  pin2: ["pin2"]
} as const

export const SMD1812B110TF_33 = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      symbol={
        <symbol>
          <schematicrect schX={0} schY={0} width={0.4} height={0.16} strokeWidth={0.02} color="#A00000" />
          <port name="pin2" pinNumber={2} aliases={["2"]} direction="right" schX={0.4} schY={0} schStemLength={0.2} />
          <port name="pin1" pinNumber={1} aliases={["1"]} direction="left" schX={-0.4} schY={0} schStemLength={0.2} />
          <schematicpath points={[{"x":-0.2,"y":0},{"x":0.2,"y":0}]} strokeColor="#880000" />
          <schematictext schX={0} schY={0.28} text="{NAME}" fontSize={0.2} anchor="bottom_center" />
        </symbol>
      }
      supplierPartNumbers={{
  "jlcpcb": [
    "C269134"
  ]
}}
      manufacturerPartNumber="SMD1812B110TF/33"
      footprint={<footprint>
        <smtpad portHints={["pin2"]} pcbX="2.14122mm" pcbY="0mm" width="1.2825222mm" height="3.4560002mm" shape="rect" />
<smtpad portHints={["pin1"]} pcbX="-2.14122mm" pcbY="0mm" width="1.2825222mm" height="3.4560002mm" shape="rect" />
<silkscreenpath route={[{"x":1.5761969999998655,"y":-1.9565873999999894},{"x":3.011119199999939,"y":-1.9565873999999894},{"x":3.011119199999939,"y":1.9565874000001031},{"x":1.5761969999998655,"y":1.9565874000001031}]} />
<silkscreenpath route={[{"x":-1.5761970000000929,"y":-1.9565873999999894},{"x":-3.011119200000053,"y":-1.9565873999999894},{"x":-3.011119200000053,"y":1.9565874000001031},{"x":-1.5761970000000929,"y":1.9565874000001031}]} />
<silkscreentext text="{NAME}" pcbX="-0.0127mm" pcbY="2.9558mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-3.032481099999927,"y":1.9780001000000311},{"x":3.0324810999998135,"y":1.9780001000000311},{"x":3.0324810999998135,"y":-1.9780001000000311},{"x":-3.032481099999927,"y":-1.9780001000000311},{"x":-3.032481099999927,"y":1.9780001000000311}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C269134.obj?uuid=3cc85f440fc740448c0629c3ad863fb7",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C269134.step?uuid=3cc85f440fc740448c0629c3ad863fb7",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: -0.000012699999842880061, y: 0, z: 0 },
      }}
      {...props}
    />
  )
}