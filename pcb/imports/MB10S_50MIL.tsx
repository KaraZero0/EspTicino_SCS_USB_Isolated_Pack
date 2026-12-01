import type { ChipProps } from "@tscircuit/props"

const pinLabels = {
  pin1: ["_POS"],
  pin2: ["_NEG"],
  pin3: ["C2"],
  pin4: ["C1"]
} as const

export const MB10S_50MIL = (props: ChipProps<typeof pinLabels>) => {
  return (
    <chip
      pinLabels={pinLabels}
      symbol={
        <symbol>
          <port name="pin4" pinNumber={4} aliases={["C1"]} direction="right" schX={0.9} schY={-0.5} schStemLength={0.2} />
          <port name="pin1" pinNumber={1} aliases={["_POS"]} direction="right" schX={0.9} schY={0.6} schStemLength={0.2} />
          <port name="pin2" pinNumber={2} aliases={["_NEG"]} direction="left" schX={-0.6} schY={0.6} schStemLength={0.2} />
          <port name="pin3" pinNumber={3} aliases={["C2"]} direction="left" schX={-0.6} schY={-0.5} schStemLength={0.2} />
          <schematicpath points={[{"x":0.04,"y":0.32},{"x":-0.12,"y":0.16}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.38,"y":0.44},{"x":0.54,"y":0.28}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.08,"y":0.44},{"x":-0.04,"y":0.24},{"x":-0.24,"y":0.28},{"x":-0.08,"y":0.44}]} strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":0.26,"y":0.32},{"x":0.46,"y":0.36},{"x":0.42,"y":0.16},{"x":0.26,"y":0.32}]} strokeColor="#880000" isFilled fillColor="#880000" />
          <schematicpath points={[{"x":-0.4,"y":0.6},{"x":0.7,"y":-0.5}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.5,"y":0},{"x":-0.3,"y":0},{"x":-0.4,"y":-0.2},{"x":-0.5,"y":0}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.5,"y":-0.2},{"x":-0.3,"y":-0.2}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.4,"y":0.6},{"x":-0.4,"y":-0.5}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.8,"y":-0.2},{"x":0.6,"y":-0.2},{"x":0.7,"y":0},{"x":0.8,"y":-0.2}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.8,"y":0},{"x":0.6,"y":0}]} strokeColor="#880000" />
          <schematicpath points={[{"x":-0.4,"y":-0.5},{"x":0.7,"y":0.6}]} strokeColor="#880000" />
          <schematicpath points={[{"x":0.7,"y":0.6},{"x":0.7,"y":-0.5}]} strokeColor="#880000" />
          <schematictext schX={0.151} schY={1.008} text="{NAME}" fontSize={0.2} anchor="bottom_center" />
        </symbol>
      }
      supplierPartNumbers={{
  "jlcpcb": [
    "C2488"
  ]
}}
      manufacturerPartNumber="MB10S-50MIL"
      footprint={<footprint>
        <smtpad portHints={["pin1"]} pcbX="-3.099943mm" pcbY="1.199896mm" width="1.999996mm" height="1.0999978mm" shape="rect" />
<smtpad portHints={["pin2"]} pcbX="-3.099943mm" pcbY="-1.199896mm" width="1.999996mm" height="1.0999978mm" shape="rect" />
<smtpad portHints={["pin4"]} pcbX="3.099943mm" pcbY="1.199896mm" width="1.999996mm" height="1.0999978mm" shape="rect" />
<smtpad portHints={["pin3"]} pcbX="3.099943mm" pcbY="-1.199896mm" width="1.999996mm" height="1.0999978mm" shape="rect" />
<silkscreenpath route={[{"x":-1.7767300000000432,"y":2.4999950000000126},{"x":-1.7767300000000432,"y":-2.4999441999998453}]} />
<silkscreenpath route={[{"x":-2.100148200000035,"y":-1.9211289999999508},{"x":-2.100148200000035,"y":-2.4999441999998453}]} />
<silkscreenpath route={[{"x":-2.100148200000035,"y":0.47886620000008406},{"x":-2.100148200000035,"y":-0.4788661999999704}]} />
<silkscreenpath route={[{"x":-2.100148200000035,"y":2.4999950000000126},{"x":-2.100148200000035,"y":1.9211290000001782}]} />
<silkscreenpath route={[{"x":2.0998434000000543,"y":-1.9211289999999508},{"x":2.0998434000000543,"y":-2.4999441999998453}]} />
<silkscreenpath route={[{"x":2.0998434000000543,"y":0.47886620000008406},{"x":2.0998434000000543,"y":-0.4788661999999704}]} />
<silkscreenpath route={[{"x":2.0998434000000543,"y":2.4999950000000126},{"x":2.0998434000000543,"y":1.9211290000001782}]} />
<silkscreenpath route={[{"x":-1.2066015999998854,"y":0.7619237999999768},{"x":-1.2066015999998854,"y":1.7779238000000532}]} />
<silkscreenpath route={[{"x":-1.7146016000000373,"y":1.269923800000015},{"x":-0.6986015999999609,"y":1.269923800000015}]} />
<silkscreenpath route={[{"x":-1.4606016000000182,"y":-1.9050762000000532},{"x":-1.4606016000000182,"y":-0.8890761999999768}]} />
<silkscreenpath route={[{"x":2.0998434000000543,"y":2.4999950000000126},{"x":-2.100148200000035,"y":2.4999950000000126}]} />
<silkscreenpath route={[{"x":2.0998434000000543,"y":-2.4999441999998453},{"x":-2.100148200000035,"y":-2.4999441999998453}]} />
<silkscreenpath route={[{"x":0.9523730000000796,"y":0.6349491999999373},{"x":0.7618729999999232,"y":0.6859935211581387},{"x":0.6224173211581956,"y":0.8254492000000937},{"x":0.5713729999999941,"y":1.0159492000000228},{"x":0.6224173211581956,"y":1.2064492000000655},{"x":0.7618729999999232,"y":1.345904878841793},{"x":0.9523730000000796,"y":1.3969491999999946}]} />
<silkscreenpath route={[{"x":0.9523730000000796,"y":2.158949200000052},{"x":1.1428730000000087,"y":2.1079048788418504},{"x":1.28232867884185,"y":1.9684492000001228},{"x":1.3333730000000514,"y":1.7779491999999664},{"x":1.28232867884185,"y":1.5874492000000373},{"x":1.1428730000000087,"y":1.447993521158196},{"x":0.9523730000000796,"y":1.3969491999999946}]} />
<silkscreenpath route={[{"x":1.015873000000056,"y":-2.1590507999999318},{"x":0.8253729999998995,"y":-2.108006478841844},{"x":0.6859173211581719,"y":-1.968550799999889},{"x":0.6348729999999705,"y":-1.77805079999996},{"x":0.6859173211581719,"y":-1.5875507999999172},{"x":0.8253729999998995,"y":-1.448095121158076},{"x":1.015873000000056,"y":-1.3970507999999882}]} />
<silkscreenpath route={[{"x":1.015873000000056,"y":-0.6350507999999309},{"x":1.206372999999985,"y":-0.6860951211581323},{"x":1.3458286788418263,"y":-0.8255507999998599},{"x":1.3968730000000278,"y":-1.0160507999999027},{"x":1.3458286788418263,"y":-1.2065507999998317},{"x":1.206372999999985,"y":-1.3460064788417867},{"x":1.015873000000056,"y":-1.3970507999999882}]} />
<silkscreencircle pcbX="-3.048127mm" pcbY="2.286mm" radius="0.179578mm" />
<silkscreentext text="{NAME}" pcbX="0.012573mm" pcbY="3.4892mm" anchorAlignment="center" fontSize="1mm" />
<fabricationnotepath route={[{"x":-2.2315424000000803,"y":1.0784585999999763},{"x":-2.2315424000000803,"y":1.4594586000000618},{"x":-0.8345424000001458,"y":1.4594586000000618},{"x":-0.8345424000001458,"y":1.0784585999999763},{"x":-2.2315424000000803,"y":1.0784585999999763}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":-1.3308838000000378,"y":0.5588000000000193},{"x":-1.7118838000000096,"y":0.5588000000000193},{"x":-1.7118838000000096,"y":1.9558000000000675},{"x":-1.3308838000000378,"y":1.9558000000000675},{"x":-1.3308838000000378,"y":0.5588000000000193}]} strokeWidth="0mm" isFilled hasStroke={false} />
<fabricationnotepath route={[{"x":-1.2691363999999794,"y":-2.132533199999898},{"x":-1.6501363999999512,"y":-2.132533199999898},{"x":-1.6501363999999512,"y":-0.7355331999999635},{"x":-1.2691363999999794,"y":-0.7355331999999635},{"x":-1.2691363999999794,"y":-2.132533199999898}]} strokeWidth="0mm" isFilled hasStroke={false} />
<courtyardoutline outline={[{"x":-4.349941000000058,"y":2.599982600000203},{"x":4.349941000000058,"y":2.599982600000203},{"x":4.349941000000058,"y":-2.600007999999889},{"x":-4.349941000000058,"y":-2.600007999999889},{"x":-4.349941000000058,"y":2.599982600000203}]} />
      </footprint>}
      cadModel={{
        objUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2488.obj?uuid=6ef4e732a59e44bcbac362674dd9511b",
        stepUrl: "https://modelcdn.tscircuit.com/easyeda_models/assets/C2488.step?uuid=6ef4e732a59e44bcbac362674dd9511b",
        pcbRotationOffset: 90,
        modelOriginPosition: { x: 0.000012699999956566899, y: 0, z: -1.42 },
      }}
      {...props}
    />
  )
}