# bolovaat

The website for **bolovaat**, an iPhone app: you talk, the words turn into text on the phone, and the note shows up on an e-ink reader.

Live at **https://bolovaat.com/**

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

- Privacy Policy URL: `https://bolovaat.com/privacy.html`
- Support URL: `https://bolovaat.com/support.html`

If the app changes what it does with data, change `privacy.html` and its "Last updated" date in the same commit.

## Preview locally

Open `index.html` in a browser.

## Publish with GitHub Pages

1. Make the repository public (or use a plan that allows Pages on private repositories).
2. Go to Settings → Pages.
3. Under "Build and deployment", choose "Deploy from a branch", then `main` and `/ (root)`.

## The custom domain

The site is served at `bolovaat.com`. The `CNAME` file in this folder tells GitHub Pages which domain to answer on, and the domain's DNS (at GoDaddy) points at GitHub Pages: four `A` records for the bare domain and a `CNAME` for `www`.

The older `harshilshahxyz.github.io/bolovaat/` addresses redirect to the domain.

## Contact

Early-access and support emails go to harshilshah.nc@gmail.com.
