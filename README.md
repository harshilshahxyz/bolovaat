# bolovaat

The website for **bolovaat**: the bolovaat-1 speech model (in development, planned for April 2027), the iPhone app that comes first, and the pen it is all headed for.

Live at **https://harshilshahxyz.github.io/bolovaat/**

## Pages

| File | What it is |
| --- | --- |
| `index.html` | The home page. One self-contained file: its styles and script are inline. |
| `privacy.html` | Privacy policy for the iPhone app and this site. |
| `support.html` | Help and contact for the iPhone app. |
| `pages.css` | Styles shared by the two text pages. |

There is no build step.

## The iPhone app

The app's code lives in [xteink-terminal/iphone-app](https://github.com/harshilshahxyz/xteink-terminal/tree/main/iphone-app), next to the e-ink reader firmware it talks to.

The App Store asks for two public links, and these are the ones to give it:

- Privacy Policy URL: `https://harshilshahxyz.github.io/bolovaat/privacy.html`
- Support URL: `https://harshilshahxyz.github.io/bolovaat/support.html`

If the app changes what it does with data, change `privacy.html` and its "Last updated" date in the same commit.

## Preview locally

Open `index.html` in a browser.

## Publish with GitHub Pages

1. Make the repository public (or use a plan that allows Pages on private repositories).
2. Go to Settings → Pages.
3. Under "Build and deployment", choose "Deploy from a branch", then `main` and `/ (root)`.

## Use a custom domain

After buying the domain, add it under Settings → Pages → Custom domain and point the domain's DNS at GitHub Pages as that screen describes. GitHub then redirects the `github.io` addresses above to the new domain, so links already given to the App Store keep working.

## Contact

Early-access and support emails go to harshilshah.nc@gmail.com.
