# Portfolio website

The static portfolio site lives in this folder. It is plain HTML and CSS and does not require a build step.

## Publish with GitHub Pages

A custom Actions workflow is included at [the Pages workflow](../.github/workflows/pages.yml). It deploys the contents of this folder whenever a commit changes the website.

One-time repository setting:

1. Open the repository **Settings**.
2. Select **Pages** in the left navigation.
3. Under **Build and deployment**, set **Source** to **GitHub Actions**.
4. Return to the **Actions** tab and open **Deploy portfolio website**. Run it manually once if the latest commit did not start it automatically.
5. After the deployment succeeds, open **Settings → Pages** and use **Visit site**.

For this repository, the expected project-site address is:

`https://danteodinga958-collab.github.io/Dmoc-intl/`

GitHub Pages may not publish until the one-time Source setting is changed. See the [official GitHub Pages instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## CV

The downloadable CV is provided as `Daniel_M_Odinga_CV.pdf` in this folder.
