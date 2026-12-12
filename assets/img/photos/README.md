# Your trip photos

Drop your real travel photos here, one folder per trip:

```
assets/img/photos/
├── japan-2024/
│   ├── cover.jpg
│   ├── kyoto-pagoda.jpg
│   └── ...
├── california-coast/
└── ...
```

## What works best

- **Cover photo:** landscape (horizontal), at least 1600px wide. This is the big image at the top of the trip page.
- **In-page photos:** 4–8 per trip, landscape or portrait, at least 1200px on the long edge.
- **Format:** `.jpg` or `.webp` is perfect. Keep files under ~500 KB if you can.
- **Alt text:** write one plain sentence describing the photo. It helps blind visitors and Google.
- **Privacy:** check for faces, number plates, hotel room numbers or documents you'd rather not publish.

## Naming

Lowercase, hyphens, no spaces:

`kyoto-pagoda-dusk.jpg`, not `IMG_4821.JPG`.

## How to use them

Once the files are in a folder, the matching trip page can point at them instead of
the current Unsplash images, for example:

```html
<img src="assets/img/photos/japan-2024/cover.jpg" alt="The pagoda at Yasaka at dusk" ...>
```

Tell me the folder path and the trip details and I'll wire them into the pages.
