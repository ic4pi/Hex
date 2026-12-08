# Hex — the Hexposed faceless channel

Turns each published masterclass in `hexpo` into a 1080×1920 YouTube Short. No face, no voice, no stock footage, no AI imagery.

- **Words:** pulled straight from the masterclass page (title, kicker, blurb, each part's opening line). Nothing is invented.
- **Photos:** Pexels and Unsplash, searched by masterclass category (override per id in `hex/queries.json`), graded to a dark gold duotone and pushed in slowly behind the sigil so they read as part of the brand, not stock. Credits are written into each `.txt`.
- **Look:** the site's palette and type (near-black, aged gold, violet glow, Cinzel + Cormorant). Each video gets its own geometric sigil, generated from the masterclass id, so no two look alike.
- **Sound:** an original ambient drone and singing-bowl strikes, synthesised per video (no licensed music, no Content ID claims).
- **Ending:** every Short closes on the title and `hexposed.com/masterclasses`.

## Photo keys

```
export PEXELS_API_KEY=...        # pexels.com/api
export UNSPLASH_ACCESS_KEY=...   # unsplash.com/developers (the Access Key, not the secret)
```

Either works; both pools the results. Neither set: renders with the sigil alone. `--no-photos` forces that. Downloads are cached in `.cache/photos/` (git-ignored). Unsplash's download endpoint is pinged for each photo used, per their API terms.

## Make one

```
pip install -r requirements.txt        # pillow, numpy (ffmpeg must be on PATH)
python3 -m hex.make --hexpo ../hexpo --id boundary-reality
python3 -m hex.make --hexpo ../hexpo --all     # every published masterclass
```

Output goes to `out/`: `<id>.mp4`, `<id>.png` (thumbnail frame) and `<id>.txt` (title, description, link, hashtags — paste into YouTube).
Rendering takes about 4–7 minutes per video on a laptop. `HEXPO_PATH` can replace `--hexpo`.

## Files

| Path | What |
|---|---|
| `hex/extract.py` | Reads `masterclasses/topics.json` + the page HTML. Skips UI text, journals, "read next" sections. Whole sentences only. |
| `hex/render.py` | Scene timeline, type, embers, scrim, ffmpeg pipe. |
| `hex/sigil.py` | The per-topic sigil. |
| `hex/audio.py` | The sound bed. |
| `hex/style.py` | Brand colours, fonts, canvas, `SITE`. |
| `fonts/` | Cinzel, Cormorant Garamond, JetBrains Mono (SIL OFL). |
| `samples/` | A rendered example. |

## Channel setup (do once, on YouTube)

- **Name:** Hexposed. **Handle:** @hexposed (or `@hexposedlibrary` if taken).
- **Banner / avatar:** render any sigil from `hex/sigil.py` at 2560×1440 / 800×800 on the site's black. `python3 -c "from hex.sigil import build; build('hexposed')[0].save('avatar.png')"` is a start.
- **Upload cadence:** the Forge publishes 2 masterclasses a day. One Short per new masterclass is the natural rhythm.
- **Description template** is generated per video. Add the site link to the channel About page.
- Upload by hand at first. Automated upload needs a Google Cloud OAuth app and is a separate step.

## Notes

- Masterclasses with fewer than two usable sections are skipped.
- Only `published` topics are used; the 60 queued ones are picked up automatically once the Forge publishes them.
- Voiceover is intentionally absent. To add one later, mix a narration track over `bed.wav` in `hex/make.py` (the scene timings are in `render.build_scenes`).
