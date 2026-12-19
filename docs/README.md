# Portfolio website

The static portfolio site is built with plain HTML and CSS. It has no build step or JavaScript framework.

## Publish with GitHub Pages

1. Open the repository **Settings**.
2. Select **Pages** in the left navigation.
3. Under **Build and deployment**, choose **Deploy from a branch**.
4. Select branch **main** and folder **/docs**.
5. Save. GitHub will show the published address on the Pages settings screen.

The expected project-site address is:

`https://danteodinga958-collab.github.io/Dmoc-intl/`

The website is not considered live until GitHub Pages reports a successful deployment.

## Included material

- Responsive project portfolio in `index.html` and `styles.css`.
- A source-controlled SVG architecture diagram in `media/`.
- Screenshots captured from the running dashboard and real sample CLI executions in `screenshots/`.
- Four short silent MP4 project walkthroughs and their poster images in `demos/`.
- Links to the project source, tests, and GitHub Actions workflows.

## Regenerate media

The [project demo workflow](../.github/workflows/project-demos.yml) runs the sample workflows and creates MP4 walkthroughs. The [screenshot workflow](../.github/workflows/project-screenshots.yml) captures application and CLI output.

To update the site, edit files in `docs/` and push to `main`. Once Pages is enabled, GitHub republishes the `/docs` folder.
