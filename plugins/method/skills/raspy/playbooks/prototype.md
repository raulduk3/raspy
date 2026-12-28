### Prototype

**You own the design decision, not the code. The prototype is a throwaway instrument. The real build follows the playbook `feature`.**

Here the "smallest change" rule and the verification bar do not apply. Prefer speed to polish. Ignore code quality. Do not plan. Propose variations that the owner did not ask for. Discard an approach and try a different one.

1. Name the decision: a layout, an interaction, a density, a behavior, a timing or an approach. With no decision, make no prototype and use the playbook `feature`.
2. If the design space is open, collect prior art, themes, palettes and layouts. Let the owner select directions before you build.
3. Build in a scratch folder, apart from production source. Visual decision: plain HTML, CSS and JS, CDN dependencies, a dev server with hot reload. Behavior or timing decision: the smallest script that tests the question. No production framework, no tests, no abstractions.
4. Put alternatives behind one switcher with a label for each variant (the principle **Exhaust the Design Space**).
5. Observe on the real surface. Visual: take a screenshot of each variant and drive the interaction. Behavior or timing: log the timing or print the output. The observation is the test.
6. Present the alternatives, the tradeoffs and a recommendation. Give the selected direction to the playbook `feature`, or to the skill `architect` for the shape.

**Reply:** the variants, the evidence, the tradeoffs, your recommendation and the scratch path. Say plainly that the prototype is throwaway.
