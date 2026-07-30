# 📏 AR Ruler — Camera Tape Measure

A camera-based **augmented-reality tape measure**, just like the "AR Ruler / Tape Measure" apps on the app stores — but built as a zero-install **WebXR** web app. Point your phone's camera at the real world, tap to drop points on surfaces, and it measures the real distances between them in AR.

No app store, no SDK, no build step — it's a single `index.html`.

![measure](https://img.shields.io/badge/AR-WebXR-37e0a6) ![no build](https://img.shields.io/badge/build-none-4aa8ff)

---

## What it does

- **Tap-to-measure in AR** — a glowing reticle snaps onto real surfaces (floor, wall, table). Tap **Add point** to drop a marker.
- **Live distance** — as you aim at the next point, a dashed line and a floating label show the distance updating in real time. Tap again to lock the segment.
- **Multi-point tape measure** — keep tapping to measure a path/perimeter segment by segment; each leg gets its own on-surface label.
- **Units** — switch live between **m / cm / in / ft**; all labels and the readout re-format instantly.
- **Undo / Clear** — remove the last point or wipe the scene.
- **Haptics & hints** — vibration feedback and contextual guidance so first-time users know what to do.

Everything is rendered with [Three.js](https://threejs.org/) on top of the WebXR **hit-test** API — the same plane-detection tech the native ARCore/ARKit ruler apps use.

---

## Device support

WebXR immersive-AR is required. In practice that means:

| Platform | Works? | Notes |
|---|---|---|
| **Android + Chrome** | ✅ Yes | Needs an [ARCore-supported](https://developers.google.com/ar/devices) phone. The main target. |
| **Meta Quest Browser** | ✅ Yes | Passthrough AR. |
| **iPhone / iPad (Safari)** | ❌ Not yet | iOS Safari does not expose WebXR AR. Use an Android phone, or see "Native" below. |
| **Desktop Chrome/Edge** | ⚠️ Emulator only | Install the *WebXR API Emulator* extension to click through the UI. |

The landing screen auto-detects support and tells the user exactly what's missing if AR isn't available — it never fails silently.

---

## Run it

WebXR needs a **secure context (HTTPS)** on a real phone — plain `http://` is blocked for camera AR (except on `localhost`). The included dev server handles this by generating a self-signed certificate.

```bash
cd apps/ar-ruler
python serve.py
```

Then, on your Android phone **on the same Wi-Fi**, open the `https://<your-LAN-IP>:8443` URL it prints and accept the certificate warning (**Advanced → Proceed**). Tap **Start measuring** and allow camera access.

**Prefer a real cert / public URL?** Any static host works (GitHub Pages, Netlify, Vercel, `python -m http.server` behind a tunnel):

```bash
npx localtunnel --port 8443        # or ngrok / cloudflared
```

Because it's one static file, you can also just drop `index.html` on any HTTPS host.

> The app loads Three.js from a CDN via an import map, so the device needs internet access on first load. To run fully offline, vendor `three.module.js` locally and point the import map at the local copy.

---

## How to get a good measurement

1. **Scan first.** Slowly pan the phone across the surface so ARCore builds a depth/plane map. The reticle appears once it locks on.
2. **Keep the surface in view** between points — losing tracking resets the world estimate.
3. **Measure along real surfaces.** Hit-testing places points where the camera ray meets a detected plane, so flat, well-lit, textured surfaces are the most accurate. Blank walls and glass are hardest.
4. Expect **±1–3 cm** typical accuracy — good enough for furniture, rooms, and DIY, not for machining.

---

## How it works (for developers)

```
navigator.xr.requestSession('immersive-ar', { requiredFeatures: ['hit-test'] })
        │
        ├─ requestHitTestSource({ space: viewerSpace })   ← ray from screen center
        │
   each XR frame:
        ├─ frame.getHitTestResults(source)  → pose on the nearest real surface
        ├─ move the reticle to that pose
        └─ on "Add point": snapshot the reticle's world position as an anchor
                └─ distance = pointA.distanceTo(pointB)   (meters, in world space)
```

Key pieces in `index.html`:

| Concern | Where |
|---|---|
| Support / HTTPS detection | `detectSupport()` |
| Session + reference spaces | `startAR()` (falls back `local-floor → local`) |
| Per-frame hit-test → reticle | `onFrame()` |
| Placing points & segments | `addPoint()`, `drawSegment()` |
| Live dashed preview + label | `updatePreview()` |
| On-surface distance labels | `makeLabelSprite()` (canvas → sprite, camera-facing) |
| Unit conversion | `UNIT` table + `formatDistance()` |

All distances come straight from WebXR world-space coordinates, which are in **meters** — unit display is pure formatting on top.

---

## Roadmap / ideas

- Area & volume modes (close a polygon to get m²).
- Persist measurements with WebXR **anchors** so they survive tracking jumps.
- Screenshot/share the measured scene.
- iOS support via a native ARKit wrapper (WebXR AR isn't on iOS Safari yet) or [WebXR Viewer](https://apps.apple.com/app/webxr-viewer/id1295998056).

---

## License

Part of the OpenMontage repository; see the repo root `LICENSE`.
