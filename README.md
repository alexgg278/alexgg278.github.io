# Alex González — alexintheloop portfolio

Personal portfolio for a Senior AI Engineer and Architect, built with Next.js, React, TypeScript, Tailwind CSS and Lenis. Content comes from the CV master in the sibling `job-ai-search` project. Project cards anonymise clients; work experience retains employer and client names. Job-search preferences, negotiations and private notes are not published.

## Run locally

Use Node.js 20.9 or later and npm:

```bash
npm ci
npm run dev
```

Open http://localhost:3000. Stop the server with Ctrl+C.

For a production build:

```bash
npm run build
npm start
```

Before deploying, set `NEXT_PUBLIC_SITE_URL` to your public domain. See `.env.example`. The hostname is used for social sharing URLs. Checks: `npm run lint` and `npm run typecheck`.

## Update your profile

`src/lib/data.ts` stores profile, skills, projects, experience, education, certifications and impact metrics. The community section is empty and automatically hidden. The original owner's content and media have been removed. The downloadable CV is `public/Alex-Gonzalez-CV.pdf`, copied from `job-ai-search/artifacts/cv/CV_no_photo.pdf`; replace it when you update your general CV. The source folder is left intact.

`src/components/ui/MiniUI.tsx` contains illustrative project architecture diagrams. These are not screenshots. Company names belong in `EXPERIENCE`, not project titles, descriptions, diagrams or impact captions.

## Avatar and introduction video

The original avatar was footage of the previous owner, not a 3D model or an avatar generator bundled with the project. Its generated video lived at `public/hero/hero.webm` and `public/hero/hero.mp4`; its poster at `public/hero/poster.webp`; the ID-card photo at `public/portrait-bust.webp`. These have been removed.

The site now uses your processed introduction video in the hero and `public/profile/portrait.webp` on the ID card. An editable initials fallback remains at `public/profile/avatar.svg`. `PROFILE.portrait` selects the image and `PROFILE.heroVideo` controls whether the hero shows video. The generator processes the recording you supply.

To recreate the original treatment:

1. Record a short introduction, standing against a plain light background with even lighting. Save the original recording as `intro.mp4` in the project root (or pass any path with `--src`). Use your own voice; no voice generation service is required.
2. Save your portrait as `portrait.jpg`, or let the script choose a frame from the video.
3. Install FFmpeg and ffprobe, plus Python 3 with numpy and Pillow. The script first checks your PATH, then detects project-local npm binaries automatically:

```bash
npm install --save-dev @ffmpeg-installer/ffmpeg @ffprobe-installer/ffprobe
```

These npm packages do not add `ffmpeg` or `ffprobe` to your shell PATH. Use the wrapper packages above so npm selects your platform; do not install a Linux binary on macOS. If npm reports blocked install scripts, review its approval instructions for those packages. Alternatively, `brew install ffmpeg` installs both system commands. Use a virtual environment for Python packages.
4. Generate the assets:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install numpy pillow
python3 scripts/build-hero-assets.py --src intro.mp4 --photo portrait.jpg
```

The script crops the subject, preserves source tones, resizes with Lanczos, and preserves the selected segment in its original order, including audio (first 20 seconds by default). It stages all exports and publishes them after successful completion. It exports:

- `public/hero/hero.webm` and `public/hero/hero.mp4`
- `public/hero/poster.webp`
- `public/profile/portrait.webp`
- `public/og.jpg`

5. Set `PROFILE.heroVideo` to `true` and `PROFILE.portrait` to `/profile/portrait.webp` in `src/lib/data.ts`. These settings are already enabled for the current assets.
6. The generated `public/og.jpg` is already selected in `src/app/layout.tsx`. The editable source for the current text-based sharing graphic is `public/og.svg`.

The script processes existing recordings; it does not generate an avatar, speech or video from a text prompt. Video is muted when sound is switched off and pauses when the hero leaves view. Reduced-motion mode waits for explicit playback.

## Assets and licences

Fonts in `src/fonts` are self-hosted Inter Tight, Instrument Serif and JetBrains Mono (SIL Open Font License). Shared technology logos in `public/logos` retain Devicon MIT and Simple Icons CC0 notices. Logos identify technologies, not project clients.

## Hero video quality

The page plays generated files in `public/hero`, rather than the root `intro.mp4`. Run `npm run hero` after changing the input. Default output is a 1728 × 2160 canvas, sufficient for the maximum 1040 CSS-pixel hero height at 2× display density. H.264 uses CRF 17, VP9 uses CRF 24, and the poster uses WebP quality 92. The browser prefers MP4. A generated `src/lib/hero-assets.json` records dimensions and a content revision, so regenerated files get fresh playback URLs. The video element preserves aspect ratio with `object-fit: contain`; the CSS stage remains 4:5.

For full 3840-pixel height (larger files and longer encoding):

```bash
python3 scripts/build-hero-assets.py --height 3840
```

This produces a 3072 × 3840 padded canvas for the 4:5 hero, keeping the portrait video inside it at 2160 × 3840 when the full source crop is used. It does not create new detail beyond the source.

Source brightness and skin tones are preserved by default. Automatic global whitening is opt-in with `--whiten-background`, or set `--levels 0.95` explicitly. Global whitening can clip light clothing and skin highlights. CSS uses `mix-blend-mode: darken` on the video stage to merge light background pixels with the paper and reveal the outlined name underneath. Unlike multiply, this avoids darkening every subject pixel. The outer canvas edges are also masked. The selected segment (first 20 seconds by default) plays in order and loops using the browser's native video loop. No crossfade is applied by default.

Export settings can be tuned with `--height`, `--mp4-crf` and `--webm-crf`. Lower CRF means less compression and larger files. The source recording is left intact.

## One-command video pipeline

```bash
python3 scripts/build-hero-assets.py
```

This selects the first **20 seconds** of `intro.mp4` (or all of it when shorter), then:

1. Checks source resolution. Portrait 2160 × 3840 or larger and landscape 3840 × 2160 or larger skip upscaling.
2. Upscales smaller inputs with Lanczos, H.264 CRF 17, original frame rate and AAC audio copied unchanged. Other audio formats are encoded to AAC. Aspect ratio is preserved.
3. Caches the selected 4K segment at `artifacts/hero/intro-4k.mp4`. The cache is reused only when the input contents and selected duration match. Already-4K input is used directly, with no duplicate master or extra encoding pass. The original source is never overwritten.
4. Generates the high-quality web MP4/WebM, poster, portrait, sharing image and cache revision. The web canvas defaults to 1728 × 2160 to suit the current Retina hero layout; the intermediate 4K master and the web rendition serve different purposes.

Skin tones, frame order, audio, atomic export staging, and the app's `darken` edge blending / outlined ALEX remain part of the workflow. No seam crossfade is applied by default. Clips restart naturally after the selected segment.

Change the limit or keep the entire recording:

```bash
python3 scripts/build-hero-assets.py --seconds 30
python3 scripts/build-hero-assets.py --full-length
```

For full 3840-pixel-high web assets as well:

```bash
python3 scripts/build-hero-assets.py --height 3840
```

For an optional crossfaded loop:

```bash
python3 scripts/build-hero-assets.py --seconds 20 --fade 0.5
```

Crossfading overlaps the end with the beginning, shortening the output by the fade duration and potentially overlapping speech. Lanczos increases pixel dimensions; it does not recover detail absent from the source.
