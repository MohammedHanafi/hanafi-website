# Mohammed Hanafi — personal site

A static site built with [Eleventy](https://www.11ty.dev/), with a "publish" screen at `/admin` powered by [Decap CMS](https://decapcms.org/) so new blog posts don't need any code editing.

## How it's organized

```
src/
  _includes/base.njk   the shared page shell (sidebar, nav, footer)
  _includes/post.njk   the layout each blog post uses
  posts/*.md           one Markdown file per blog post — this is what /admin edits
  index.njk, about.njk, blog.njk, contact.njk, 404.njk
  css/, js/, img/, lib/
  admin/                the Decap CMS editor (config.yml + index.html)
```

The blog list and the home page's featured article are generated from whatever files exist in `src/posts/` — adding a post there (by hand or through `/admin`) is enough; you never touch `blog.html` or create a new page file.

## 1. Test it locally (optional, needs Node.js)

```
npm install
npm run start
```

This serves the site at `http://localhost:8080` and rebuilds on save. `npm run build` builds the production files into `_site/`.

## 2. Put the code on GitHub

Decap CMS needs a Git repository to commit new posts to.

1. Create a new repository on GitHub (or GitLab).
2. Push this folder to it:
   ```
   git init
   git add .
   git commit -m "Initial site"
   git branch -M main
   git remote add origin <your-repo-url>
   git push -u origin main
   ```

## 3. Deploy on Netlify

1. Sign in at [app.netlify.com](https://app.netlify.com) and choose **Add new site → Import an existing project**.
2. Pick the repository. Netlify reads `netlify.toml` automatically, so the build command (`npm run build`) and publish folder (`_site`) are already set.
3. Deploy. You'll get a URL like `yoursite.netlify.app`; you can add your own domain later in **Site configuration → Domain management**.

## 4. Turn on the admin panel (Netlify Identity + Git Gateway)

This is what lets you log in at `/admin` and publish without touching code.

1. In the Netlify site dashboard: **Integrations → Identity → Enable Identity** (in older dashboards: **Site configuration → Identity**).
2. Under Identity settings, set **Registration** to **Invite only** (so strangers can't sign up).
3. Enable **Git Gateway** (under Identity → Services). This is what lets the browser-based CMS commit files to your repo without you handing out a GitHub token.
4. Go to the **Identity** tab and **Invite a user** — invite your own email address. You'll get an email to set a password.
5. Visit `https://yoursite.netlify.app/admin/`, log in, and you'll see a "Blog posts" collection with a **New post** button.

From then on: write a post in the CMS → click **Publish** → it commits a Markdown file to `src/posts/` in your GitHub repo → Netlify rebuilds the site automatically → the post appears on `/blog.html` and the home page.

## 5. Forms (contact + newsletter)

Both forms already have `data-netlify="true"`, which is Netlify's own zero-backend form handling — no PHP, no database. Once the site is deployed on Netlify, submissions show up under **Forms** in your site dashboard, and you can turn on an email notification there so you get pinged per submission. No extra setup needed.

## 6. Adding a domain

Buy a domain from any registrar (Namecheap, Cloudflare, etc.), then in Netlify go to **Domain management → Add a domain** and follow the DNS instructions it gives you. HTTPS is issued automatically once DNS points to Netlify.

## Notes

- The Twitter and LinkedIn links use the handles from the original site; Facebook and Instagram were left out because the original links weren't valid — add them in `src/_data/site.json` once you have the correct profile URLs.
- Post cover images: posts currently render a simple icon cover instead of a photo. To use a real photo per post, add an `image` field in `src/admin/config.yml`'s field list (widget: `image`) and reference `post.data.image` in `blog.njk` and `_includes/post.njk`.

## Search, ads and privacy settings

Everything below lives in `src/_data/site.json`. Empty values mean "switched off".

- `googleSiteVerification` — paste only the `content` value of the tag Google Search Console gives you (the long code). It is added to every page.
- `adsensePublisherId` — your AdSense ID, e.g. `ca-pub-1234567890123456`. When set, the AdSense script is added to every page `<head>`, `/ads.txt` is filled in, and the privacy policy gains an Advertising section.
- `googleAnalyticsId` — Google Analytics only loads after a visitor presses Accept in the cookie banner.
- `siteUrl` — the main address of the site. Change it when you add a custom domain (it feeds the sitemap, canonical tags and structured data).

## What happens during a build

`netlify.toml` runs `scripts/optimize.py` before and after the site is built: uploaded pictures are resized/compressed (nothing wider than 1600px, plus an 800px copy for phones) and the CSS is minified. If Python or Pillow is not available on the build machine, those steps are skipped with a warning and the site still builds.

Page addresses are clean (`/about/`, `/blog/`, ...). The old `.html` addresses redirect to them.

## Article addresses

Every article lives at `/posts/<file name>/`. When you create an article in `/admin`, the **URL slug** box becomes that file name, for example `birmingham-business-school-scholarships-2027` gives `/posts/birmingham-business-school-scholarships-2027/`. Use lowercase words and single hyphens only.

The address is fixed when the article is first published. Editing the title, the text, or even the slug box later does not move it, so shared links and search rankings keep working. To genuinely change an address you would rename the file in `src/posts/` on GitHub and add a redirect from the old address in `netlify.toml`.

## Lesson notes

Notes are organised **Term, then Class, then Subject, then Week**.

To add one, open **Lesson notes** in `/admin`, click **New Lesson notes**, and fill in: Term, Class, Subject, Week number, the topic (Title), an optional description, and the file (PDF works best; keep it under about 5 MB). Publish. You can paste an `https` link instead of uploading a file (for example to Google Drive); the button then says Open.

On the site, `/lesson-notes/` lists every term with buttons for the classes that have notes (with the number of notes). Each button opens a page for that class and term, for example `/lesson-notes/term-1/basic-5/`, with the subjects in curriculum order and the weeks in order. Visitors can search a class page by subject, week or topic.

- The terms, classes and subjects of each level are in `src/_data/curriculum.json`. The dropdowns in `src/admin/config.yml` must list the same names, so change both together (Kindergarten currently uses the subject "General").
- Spelling and capital letters in the old free-text notes don't matter, but Term, Class and Subject must match the lists. A note is left out of the site, and the Netlify build log says why ("Lesson note skipped ..."), if it has no term, class, subject or week number, no usable file, or if its uploaded file cannot be found. Notes made with the very first version of the form (which had no Term, Class and Week) need those filled in once.
- A subject that is not on the usual list for that class is still shown, with a warning in the build log.
- Uploaded files are stored in `src/downloads`. Give each file a different name: uploading a file with the same name as an earlier one replaces it.
- Every download uses your Netlify bandwidth, so keep files small.
- Until the first note is published the page shows a "coming soon" message and is kept out of Google and the sitemap. Class pages only exist once they have a note.

## Menu, top strip, home page and search

- **Main menu:** edit `src/_data/menu.json`. Each item has a label and a url; an item with `children` becomes a dropdown. The `key` decides which item is highlighted (`cat-` plus the category name for categories, or the page's `active` name).
- **Top strip and footer links** (About, Contact, Privacy Policy): `src/_data/quicklinks.json`. They also appear at the bottom of the phone menu. The social icons come from `src/_data/site.json`.
- **Home page:** the newest article is the big featured story, the next two sit beside it, and every category that has articles gets its own block (newest story large, up to three small ones, and a View all link). The order of the blocks is the order in `src/_data/categories.json`.
- **Sidebar** (home, Blog, category pages and articles): search, an About box and the six newest stories. Edit the About text in `src/_includes/sidebar.njk`.
- **Search:** `/search/` searches article titles, categories and excerpts in the visitor's browser, using `/search-index.json`, which is rebuilt on every deploy. It is kept out of Google.

## Scholarship details, sources and pictures (in the editor)

- **Scholarship details** (collapsed box in each article): country, study level, funding, deadline and an official link. They show as small labels on the article and on the cards, the official link becomes an **Apply / Official link** button, and a deadline that has passed is marked **Closed** automatically. The **Scholarship** page gets a search box and filters (country, level, funding, open applications only) as soon as at least one scholarship has these details filled in.
- **Sources**: for news articles, add the name and link of each source. They appear as a list at the end of the article. Fill in **Updated** (existing field) and "Updated on ..." shows next to the date.
- **Cover image description**: a short description of the picture (used as the picture's alt text). Please fill it in for every cover picture.
- **Picture file names**: upload pictures with a descriptive name, for example `young-humanitarian-handbook-training-2026.jpg`, not `images.jpeg` or `514668.jpg`.

## Pages of articles, feed, share pictures

- **All Articles** (`/blog/`) and each category show 12 articles per page with page numbers. The Scholarship category stays on one page so its filters search everything.
- **Categories** are matched ignoring capital letters (POLITICS = Politics). A category that is not in `src/_data/categories.json` (for example Finance) has no page: change that article to one of your categories, or add the new category to that file, to the category list in `src/admin/config.yml`, and to `src/_data/menu.json`.
- **RSS feed**: `/feed.xml` (the 20 newest articles).
- **Share pictures**: an article without a cover picture gets a 1200 x 630 picture (title, category, logo) drawn during the build, so links shared on WhatsApp, Facebook and X show a proper preview. Articles with a cover picture use that picture.
- **Content checks**: the Netlify deploy log lists, in plain English, articles with an unusual or very long web address, a very long title, a missing excerpt, a generic picture name, a missing picture description, or an unknown category. Look for lines starting with `Content check:`.

## Changing an article's web address

The file name in `src/posts/` is the article's address (`my-article.md` is `/posts/my-article/`). For an article that is already published:

1. Rename the file in your project folder (and use only lowercase letters, numbers and hyphens).
2. Add a redirect from the old address to the new one in `netlify.toml` (copy an existing block).
3. `git add .`, `git commit`, `git push`. Old links keep working through the redirect.

New articles get their address from the **URL slug** field; check it before the first publish, because it is permanent afterwards.
