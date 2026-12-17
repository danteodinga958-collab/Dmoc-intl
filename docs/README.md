# Portfolio website

The static portfolio site lives in this folder. It is plain HTML and CSS and does not require a build step.

## Publish with GitHub Pages

Because the site is static, use the built-in branch publishing source:

1. Open the repository **Settings**.
2. Select **Pages** in the left navigation.
3. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
4. Select branch **main** and folder **/docs**.
5. Click **Save**. GitHub will publish the website and show the public URL on this page.

The expected project-site address is:

`https://danteodinga958-collab.github.io/Dmoc-intl/`

See the [official GitHub Pages publishing-source guide](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). GitHub Pages sites are public, so review all files in `/docs` before enabling publication.

## Included content

- Responsive portfolio website (`index.html` and `styles.css`).
- Actual project screenshots in `screenshots/`, generated from the running dashboard and sample CLI runs.
- Links to the three focused Python projects.
- Downloadable CV: [Daniel_M_Odinga_CV.pdf](Daniel_M_Odinga_CV.pdf).
- GitHub Actions test-status badge and project documentation.

## Update the website

Edit the files in `docs/` and push the changes to `main`. GitHub Pages republishes the `/docs` folder automatically.