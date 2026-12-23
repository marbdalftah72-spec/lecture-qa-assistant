# Brand assets

| File | Size | Use |
|---|---|---|
| `logo.svg` | 640×220 | README banner (already embedded in the root README under "Logo and additional examples") |
| `social-preview.svg` | 1280×640 | GitHub social preview source (recommended size) |

Both share one identity: navy `#0f2a43`, blue `#2563eb`, amber `#f59e0b`,
light blue `#bfdbfe` — an open lecture book with a magnifier, for cited
answers retrieved from your own lecture material.

## Applying the social preview (one-time, repository settings)

GitHub's social preview is set in the web UI only; it cannot be committed.
The upload needs a PNG or JPG under 1 MB, so export the SVG first:

1. Export `social-preview.svg` to PNG at 1280×640
   (for example: `ffmpeg -i social-preview.svg social-preview.png`,
   or any SVG editor's export at the same size).
2. Open the repository on GitHub → **Settings** → **General**.
3. Scroll to **Social preview** → **Edit** → **Upload an image** and pick
   the exported PNG.
4. Save, then paste the repository URL into any chat or post composer to
   confirm the preview card shows the new image.

Re-export and re-upload only when the SVG source changes; the committed SVG
stays the single source of truth.
