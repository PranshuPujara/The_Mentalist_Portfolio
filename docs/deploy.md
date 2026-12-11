# Deploying

The default and recommended home is **GitHub Pages**, deployed by the workflow in `.github/workflows/pages.yml`. This page covers what that gives you, how to put it on your own domain, how the live figures work, and how to host it somewhere else.

Contents: [GitHub Pages](#github-pages) · [A custom domain](#a-custom-domain) · [Live figures](#live-figures) · [Other hosts](#other-hosts) · [Privacy](#privacy)

---

## GitHub Pages

[Make it yours](make-it-yours.md#4-turn-on-github-pages) walks through the one-time setup. In short: **Settings, then Pages, then Source: GitHub Actions**, then run the **Build and deploy** workflow.

What the workflow does, in order:

1. Checks out your repository and sets up Python.
2. Runs `python3 build.py --strict`. This is the gate: if `profile.json` has a mistake, a leftover `YOUR_...` placeholder, or text from the original portfolio, the run stops here with a message naming the field. Nothing is published.
3. Refreshes the live Codeforces and LeetCode figures (see below). If either site is down, it keeps the last published figures and carries on.
4. Uploads `dist/` and publishes it.

It runs on every push to `main`, every six hours, and whenever you press **Run workflow**.

**Where the site lives.** A repository named `<your-username>.github.io` is served at `https://<your-username>.github.io/`. Any other name is served at `https://<your-username>.github.io/<repository-name>/`. Both work; the page uses only relative addresses.

**Put the address on the repository page.** On the repository's front page, the gear icon beside *About* lets you set the website address. Visitors who find your code then find your site in one click.

---

## Link previews

When someone pastes your address into WhatsApp, LinkedIn, Slack or X, the preview needs an absolute address and a picture. Set `site.url` in `profile.json` to the address from the step above (with a custom domain, use that), run `python3 scripts/og.py` once to draw `images/og.jpg` from your name and title, and build again. The build then adds the canonical link and the preview tags, and publishes the picture next to `index.html`. On GitHub Pages you do not have to set it at all: the deploy workflow passes the address GitHub gives the site to the build (as `SITE_URL`), so previews work from the first deploy. Set `site.url` yourself only for a custom domain. After the first deploy, paste the address into a preview checker (LinkedIn's Post Inspector refreshes its cache) to see it.

## A custom domain

Say you own `example.com` and want the portfolio at `www.example.com` or at `example.com` itself.

1. **Add the domain in GitHub first.** In your repository: **Settings, then Pages, then Custom domain**, type it, and **Save**. (GitHub recommends adding the domain here before changing DNS, and [verifying it](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages), to prevent someone else claiming it.)
2. **Set DNS at your domain registrar.**
   - For a subdomain such as `www`: add a `CNAME` record pointing to `<your-username>.github.io`. Do not include the repository name.
   - For a bare domain (`example.com`): add four `A` records named `@` pointing to `185.199.108.153`, `185.199.109.153`, `185.199.110.153` and `185.199.111.153`. GitHub also publishes four `AAAA` records for IPv6 (`2606:50c0:8000::153` through `2606:50c0:8003::153`).
3. **Wait.** DNS changes can take up to 24 hours to spread, though it is usually minutes.
4. **Tick Enforce HTTPS** in the same Pages settings page once it becomes available (it can take up to a day to appear).

You do **not** need a `CNAME` file in the repository: when a workflow publishes the site, GitHub ignores that file and uses the setting. Check the [GitHub documentation](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) if the addresses above have changed; DNS details are GitHub's to change.

---

## Live figures

The evidence section can show your **current** LeetCode and Codeforces ratings instead of the ones you typed. The page works without this: it shows the figures in `profile.json`, labelled as hand-checked. With it, they update on their own and say how fresh they are.

**No live figures wanted?** Leave all three `handles` empty (`""`). Nothing is then fetched, by the workflow or by a visitor's browser (also set `sync.directCodeforces` to `false` to be explicit), and the figures are simply the ones you typed into the `ledger`. `sync.deductions: false` also hides the small handwritten "observed" and "deduced" notes.

**What you need:** your handles in `handles` (the `codechef` handle is only used for a link), and the `leetcode` and `codeforces` rows in `ledger`.

**How the figures reach the page:**

- On every deploy and every six hours, `scripts/fetch_stats.py` asks Codeforces and LeetCode for your figures and writes `stats.json` next to the page.
- **LeetCode** is only ever fetched this way. LeetCode does not allow a visitor's browser to ask it directly, and the web endpoint the script uses is unofficial, so it can change without notice; if it does, that platform's figures simply stop updating and the rest of the page is unaffected.
- **Codeforces** is fetched this way and also, by default, straight from each visitor's browser, so a visitor sees today's rating even between refreshes. Set `sync.directCodeforces` to `false` to turn that off ([Privacy](#privacy)).
- A tab left open re-reads `stats.json` every `sync.refreshMinutes` (default 10). The cup button under the evidence heading asks again.
- **If a platform is down**, its last figures stay and its timestamp does not move, while the other platform still updates. One bad run never erases good data.

**What is live and what is not:** the LeetCode rating and percentile and the Codeforces rating and title, with the small handwritten notes beside them (peak rating, contests entered, global rank, the change from the last contest). Everything else you wrote in `ledger` (problems solved, CodeChef, ranks, the plain figures) stays exactly as typed. **The film is drawn when the page is built**, so its whiteboard and monitors keep showing the numbers in `profile.json`, even after the evidence section has updated. If your rating moves a lot, update `profile.json` too (see [Keep your numbers in step](make-it-yours.md#keep-your-numbers-in-step)).

**Check it by hand:**

```sh
python3 build.py
python3 scripts/fetch_stats.py
cat dist/stats.json
```

You should see `updated` timestamps instead of `null` for each platform you configured. If one failed, the script says why and exits with an error only when every platform failed.

**Two things about scheduled runs on GitHub:**

- Scheduled workflows start **switched off in a fork** until you enable workflows on the Actions tab.
- In a public repository, GitHub **switches scheduled workflows off after 60 days with no repository activity**. The site keeps working, but the figures stop refreshing. Any commit, or pressing **Run workflow**, starts it again. If you want them to stay fresh without thinking about it, there is no better fix than a small commit now and then.

---

## Other hosts

The output is a static folder, `dist/`, with two files: `index.html` and `stats.json`. Any static host will serve it.

**The simplest way:** build on your own computer and upload the folder.

```sh
python3 build.py --strict
```

Then drag `dist/` onto the host's upload page (Netlify Drop, Cloudflare Pages direct upload, any S3-style bucket, any web server's public folder).

**Building on the host:** for hosts that build for you (Netlify, Vercel, Cloudflare Pages and similar), you need a build step that can run Python 3.8 or newer, which uses no packages and nothing to install:

| Setting | Value |
|---|---|
| Build command | `python3 build.py --strict && python3 scripts/fetch_stats.py` |
| Output directory | `dist` |

(`fetch_stats.py` is optional; leave it off if you do not want live figures. It exits with an error when every platform fails, so append `|| true` if you want the build to carry on regardless.) Check the host's documentation for how to choose the Python version; that is theirs to change.

To keep live figures fresh on such a host you need something to trigger a rebuild on a schedule, such as a deploy hook called by a scheduler. Without that, the figures update only when you push.

---

## Privacy

- The page has **no analytics, no cookies and no third-party scripts or fonts**. Everything it needs is inside `index.html`.
- It stores one thing in the visitor's browser: their light or dark choice, so it is remembered.
- The one network request the page can make is the live Codeforces lookup, **from the visitor's browser straight to Codeforces**, when `directCodeforces` is on. That means Codeforces sees the visitor's address, as it would for any page that embeds its data. If you would rather it did not, set `"directCodeforces": false` in `profile.json`; figures then come only from the scheduled refresh.
- Your email address, if you give one, is in the page in plain text, which is what lets people write to you and also what lets spam programs find it. Leave `email` empty and rely on the other buttons if that worries you.
