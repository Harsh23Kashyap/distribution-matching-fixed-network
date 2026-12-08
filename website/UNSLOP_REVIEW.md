# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: qa/screenshots/desktop-home.png, qa/screenshots/phone-text-250.png (top section, cropped for reading; the crop was deleted afterwards). Two of the allowed three screenshots were opened.

## Signs found and fixed

- Chart labels rendered large and the zero tick read "+0.0" (desktop). The SVG view box was widened, labels set to 11 px mono, and the zero tick now reads "0".
- Type hierarchy inverted at 250 % text on a phone: the headline was capped by viewport width and came out smaller than the body. The phone sizes now scale with the root size (headline 1.3rem, section headings 1.125rem, lede 1rem), so the headline stays the largest text and the longest words still fit.
- First QA run: comb boxes used aria-label on a plain span (axe aria-prohibited-attr on 5 nodes); they now carry a visually hidden text copy and hide the boxes from assistive tech. The loaded status line was squeezed into a 1 px box; it is now hidden once data loads. The saved case grew on load and shifted the hero (desktop layout shift 0.19); the hero now aligns to the top and the saved case reserves its height.

## Signs checked and not present

No gradients, glows, glass cards, blobs or colored shadows. One accent (ink #203860), used for the primary action, the selected seed, the interval and the gap figures. No emoji or icon set. Sentence case labels, no tracked uppercase, weights 400 to 600. No exclamation marks, hype words or unsourced praise. One main chart; the loss step bars are smaller and different in kind. One primary action in the hero. Motion is limited to a user-started 5 point step-through.

## Left as is

- The chart dot labels sit close together for seeds with similar gaps (100, 106, 104); they stay readable at desktop width.
- Lighthouse mobile performance varied between runs (100, then 80) with the same 9 KB script; the slow run spent 2.2 s in unattributed main-thread work while the laptop load average was about 10.
