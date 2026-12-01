import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["pin1"],
  pin2: ["pin2"]
} as const

export const SMAJ36CA = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      symbol={
        <symbol>
          <schematicpath points={[{"x":-0.04,"y":-0.14},{"x":0,"y":-0.1}]} strokeColor="#8D2323" />
          <schematicpath points={[{"x":0,"y":-0.1},{"x":0,"y":0}]} strokeColor="#8D2323" />
          <schematicpath points={[{"x":0,"y":0},{"x":0,"y":0.1}]} strokeColor="#8D2323" />
          <schematicpath points={[{"x":0,"y":0.1},{"x":0.04,"y":0.14}]} strokeColor="#8D2323" />
          <port name="pin2" pinNumber={2} aliases={["2"]} direction="right" schX={0.4} schY={0} schStemLength={0.4} />
          <port name="pin1" pinNumber={1} aliases={["1"]} direction="left" schX={-0.4} schY={0} schStemLength={0.4} />
          <schematicpath points={[{"x":-0.2,"y":0.1},{"x":0,"y":0},{"x":-0.2,"y":-0.1},{"x":-0.2,"y":0.1}]} strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":0.2,"y":0.1},{"x":0,"y":0},{"x":0.2,"y":-0.1},{"x":0.2,"y":0.1}]} strokeColor="#880000" isFilled fillColor="#880000" />
          <schematictext schX={0} schY={0.34} text="{NAME}" fontSize={0.2} anchor="bottom_center" />
        </symbol>
      }
      supplierPartNumbers={{
  "jlcpcb": [
    "C353451"
  ]
}}
      manufacturerPartNumber="SMAJ36CA"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-1.999996mm" pcbY="0mm" width="1.999996mm" height="1.7999964mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="1.999996mm" pcbY="0mm" width="1.999996mm" height="1.7999964mm" shape="rect" />
<silkscreenpath route={[{"x":0.5700013999999953,"y":0.24998680000000206},{"x":-0.002006600000001413,"y":-0.04899659999999528}]} />
<silkscreenpath route={[{"x":-0.002006600000001413,"y":-0.04899659999999528},{"x":-0.002006600000001413,"y":0.33200340000000494}]} />
<silkscreenpath route={[{"x":-0.5899912,"y":0.240004600000006},{"x":-0.002006600000001413,"y":-0.04899659999999528}]} />
<silkscreenpath route={[{"x":-0.002006600000001413,"y":-0.04899659999999528},{"x":-0.002006600000001413,"y":-0.4299965999999955}]} />
<silkscreenpath route={[{"x":0.5400039999999819,"y":-0.35001199999999244},{"x":-0.002006600000001413,"y":-0.04899659999999528}]} />
<silkscreenpath route={[{"x":-0.5299964000000017,"y":-0.3599941999999885},{"x":-0.002006600000001413,"y":-0.04899659999999528}]} />
<silkscreenpath route={[{"x":-2.2999954000000002,"y":-1.3999971999999872},{"x":2.299995399999986,"y":-1.3999971999999872}]} />
<silkscreenpath route={[{"x":-2.2999954000000002,"y":1.3999972000000014},{"x":2.299995399999986,"y":1.3999972000000014}]} />
<silkscreenpath route={[{"x":-0.5899912,"y":0.240004600000006},{"x":-0.5899912,"y":-0.3599941999999885}]} />
<silkscreenpath route={[{"x":0.5700013999999953,"y":0.24998680000000206},{"x":0.5700013999999953,"y":-0.35001199999999244}]} />
<silkscreenpath route={[{"x":-0.7599934000000133,"y":-0.05999479999999835},{"x":0.7299959999999857,"y":-0.05999479999999835}]} />
<silkscreenpath route={[{"x":-2.2999954000000002,"y":1.3999972000000014},{"x":-2.2999954000000002,"y":1.1311382000000094}]} />
<silkscreenpath route={[{"x":-2.2999954000000002,"y":-1.1311381999999952},{"x":-2.2999954000000002,"y":-1.3999971999999872}]} />
<silkscreenpath route={[{"x":2.299995399999986,"y":1.3999972000000014},{"x":2.299995399999986,"y":1.1311382000000094}]} />
<silkscreenpath route={[{"x":2.299995399999986,"y":-1.1311381999999952},{"x":2.299995399999986,"y":-1.3999971999999872}]} />
<silkscreentext text="{NAME}" pcbX="-0mm" pcbY="2.397mm" anchorAlignment="center" fontSize="1mm" />
<courtyardoutline outline={[{"x":-3.249994000000001,"y":1.5000102000000055},{"x":3.2499939999999867,"y":1.5000102000000055},{"x":3.2499939999999867,"y":-1.499984799999993},{"x":-3.249994000000001,"y":-1.499984799999993},{"x":-3.249994000000001,"y":1.5000102000000055}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C353451.obj?uuid=d159c8dac9ca49b2b6e66bfcc39d9e99",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C353451.step?uuid=d159c8dac9ca49b2b6e66bfcc39d9e99",
        pcbRotationOffset: 0,
        modelOriginPosition: { x: 0, y: -0.000012699999999199463, z: -0.1 },
      }}
      {...props}
    />
  )
}