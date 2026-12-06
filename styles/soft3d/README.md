# Soft 3D style

Matte pastel 3D shapes, soft shadows, slow camera (three.js r149, WebGL works in the headless Chrome renderer).

How to use for a story:
1. Copy `scene_template.html` to the story folder as `scene.html`, and copy `three.min.js` next to it.
2. Keep the renderer / lights / overlay / caption code. Rewrite only the "story objects" block and the per-line logic inside `draw(t)`.
3. Build simple shapes (boxes, cylinders, spheres) that stand for the story's objects. Keep the palette: bg #EDE4D8, cream #EBDCC6, terracotta #D9785B, teal #5BA8A0, ink #2B2420, accent #F2B544.
4. Line 0's tag must be fully visible at t=0 (no scale-in) so the hook shows on frame 0.
5. Captions sit at y=1320, above the app buttons.
