# Kindred Works redesign — static site

Plain HTML build of the Claude design in `../design/`. Open `index.html` in any
browser, or serve the folder (e.g. `py -m http.server`). Images and the font are in `assets/`.

- One page per design artboard; `index.html` is the home page. The phone mockups are not
  separate pages — every page is responsive.
- Header and footer are copied into each page. The phone menu uses a few lines of JS.
- The Contact form has no backend: "Get in touch" opens the visitor's email app addressed to
  info@kindredworks.ca.

Rebuilt with `tools/build_redesign.py` (see its docstring) after pulling a new design.
