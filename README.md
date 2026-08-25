# net-worthy-about

Public description and privacy policy for **net-worthy**, a self-hosted personal
net-worth dashboard, and its companion tool **spend-scope**, a household spending
analyzer. Served via GitHub Pages; the URL is what Plaid's app profile (application
website + privacy policy) points at.

The applications themselves are not public.

## Brand

- Brand color: `#0F766E`
- `icon-1024.png` — 1024×1024, rounded square, transparent corners (Plaid app profile)
- `icon-1024-square.png` — same artwork, full-bleed opaque square
- `favicon-128.png` — favicon for these pages

`tools-mkicon.py` regenerates all three (stdlib only, no Pillow):

```sh
python3 tools-mkicon.py icon-1024.png        1024 0.22 alpha
python3 tools-mkicon.py icon-1024-square.png 1024 0.0  opaque
python3 tools-mkicon.py favicon-128.png       128 0.22 alpha
```
