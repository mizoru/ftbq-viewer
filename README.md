# Quest Graph Viewer

Explore FTB Quests and Better Questing packs in your browser. Open a quest folder, pack ZIP, or `DefaultQuests.json`, or paste a public GitHub repository URL. Drag to pan, scroll to zoom, and select a quest to see its tasks, rewards and dependencies. **Compare versions** shows changes between GitHub revisions.

![Verdant Idea — Casting Metals with its prerequisites and item rewards](screens/verdant.png)

![TownCraft — Better Questing progression from tools to armor](screens/better.png)

## Icons

The build reads [public mod repositories](mods.json) and generates one index per namespace. Run `python tools/build.py` with Python 3.10+ to refresh local indexes. Open the HTML beside the generated `textures/` folder. No mod JARs needed.

Quest files stay in the browser. Icons load from GitHub on demand. Thaumcraft and IC2 use [Faithful 32×](https://github.com/F32Organization/Faithful32-1.12.2) artwork. Some legacy variants, material colors and custom models may be missing or approximate.
