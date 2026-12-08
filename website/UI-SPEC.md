# UI spec: adding weight to the pole

## Audience and job
A robotics researcher who knows adversarial RL, reading for two minutes. The page answers one question: when the pole gets heavier, does training against a learned adversary hold up better than training against random pushes of the same size? Second job: let the reader pick one training seed, see all three policies on the same mass axis, and export that seed's evidence.

## Direction
- Product: an independent check of one result from a 2017 adversarial RL paper, with our own control arm.
- Character: patient, exact, a little physical.
- World: a lab bench with a cart-pole rig and a box of slotted weights, results logged on squared notebook paper in dark mulberry ink.
- Moment: the mass chart. Return (0 to 1000) against pole mass multiplier, three lines for one seed, the heavy region shaded.
- Signature: pendulum bobs drawn under the mass axis, each bob's area growing with the multiplier, so the axis itself shows the load being added.

## Type pairing
Headings: Charter, then Iowan Old Style, then Georgia (system serifs, no webfont download). Body and controls: system sans (ui-sans-serif, -apple-system, Segoe UI). Numbers: tabular figures (`font-variant-numeric: tabular-nums`). Sizes in rem only so 200% and 250% text scale cleanly. Weights 400 and 600 only. Sentence case labels, no tracked uppercase.

## Palette (contrast measured in palette.json)
Light: paper #f6f4ef, raised #fffdf8, ink #2a2326, secondary text #5c5257, hairline #d9d2cc, accent mulberry #683848 (RARL line, focus ring, primary button). Random-force arm: slate #4f6370. Baseline: warm grey #7a706a, dashed. Heavy-region wash: #ece6df.
Dark: bg #1d191b, raised #272224, ink #efe9e4, secondary #b9aeb2, hairline #463d41, accent #d9a3b4, slate #9fb3c0, baseline #b5aaa3.
The accent appears on the RARL line, the primary button and focus only.

## Spacing
4px grid: 4, 8, 12, 16, 24, 32, 48. Section gap 48, card padding 24, control gap 8. Content column max 70ch for prose; the bench uses up to 64rem.

## Layout archetype
Lab sheet, single column. Top: question, the finding with its denominator, the control beside it, one saved example (seed 103 preselected, the one seed where the force ratio is defined) and one action (Export this seed). Then the paper half (what it set out to do, method in plain terms, what we reproduced and how close), our half (extension and result), the seed bench (application), then disclosures for methods and limits, evidence, sources and licenses.

## Signature visualisation
One SVG chart, drawn in code from data.json: x = mass multiplier on its own ordinal positions (1, 4, 8, 12, 16, 20, 24, 32), y = return 0 to 1000. Three polylines (RARL solid accent, random solid slate, baseline dashed grey) with point markers of distinct shapes so colour is not the only cue. A row of bobs under the axis scales with the multiplier. The heavy region (12 to 32) is a flat wash with a text label.

## Control states
Seed buttons are a radio group (`aria-pressed`), 44px minimum, hover is a surface step, focus is a 2px accent ring offset 2px, pressed is accent fill with paper text. Export button: idle, focus, and a status line after download. Play button: idle, playing (label becomes Pause), done.

## Motion
One user-started playback, "Add weight": steps through the 8 masses at 600 ms each, highlighting that column and its bob, then stops. Pauses on hidden tab. Under reduced motion the play control is hidden and all masses show at once. No load animations.

## Copy tone
Plain declaratives, numbers with denominators, setup named in every heading that carries a claim. The differing ordering result sits in the study section, framed as a difference in setup.

## References used
1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): ruled out tinted gradients, uppercase eyebrows, glow, equal card rows; set one bright element (the chart).
2. The paper's own Figure 5 (return against test mass): chose return against mass as the one chart so a reader can map ours onto theirs.
3. Physics lab notebook pages: squared-paper hairlines and ink colour for the neutral ramp.
4. /ui skill self-check: rem sizing, 75ch measure, focus-visible, no emoji icons.
