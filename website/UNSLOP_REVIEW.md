# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0 (commit 620163e). Screenshots reviewed: qa/screenshots/desktop-home.png, tablet-text-200.png, phone-text-250.png (3 of 3 allowed).

## Signs found and fixed

- Surfaces: the first build had a squared-paper grid behind the page with a fixed overlay. In the full-page screenshot the grid showed only below the first screen, so it read as a broken background. Removed; the page is one flat paper tone.
- Layout shift: the kicker's top margin collapsed through to the body, so the body moved down when data loaded (Lighthouse CLS 0.058 on mobile). Fixed with padding on main and an out-of-flow status line.
- Enlarged text: the score list used a two-column label and value grid that squeezed values at 200% text, and rem paddings left headings in a narrow column at 250%. The list now stacks, container paddings are fixed px, and long headings can wrap.

## Signs checked and absent

- No gradients, glows, gradient text, blobs or glass cards. One accent (mulberry), used on the RARL line, the pressed seed button, the export button and focus rings.
- No uppercase tracked labels, no italics for emphasis, weights 400 and 600 only, tabular figures in the table and scores.
- No emoji or icons; chart markers differ in shape (circle, square, triangle) so colour is not the only cue.
- Copy: no greetings, exclamation marks or hype words. The paper title contains "Robust"; it stays because it is the title.
- One chart, one application view. No load animation; the only motion is the user-started "Add weight" playback.

## Left as is

- The primary contrast sentence appears twice, in the first-screen finding and in the extension section, so each section reads on its own.
- The phone 250% screenshot is about 27,800 px tall and was too small to read as one image; its layout was checked by the QA overflow and narrow-column checks (both pass), not by eye.
