# kindredworks-web

Static mirror of the Kindred Works website (kindredworks.ca), exported from WordPress/Elementor so it can be edited as plain HTML/CSS.

## Layout

| Path | What it is |
| --- | --- |
| `index.html` | Homepage |
| `<page>/index.html` | Each page (`our-way`, `our-team`, `our-projects`, `our-impact`, `contact-us`, `press`, `privacy-policy`, `announcement`) |
| `<project>/index.html` | Project pages (`dunbarton`, `norval`, `portland`, `queenswood`, `regent-park`, `st-james`, `st-lukes`, `trinity`, `westminster`, `westminster-2`, `wexford-heights`, `white-oaks`, `church-of-the-master`) |
| `wp-content/uploads/` | Images, PDFs, brand font (Brown LL) |
| `wp-content/uploads/elementor/css/` | Per-page Elementor CSS (`post-<id>.css`) and global styles |
| `wp-content/plugins/`, `wp-content/themes/`, `wp-includes/` | Elementor / theme / WordPress front-end CSS + JS |
| `_external/use.typekit.net/` | Localized Futura PT font from Adobe Typekit |

All internal links and assets are relative, so the site works from any folder or static host.

## Preview locally

```sh
py -m http.server 8000
# open http://localhost:8000
```

## Editing notes

- Pages are Elementor output: content lives in deeply nested `elementor-*` divs. Shared header/footer markup is **duplicated in every page** — change it in all `index.html` files.
- Page-specific styles are in `wp-content/uploads/elementor/css/post-<id>.css`; the page's `<body>` class `elementor-page-<id>` tells you which file.
- Still wired to the live WordPress site (do not work statically):
  - Contact and newsletter forms submit to `kindredworks.ca/wp-admin/admin-ajax.php`.
  - Google tag `GT-5D4X45J` — previews will record hits in the live analytics property.
  - `wp-json`, `xmlrpc.php`, RSS feed and oEmbed `<link>` tags in each `<head>`.
