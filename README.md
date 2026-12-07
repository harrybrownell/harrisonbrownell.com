# harrisonbrownell.com

Static portfolio site — plain HTML/CSS, no build step needed to host.

## Structure
- `index.html` — Work grid (hover a tile for title + client logo)
- `about/` — About, contact, experience, awards
- `work/<project>/` — one folder per project (same URLs as the old Webflow site)
- `style.css` — all styling (colors live at the top in `:root`)
- `site.js` — click-to-enlarge for gallery images
- `CNAME` — custom domain for GitHub Pages

## Hosting on GitHub Pages
1. Create a repo (e.g. `harrisonbrownell.com`) and push these files to the `main` branch.
2. Repo → Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
3. At your domain registrar, point DNS to GitHub:
   - `A` records for the apex (`harrisonbrownell.com`): 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
   - `CNAME` record for `www` → `<your-github-username>.github.io`
4. Back in Settings → Pages, tick "Enforce HTTPS" once the certificate is issued.

## Images
All images and videos live in `assets/` (downloaded by `download-assets.sh`), so the site no longer depends on Webflow.

## Editing
Project text, order and media are defined in `build.py`. After changing it, run `python3 build.py` to regenerate the pages.
`python3 build.py --preview` makes the version used for the Claude preview (embeds become links).
