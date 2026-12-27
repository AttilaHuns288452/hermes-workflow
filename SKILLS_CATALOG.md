# Skill Catalog: Hermes Workflow Repository

**577 repository skills · clean live-matched subset**

The full tree currently holds **577** `SKILL.md` files across **44** categories, mirrored directly from the maintainer's active `~/.hermes/skills` workflow (excluding heavy media packs and private/client-referencing skills).

> **Count rule:** the repository count is the exact number of `SKILL.md` files in `skills/`. Verify your live profile with `hermes skills list`.

## `aris/` (7)

| Skill | Path | Description |
|---|---|---|
| `auto-review-loop` | `skills/aris/auto-review-loop/SKILL.md` | Autonomous multi-round research review loop: an independent reviewer subagent scores a research artifact each round, the executor fixes,... |
| `citation-audit` | `skills/aris/citation-audit/SKILL.md` | Zero-context verification that every bibliographic entry in the paper is real, correctly attributed, and used in a context the cited pape... |
| `experiment-audit` | `skills/aris/experiment-audit/SKILL.md` | Audit experiment integrity before claiming results. Uses cross-model review (external reviewer backend) to check for fake ground truth, s... |
| `integrity-forensics` | `skills/aris/integrity-forensics/SKILL.md` | Run the Anti-Autoresearch integrity-forensics sweep (span-anchored evidence ledger → independent auditors propose findings → a rules-only... |
| `kill-argument` | `skills/aris/kill-argument/SKILL.md` | Two-thread adversarial review: a fresh reviewer constructs the strongest 200-word rejection memo, then a second fresh reviewer defends th... |
| `novelty-check` | `skills/aris/novelty-check/SKILL.md` | Verify research idea novelty against recent literature. Use when user says "查新", "novelty check", "有没有人做过", "check novelty", or wants to... |
| `paper-claim-audit` | `skills/aris/paper-claim-audit/SKILL.md` | Zero-context verification that every number, comparison, and scope claim in the paper matches raw result files. Uses a fresh cross-model... |

## `autonomous-ai-agents/` (30)

| Skill | Path | Description |
|---|---|---|
| `agent-browser` | `skills/autonomous-ai-agents/agent-browser/SKILL.md` | Browser automation CLI for AI agents. Use when the user needs to interact with websites, including navigating pages, filling forms, click... |
| `agent-merge-conflict-arbiter` | `skills/autonomous-ai-agents/agent-merge-conflict-arbiter/SKILL.md` | Neutral arbiter for merge conflicts between two agents. |
| `agent-patterns` | `skills/autonomous-ai-agents/agent-patterns/SKILL.md` | Distilled agent-engineering patterns from captured production prompts (Claude Code agents/skills, Codex plan mode, Cursor, Perplexity Dee... |
| `antigravity-cli` | `skills/autonomous-ai-agents/antigravity-cli/SKILL.md` | Operate the Antigravity CLI (agy): plugins, auth, sandbox. |
| `blackbox` | `skills/autonomous-ai-agents/blackbox/SKILL.md` | Delegate coding tasks to the Blackbox AI multi-model CLI. |
| `claude-code` | `skills/autonomous-ai-agents/claude-code/SKILL.md` | Delegate coding to Claude Code CLI (features, PRs). |
| `codex` | `skills/autonomous-ai-agents/codex/SKILL.md` | Delegate coding to OpenAI Codex CLI (features, PRs). |
| `core-identity-guard` | `skills/autonomous-ai-agents/core-identity-guard/SKILL.md` | Permanent identity guardrail  -  safety rules, file system protection, secrets handling, prompt injection immunity, and self-protection.... |
| `dynamic-workflow` | `skills/autonomous-ai-agents/dynamic-workflow/SKILL.md` | Plan-in-code fan-outs, adversarial verification, waves. |
| `engineering-skills-setup` | `skills/autonomous-ai-agents/engineering-skills-setup/SKILL.md` | Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before... |
| `hermes-agent` | `skills/autonomous-ai-agents/hermes-agent/SKILL.md` | Configure, extend, or contribute to Hermes Agent. |
| `hermes-cli-automation` | `skills/autonomous-ai-agents/hermes-cli-automation/SKILL.md` | Use when adding MCP servers or skills to Hermes. |
| `hermes-kanban-setup` | `skills/autonomous-ai-agents/hermes-kanban-setup/SKILL.md` | Set up Hermes built-in Kanban board. The default profile handles orchestration  -  KANBAN_GUIDANCE auto-injects the decompose/route/compl... |
| `hermes-multiagent-team` | `skills/autonomous-ai-agents/hermes-multiagent-team/SKILL.md` | Build a coordinated multi-agent specialist team in Hermes. |
| `honcho` | `skills/autonomous-ai-agents/honcho/SKILL.md` | Configure and troubleshoot Honcho memory for Hermes. |
| `lightrag-knowledge-graph` | `skills/autonomous-ai-agents/lightrag-knowledge-graph/SKILL.md` | Query the local skill knowledge graph semantically. |
| `memory-never-forget` | `skills/autonomous-ai-agents/memory-never-forget/SKILL.md` | Memory system v4.13: Dual-layer structure (todos for execution + knowledge for strategy) with Dream/Refinement memory mechanisms. |
| `merge-reconciler` | `skills/autonomous-ai-agents/merge-reconciler/SKILL.md` | Neutral third-party resolution of agent merge conflicts. |
| `opencode` | `skills/autonomous-ai-agents/opencode/SKILL.md` | Delegate coding to OpenCode CLI (features, PR review). |
| `opensandbox` | `skills/autonomous-ai-agents/opensandbox/SKILL.md` | Use when agent code must run in an isolated Docker sandbox. |
| `plugin-creator` | `skills/autonomous-ai-agents/plugin-creator/SKILL.md` | Create and scaffold plugin directories for Codex with a required `.codex-plugin/plugin.json`, optional plugin folders/files, and baseline... |
| `skill-creator` | `skills/autonomous-ai-agents/skill-creator/SKILL.md` | Guide for creating effective skills. This skill should be used when users want to create a new skill (or update an existing skill) that e... |
| `skill-installer` | `skills/autonomous-ai-agents/skill-installer/SKILL.md` | Install Codex skills into $CODEX_HOME/skills from a curated list or a GitHub repo path. Use when a user asks to list installable skills,... |
| `skill-issue` | `skills/autonomous-ai-agents/skill-issue/SKILL.md` | Find out why a coding-agent skill won't fire  -  grade each SKILL.md A-F on activation, simulate which skill a prompt triggers, and flag... |
| `skill-library-publication` | `skills/autonomous-ai-agents/skill-library-publication/SKILL.md` | Use when the public repo drifts or needs a clean-up pass. |
| `skill-scanner` | `skills/autonomous-ai-agents/skill-scanner/SKILL.md` | Scan agent skills for security issues before adoption. Detects prompt injection, malicious code, excessive permissions, secret exposure,... |
| `task-observer` | `skills/autonomous-ai-agents/task-observer/SKILL.md` | Monitors task execution for skill improvement opportunities: logs patterns, user corrections and methodology worth preserving to the work... |
| `team-alignment-traceability` | `skills/autonomous-ai-agents/team-alignment-traceability/SKILL.md` | Use when aligning shared requirements across specialists. |
| `virtual-desktop` | `skills/autonomous-ai-agents/virtual-desktop/SKILL.md` | Use when agents must click/type off the user's screen. |
| `xkiro-agent-harness` | `skills/autonomous-ai-agents/xkiro-agent-harness/SKILL.md` | Use xKCode CLI as an agent shell with our skills and MCPs. |

## `blender/` (18)

| Skill | Path | Description |
|---|---|---|
| `Blender` | `skills/blender/SKILL.md` | Control Blender from the shell via Flue - a Python bridge to bpy without an MCP server. |
| `blender-3d-modeling` | `skills/blender/blender-3d-modeling/SKILL.md` | Blender 3D Modeling: Blender 3D suite running headless in the cloud. Use when an agent needs blender 3d modeling, render turntable videos... |
| `blender-convert-2d-3d` | `skills/blender/blender-convert-2d-3d/SKILL.md` | Reconstruct a Blender relief or full model from supplied imagery with explicit depth and hidden-surface assumptions. |
| `blender-convert-3d-2d` | `skills/blender/blender-convert-3d-2d/SKILL.md` | Convert Blender models into consistent 2D views, sprites or sprite sheets using fixed cameras and frame metadata. |
| `blender-create-environment` | `skills/blender/blender-create-environment/SKILL.md` | Build a coherent Blender environment or modular scene from a setting; use for rooms, landscapes and scene assembly. |
| `blender-create-greybox` | `skills/blender/blender-create-greybox/SKILL.md` | Quickly communicate a spatial, layout, or silhouette idea in Blender with the fewest clear primitives; use before detailed modeling or as... |
| `blender-create-model` | `skills/blender/blender-create-model/SKILL.md` | Create or refine a Blender mesh from a subject and dimensions; use for individual props or characters, not whole environment assembly. |
| `blender-create-visual-target-2d` | `skills/blender/blender-create-visual-target-2d/SKILL.md` | Generate or interpret a prompt-specific 2D visual target and 3D direction brief. Start as a parallel target worker for every new Blender... |
| `blender-game-export` | `skills/blender/blender-game-export/SKILL.md` | Export Blender assets for a specified game engine with scale, pivot, material and animation checks. |
| `blender-light-camera` | `skills/blender/blender-light-camera/SKILL.md` | Compose Blender shots and establish lighting, exposure and camera settings; use before final rendering. |
| `blender-materials` | `skills/blender/blender-materials/SKILL.md` | Create and tune Blender materials and shader nodes for requested surfaces or render styles. |
| `blender-mcp` | `skills/blender/blender-mcp/SKILL.md` | Blender MCP expert for scene inspection, Python scripting, GLTF export, and material/animation extraction. Activate when: (1) using Blend... |
| `blender-procedural-geometry` | `skills/blender/blender-procedural-geometry/SKILL.md` | Create editable Geometry Nodes or Python generators in Blender with controlled parameters and reproducible output. |
| `blender-render` | `skills/blender/blender-render/SKILL.md` | Render existing Blender scenes to still images or frame sequences with preview checks and verified outputs. |
| `blender-review-optimize` | `skills/blender/blender-review-optimize/SKILL.md` | Audit and optimize Blender asset cost while measuring appearance and downstream behavior. |
| `blender-rig-animate` | `skills/blender/blender-rig-animate/SKILL.md` | Rig Blender assets and create named animation clips with deformation and motion checks. |
| `blender-setup` | `skills/blender/blender-setup/SKILL.md` | Quickly check the Hermes `blender` MCP (uvx blender-mcp; tool `mcp__blender__execute_blender_code`) connection with fresh evidence, deepe... |
| `blender-uv-bake` | `skills/blender/blender-uv-bake/SKILL.md` | Unwrap Blender meshes and bake source detail into target texture maps; use for UV layout and texture baking. |

## `blockchain/` (3)

| Skill | Path | Description |
|---|---|---|
| `evm` | `skills/blockchain/evm/SKILL.md` | Read-only EVM client: wallets, tokens, gas across 8 chains. |
| `hyperliquid` | `skills/blockchain/hyperliquid/SKILL.md` | Hyperliquid market data, account history, trade review. |
| `solana` | `skills/blockchain/solana/SKILL.md` | Query Solana wallets, tokens, txs, and NFTs in USD. |

## `communication/` (2)

| Skill | Path | Description |
|---|---|---|
| `one-three-one-rule` | `skills/communication/one-three-one-rule/SKILL.md` | 1-3-1 decision briefs: problem, three options, one pick. |
| `setup-writing-style` | `skills/communication/setup-writing-style/SKILL.md` | Learn how the user writes from their own sent messages and documents, and build a voice profile so future drafts sound like them instead... |

## `creative/` (89)

| Skill | Path | Description |
|---|---|---|
| `60fps-animation` | `skills/creative/60fps-animation/SKILL.md` | Use when fixing janky or layout-thrashing animation. |
| `accessible-animation` | `skills/creative/accessible-animation/SKILL.md` | Use when adding reduced-motion support to web animation. |
| `ad-creative-video` | `skills/creative/ad-creative-video/SKILL.md` | Use when making animated ads or ad variants. |
| `after-effects` | `skills/creative/after-effects/SKILL.md` | Use when scripting or exporting in After Effects. |
| `ai-presenter-video` | `skills/creative/ai-presenter-video/SKILL.md` | Make a verified AI presenter video from script + image. |
| `animated-infographic` | `skills/creative/animated-infographic/SKILL.md` | Use when making animated infographics with icons and stats. |
| `animation-principles` | `skills/creative/animation-principles/SKILL.md` | Use when fixing stiff, floaty, or robotic animation. |
| `archify` | `skills/creative/archify/SKILL.md` | Create polished, validated architecture, workflow, sequence, data-flow, and lifecycle/state diagrams as explorable standalone HTML with i... |
| `architecture-diagram` | `skills/creative/architecture-diagram/SKILL.md` | Dark-themed SVG architecture/cloud/infra diagrams as HTML. |
| `ascii-animation` | `skills/creative/ascii-animation/SKILL.md` | Use when making animated ASCII art or terminal motion. |
| `ascii-art` | `skills/creative/ascii-art/SKILL.md` | ASCII art: pyfiglet, cowsay, boxes, image-to-ascii. |
| `ascii-video` | `skills/creative/ascii-video/SKILL.md` | ASCII video: convert video/audio to colored ASCII MP4/GIF. |
| `audiocraft-audio-generation` | `skills/creative/audiocraft-audio-generation/SKILL.md` | AudioCraft: MusicGen text-to-music, AudioGen text-to-sound. |
| `audiogram` | `skills/creative/audiogram/SKILL.md` | Use when turning a podcast or audio track into video. |
| `baoyu-article-illustrator` | `skills/creative/baoyu-article-illustrator/SKILL.md` | Article illustrations: type × style × palette consistency. |
| `baoyu-comic` | `skills/creative/baoyu-comic/SKILL.md` | Knowledge comics (知识漫画): educational, biography, tutorial. |
| `baoyu-infographic` | `skills/creative/baoyu-infographic/SKILL.md` | Infographics: 21 layouts x 21 styles (信息图, 可视化). |
| `beat-sync-editing` | `skills/creative/beat-sync-editing/SKILL.md` | Use when syncing edits or motion to music beats. |
| `brag` | `skills/creative/brag/SKILL.md` | Turn the current project website into a short, polished, shareable launch video using Hyperframes. Use when someone says "/brag", "let's... |
| `brag-slim` | `skills/creative/brag-slim/SKILL.md` | Turn a project directory or a website URL into a short, shareable launch video with music, motion, and share copy. One file, no bundled a... |
| `brand-motion-guidelines` | `skills/creative/brand-motion-guidelines/SKILL.md` | Use when defining motion tokens or brand rules. |
| `caption-animation` | `skills/creative/caption-animation/SKILL.md` | Use when adding word-level animated captions. |
| `chart-animation` | `skills/creative/chart-animation/SKILL.md` | Use when turning data or CSVs into animated charts. |
| `cinematic-pipeline` | `skills/creative/cinematic-pipeline/SKILL.md` | Code-driven 3D cinematic video production using Blender via the cinematic-pipeline Python package. Use when the user wants to generate Bl... |
| `claude-design` | `skills/creative/claude-design/SKILL.md` | Design one-off HTML artifacts (landing, deck, prototype). |
| `client-revisions` | `skills/creative/client-revisions/SKILL.md` | Use when managing motion-project revisions or scope. |
| `color-motion` | `skills/creative/color-motion/SKILL.md` | Use when building or debugging color in motion video. |
| `comfyui` | `skills/creative/comfyui/SKILL.md` | Generate images, video, and audio via diffusion workflows. |
| `concept-diagrams` | `skills/creative/concept-diagrams/SKILL.md` | Generate flat, minimal educational SVG visuals as HTML. |
| `countdown-video` | `skills/creative/countdown-video/SKILL.md` | Use when making a frame-accurate countdown. |
| `creative-ideation` | `skills/creative/creative-ideation/SKILL.md` | Generate ideas via named methods from creative practice. |
| `design-md` | `skills/creative/design-md/SKILL.md` | Author/validate/export Google's DESIGN.md token spec files. |
| `diagram-animation` | `skills/creative/diagram-animation/SKILL.md` | Use when revealing diagrams or animated charts. |
| `draw-your-font` | `skills/creative/draw-your-font/SKILL.md` | Turn a handwriting photo into an installable TTF font. |
| `dream-loop` | `skills/creative/dream-loop/SKILL.md` | Build stunning 3D scenes via a concept-art fidelity loop. |
| `earshot` | `skills/creative/earshot/SKILL.md` | Listen with earshot whenever you must judge, choose, trim, verify or compare sound you cannot hear - picking a sound effect, music or amb... |
| `excalidraw` | `skills/creative/excalidraw/SKILL.md` | Hand-drawn Excalidraw JSON diagrams (arch, flow, seq). |
| `explainer-video` | `skills/creative/explainer-video/SKILL.md` | Use when making a short animated explainer. |
| `flow-ad-video` | `skills/creative/flow-ad-video/SKILL.md` | Use when generating product ads via Google Flow (flow-mcp). |
| `gsap-web` | `skills/creative/gsap-web/SKILL.md` | Use when building GSAP scroll or layout motion. |
| `humanizer` | `skills/creative/humanizer/SKILL.md` | Humanize text: strip AI-isms and add real voice. |
| `hyperframes-html-render` | `skills/creative/hyperframes-html-render/SKILL.md` | Render MP4/WebM videos from HTML compositions. |
| `isometric-animation` | `skills/creative/isometric-animation/SKILL.md` | Use when making 2.5D isometric scenes or diagrams. |
| `javascript-animation` | `skills/creative/javascript-animation/SKILL.md` | Use when drawing zero-asset animation in JavaScript. |
| `kanban-video-orchestrator` | `skills/creative/kanban-video-orchestrator/SKILL.md` | Plan and run multi-agent video production pipelines. |
| `kinetic-typography` | `skills/creative/kinetic-typography/SKILL.md` | Use when animating headlines, captions, or kinetic type. |
| `launch-video` | `skills/creative/launch-video/SKILL.md` | Use when making a launch, teaser, or product hype video. |
| `logo-animation` | `skills/creative/logo-animation/SKILL.md` | Use when animating a logo, icon, or brand reveal. |
| `lottie-animation` | `skills/creative/lottie-animation/SKILL.md` | Use when integrating Lottie or dotLottie animations. |
| `lower-thirds` | `skills/creative/lower-thirds/SKILL.md` | Use when making transparent lower thirds or overlays. |
| `manim` | `skills/creative/manim/SKILL.md` | Use when making math or technical animations with Manim. |
| `map-animation` | `skills/creative/map-animation/SKILL.md` | Use when animating maps, routes, or geographic highlights. |
| `meme-generation` | `skills/creative/meme-generation/SKILL.md` | Create meme PNGs from templates with Pillow text overlay. |
| `micro-interaction` | `skills/creative/micro-interaction/SKILL.md` | Use when polishing hover, press, toggle, or toast motion. |
| `motion-art-direction` | `skills/creative/motion-art-direction/SKILL.md` | Use when directing motion tone, pacing, or hierarchy. |
| `motion-background` | `skills/creative/motion-background/SKILL.md` | Use when making animated gradients or particle backgrounds. |
| `motion-design` | `skills/creative/motion-design/SKILL.md` | Use when designing motion timing, easing, or choreography. |
| `motion-pricing` | `skills/creative/motion-pricing/SKILL.md` | Use when pricing or quoting a motion project. |
| `p5js` | `skills/creative/p5js/SKILL.md` | p5.js sketches: gen art, shaders, interactive, 3D. |
| `page-transition-animation` | `skills/creative/page-transition-animation/SKILL.md` | Use when implementing animated page transitions. |
| `particle-system` | `skills/creative/particle-system/SKILL.md` | Use when building confetti, smoke, sparks, or particles. |
| `photo-slideshow` | `skills/creative/photo-slideshow/SKILL.md` | Use when turning photos into a music-synced slideshow. |
| `pixel-art` | `skills/creative/pixel-art/SKILL.md` | Pixel art w/ era palettes (NES, Game Boy, PICO-8). |
| `presentation-video` | `skills/creative/presentation-video/SKILL.md` | Use when turning a slide deck into a motion video. |
| `pretext` | `skills/creative/pretext/SKILL.md` | Build creative browser demos with DOM-free text layout. |
| `product-demo-video` | `skills/creative/product-demo-video/SKILL.md` | Use when turning UI screens into product demos. |
| `promo-video` | `skills/creative/promo-video/SKILL.md` | Use when making promotional or price-reveal videos. |
| `real-sound` | `skills/creative/real-sound/SKILL.md` | Build premium, realistic soundtracks for code-made videos and animations from real licensed recordings - launch films, product and featur... |
| `remotion-video` | `skills/creative/remotion-video/SKILL.md` | Use when making programmatic videos with Remotion. |
| `shader-glsl` | `skills/creative/shader-glsl/SKILL.md` | Use when writing GLSL shaders or visual transitions. |
| `short-form-video` | `skills/creative/short-form-video/SKILL.md` | Use when making a TikTok, Reel, or YouTube Short. |
| `shot-composition` | `skills/creative/shot-composition/SKILL.md` | Use when planning motion-frame composition or safe areas. |
| `simple-english` | `skills/creative/simple-english/SKILL.md` | Rewrite text to ASD-STE100 Simplified Technical English. |
| `sketch` | `skills/creative/sketch/SKILL.md` | Throwaway HTML mockups: 2-3 design variants to compare. |
| `social-media-content-calendar` | `skills/creative/social-media-content-calendar/SKILL.md` | Plan multi-platform social campaigns: briefs to posting. |
| `songwriting-and-ai-music` | `skills/creative/songwriting-and-ai-music/SKILL.md` | Songwriting craft and Suno AI music prompts. |
| `soundtrack` | `skills/creative/soundtrack/SKILL.md` | Use when composing or syncing music for animation. |
| `svg-animation` | `skills/creative/svg-animation/SKILL.md` | Use when animating SVG strokes, paths, or icons. |
| `talking-head-b-roll` | `skills/creative/talking-head-b-roll/SKILL.md` | Use when adding motion-graphics b-roll to video. |
| `tesseract-design-projects` | `skills/creative/tesseract-design-projects/SKILL.md` | Use when building Tesseract design cards with tsrct. |
| `testimonial-video` | `skills/creative/testimonial-video/SKILL.md` | Use when making animated customer quote videos. |
| `text-message-animation` | `skills/creative/text-message-animation/SKILL.md` | Use when animating a text-message story video. |
| `threejs-animation` | `skills/creative/threejs-animation/SKILL.md` | Use when animating Three.js or React Three Fiber. |
| `touchdesigner-mcp` | `skills/creative/touchdesigner-mcp/SKILL.md` | Control TouchDesigner via twozero MCP. |
| `unreal-mcp` | `skills/creative/unreal-mcp/SKILL.md` | Automate Unreal Engine editor scenes, actors, and renders. |
| `video-delivery-specs` | `skills/creative/video-delivery-specs/SKILL.md` | Use when preparing video export specs or safe areas. |
| `whiteboard-animation` | `skills/creative/whiteboard-animation/SKILL.md` | Use when making a hand-drawn explainer. |
| `wrapped-video` | `skills/creative/wrapped-video/SKILL.md` | Use when making personalized data recap videos. |
| `youtube-intro-outro` | `skills/creative/youtube-intro-outro/SKILL.md` | Use when making YouTube intros, outros, or end cards. |

## `data-science/` (3)

| Skill | Path | Description |
|---|---|---|
| `dataviz` | `skills/data-science/dataviz/SKILL.md` | Produce a chart, graph, dashboard, or any data visualization that reads as one system - elegant, accessible, and consistent in light and... |
| `jupyter-notebook` | `skills/data-science/jupyter-notebook/SKILL.md` | Iterative Python via live Jupyter kernel (hamelnb). |
| `statistical-analysis` | `skills/data-science/statistical-analysis/SKILL.md` | Run assumption-checked statistical analyses with effect sizes and power. |

## `decide/` (1)

| Skill | Path | Description |
|---|---|---|
| `decide` | `skills/decide/SKILL.md` | Master orchestrator that runs on every prompt, selects and sequences the appropriate skills, injects context, and enforces execution orde... |

## `design/` (3)

| Skill | Path | Description |
|---|---|---|
| `design-dna` | `skills/design/design-dna/SKILL.md` | Extract, define, and apply visual Design DNA (design tokens, style, visual effects) from screenshots, images, or URLs as a structured JSO... |
| `product-site-design` | `skills/design/product-site-design/SKILL.md` | Use when building or QAing static product sites for Attila. |
| `ui-ux-pro-max` | `skills/design/ui-ux-pro-max/SKILL.md` | Search structured UI/UX guidance for design tasks. |

## `desktop/` (2)

| Skill | Path | Description |
|---|---|---|
| `linux-gui-automation` | `skills/desktop/linux-gui-automation/SKILL.md` | Use when a Linux GUI has no CLI/API. Drive with xdotool. |
| `linux-hardware-troubleshooting` | `skills/desktop/linux-hardware-troubleshooting/SKILL.md` | Use when laptop backlight, RGB, or fan control fails. |

## `development/` (12)

| Skill | Path | Description |
|---|---|---|
| `android-qa` | `skills/development/android-qa/SKILL.md` | Run evidence-driven Android QA on an approved emulator. |
| `capacitor-mobile` | `skills/development/capacitor-mobile/SKILL.md` | Use when building or fixing a Capacitor app. |
| `demo-account-recovery` | `skills/development/demo-account-recovery/SKILL.md` | Use when asked for an app's demo or test login. |
| `expo-mobile` | `skills/development/expo-mobile/SKILL.md` | Use when building an Expo or React Native app. |
| `frontend-prototype-shipping` | `skills/development/frontend-prototype-shipping/SKILL.md` | Use when shipping a frontend-only brief on a UI prototype. |
| `git-repo-hygiene` | `skills/development/git-repo-hygiene/SKILL.md` | Use when committing/pushing or auditing a repo for secrets. |
| `llm-gateway-model-authenticity-probe` | `skills/development/llm-gateway-model-authenticity-probe/SKILL.md` | Verify if a gateway really serves the claimed model. |
| `nextjs-hydration` | `skills/development/nextjs-hydration/SKILL.md` | Fix SSR/hydration errors in Next.js apps  -  React error |
| `patch-hygiene` | `skills/development/patch-hygiene/SKILL.md` | Use when batch-patching files or claiming an edit landed. |
| `pdf-fidelity-audit` | `skills/development/pdf-fidelity-audit/SKILL.md` | Use when a site must reproduce a supplied PDF faithfully. |
| `runtime-verification` | `skills/development/runtime-verification/SKILL.md` | Use before committing or shipping any nontrivial change that has a runtime surface: run the actual app, drive the changed flow end-to-end... |
| `threejs-black-model-debug` | `skills/development/threejs-black-model-debug/SKILL.md` | Use when a three.js model renders black or invisible. |

## `devops/` (17)

| Skill | Path | Description |
|---|---|---|
| `actual-setup` | `skills/devops/actual-setup/SKILL.md` | Set up Actual Computer (actual.inc) inference in Hermes. |
| `backup-verification` | `skills/devops/backup-verification/SKILL.md` | Use when verifying backups are complete and restorable. |
| `discord-meeting-minutes` | `skills/devops/discord-meeting-minutes/SKILL.md` | Configure a Hermes Discord bot as a silent meeting recorder. |
| `docker-management` | `skills/devops/docker-management/SKILL.md` | Manage Docker containers, images, volumes, and Compose. |
| `error-recovery` | `skills/devops/error-recovery/SKILL.md` | Structured retry and fallback plans for tool failures. |
| `hermes-s6-container-supervision` | `skills/devops/hermes-s6-container-supervision/SKILL.md` | Modify or debug s6 services in the Hermes Docker image. |
| `inference-sh-cli` | `skills/devops/inference-sh-cli/SKILL.md` | Run 150+ AI apps (image, video, LLM) via inference.sh CLI. |
| `lan-share` | `skills/devops/lan-share/SKILL.md` | Use when sharing files with a Windows laptop over Ethernet. |
| `llm-provider-wiring` | `skills/devops/llm-provider-wiring/SKILL.md` | Use when pointing an app's LLM path at a provider or model. |
| `netlify-deploy` | `skills/devops/netlify-deploy/SKILL.md` | Deploy web projects to Netlify using the Netlify CLI (`npx netlify`). Use when the user asks to deploy, host, publish, or link a site/rep... |
| `pinggy-tunnel` | `skills/devops/pinggy-tunnel/SKILL.md` | Zero-install localhost tunnels over SSH via Pinggy. |
| `process-control` | `skills/devops/process-control/SKILL.md` | Use when managing dev servers or background processes. |
| `safe-process-kill` | `skills/devops/safe-process-kill/SKILL.md` | Use when killing a dev server or background process. |
| `self-healing-automation` | `skills/devops/self-healing-automation/SKILL.md` | Use when writing repair scripts, watchdogs, or health jobs. |
| `static-site-github-pages-deploy` | `skills/devops/static-site-github-pages-deploy/SKILL.md` | Deploy Vite/Astro/static sites to GitHub Pages by building, copying output to repo root, and pushing. Covers the stale-index.html pitfall... |
| `vm-guest-driving` | `skills/devops/vm-guest-driving/SKILL.md` | Use when driving or resizing a libvirt VM or qcow2 disk. |
| `watchers` | `skills/devops/watchers/SKILL.md` | Poll RSS, JSON APIs, and GitHub with watermark dedup. |

## `dogfood/` (1)

| Skill | Path | Description |
|---|---|---|
| `adversarial-ux-test` | `skills/dogfood/adversarial-ux-test/SKILL.md` | Roleplay a hostile user to find and triage UX pain points. |

## `email/` (1)

| Skill | Path | Description |
|---|---|---|
| `agentmail` | `skills/email/agentmail/SKILL.md` | Give the agent its own inbox: send and receive email. |

## `external/` (3)

| Skill | Path | Description |
|---|---|---|
| `jobs-to-be-done` | `skills/external/designer-skills/design-research/skills/jobs-to-be-done/SKILL.md` | Map user Jobs-to-Be-Done with functional, emotional, and social dimensions plus outcome expectations. Use when reframing product decision... |
| `systematic-debugging-classic` | `skills/external/superpowers/superpowers/skills/systematic-debugging/SKILL.md` | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| `web-design-engineer` | `skills/external/garden-skills/garden-skills/skills/web-design-engineer/SKILL.md` | Build polished visual web artifacts with HTML/CSS/JavaScript/React: pages, dashboards, prototypes, slide decks, animations, UI mockups, a... |

## `finance/` (16)

| Skill | Path | Description |
|---|---|---|
| `100m-leads` | `skills/finance/100m-leads/SKILL.md` | Builds lead generation systems using Alex Hormozi's Core Four framework (warm outreach, content, cold outreach, paid ads), lead magnets,... |
| `3-statement-model` | `skills/finance/3-statement-model/SKILL.md` | Build integrated IS/BS/CF financial workbooks in Excel. |
| `adsense-compliance` | `skills/finance/adsense-compliance/SKILL.md` | Prepares content/fan websites for Google AdSense review. Covers the #1 rejection reason (copyrighted images), thin content, missing legal... |
| `asset-allocation` | `skills/finance/asset-allocation/SKILL.md` | Determine how to distribute capital across asset classes using strategic and tactical allocation frameworks. Use when the user asks about... |
| `business-design` | `skills/finance/business-design/SKILL.md` | A practitioner's toolkit for thinking and communicating as a designer in a business context  -  reading financials, mapping competitive l... |
| `comps-analysis` | `skills/finance/comps-analysis/SKILL.md` | Build comparable-company valuation workbooks in Excel. |
| `content-strategy` | `skills/finance/content-strategy/SKILL.md` | Define what content a product needs, how it should be structured, and who owns it. |
| `dcf-model` | `skills/finance/dcf-model/SKILL.md` | Build discounted cash flow valuation workbooks in Excel. |
| `lbo-model` | `skills/finance/lbo-model/SKILL.md` | Build leveraged buyout workbooks with IRR/MOIC in Excel. |
| `llmquant-data` | `skills/finance/llmquant-data/SKILL.md` | Router skill for LLMQuant Data primitive workflows. Use when the user needs SEC filings, 13F holders, macro snapshots, or source-grounded... |
| `merger-model` | `skills/finance/merger-model/SKILL.md` | Build M&A accretion/dilution workbooks in Excel. |
| `polymarket` | `skills/finance/polymarket/SKILL.md` | Query Polymarket: markets, prices, orderbooks, history. |
| `pricing-page` | `skills/finance/pricing-page/SKILL.md` | Use when designing or rewriting a high-converting SaaS pricing page (structure, plan design, copywriting, SEO/AEO, FAQs, layout patterns,... |
| `quant-backtest-guard` | `skills/finance/quant-backtest-guard/SKILL.md` | Audit Python quantitative trading backtests statically for look-ahead bias, full-sample leakage, zero friction, and crypto perp funding o... |
| `stocks` | `skills/finance/stocks/SKILL.md` | Stock quotes, history, search, compare, crypto via Yahoo. |
| `ux-psychology` | `skills/finance/ux-psychology/SKILL.md` | UX psychology for landing, pricing, onboarding, checkout. |

## `frontend-design/` (54)

| Skill | Path | Description |
|---|---|---|
| `9-somboon` | `skills/frontend-design/9-somboon/SKILL.md` | Specializes in creating detailed prompts for AI image generation. |
| `aa-style-data-site` | `skills/frontend-design/aa-style-data-site/SKILL.md` | Use when building Artificial Analysis-style data sites. |
| `agency-grid-layout-minimal` | `skills/frontend-design/agency-grid-layout-minimal/SKILL.md` | Create a minimal agency design system with a disciplined editorial grid, oversized typography, quiet uppercase utility labels, restrained... |
| `apple-design` | `skills/frontend-design/apple-design/SKILL.md` | 苹果设计原则与流体交互动效知识库，源自 WWDC 设计演讲，为 Web 平台翻译的 17 条交互设计原则 |
| `blue-cloudy-clean-modern` | `skills/frontend-design/blue-cloudy-clean-modern/SKILL.md` | Create a clean modern design system with a luminous blue sky atmosphere, soft drifting cloud light, minimal white framing, and serene pre... |
| `blue-laser-clean-glass-layout` | `skills/frontend-design/blue-laser-clean-glass-layout/SKILL.md` | Create a clean dark glass layout system with a thin blue laser atmosphere, frosted premium shells, and polished dashboard structure. |
| `book-serif-index` | `skills/frontend-design/book-serif-index/SKILL.md` | Create an archival book-reader design system with serif-led pages, mono index navigation, aged paper surfaces, margin notes, and a premiu... |
| `bright-green-tech-system-webgl` | `skills/frontend-design/bright-green-tech-system-webgl/SKILL.md` | Create a bright-green technical design system with structured split layouts, hard-framed dark surfaces, mono utility labels, and a promin... |
| `clean-minimal-beige-light-mode` | `skills/frontend-design/clean-minimal-beige-light-mode/SKILL.md` | Create a clean minimal beige light-mode design system with warm neutral shells, quiet process grids, restrained accent color, and elegant... |
| `creative-brief` | `skills/frontend-design/creative-brief/SKILL.md` | Use when turning a vague motion request into a brief. |
| `dark-blue-contrasting-clean` | `skills/frontend-design/dark-blue-contrasting-clean/SKILL.md` | Create a dark-blue clean design system with strong contrast, cobalt gradient feature blocks, crisp framed structure, and restrained premi... |
| `dark-glass-clean-layout` | `skills/frontend-design/dark-glass-clean-layout/SKILL.md` | Create a dark glass layout system with frosted premium shells, clean multi-column workspace structure, floating data cards, and restraine... |
| `design-handoff-boards` | `skills/frontend-design/design-handoff-boards/SKILL.md` | Build 390x844 HTML boards for Figma html.to.design import. |
| `design-prototype-transplant` | `skills/frontend-design/design-prototype-transplant/SKILL.md` | Apply a static HTML prototype's design (Open Design exports with DESIGN-HANDOFF.md/DESIGN-MANIFEST.json) to an existing app  -  token ext... |
| `design-taste-frontend` | `skills/frontend-design/design-taste-frontend/SKILL.md` | Senior UI/UX Engineer. Architect digital interfaces overriding default LLM biases. Enforces metric-based rules, strict component architec... |
| `dither-laser-dark-mode` | `skills/frontend-design/dither-laser-dark-mode/SKILL.md` | Create a dark premium design system that combines near-black surfaces, subtle ordered-dither texture, and a thin accent-colored laser atm... |
| `figma-board-ops` | `skills/frontend-design/figma-board-ops/SKILL.md` | Use when delivering HTML boards to Figma. |
| `figma-create-design-system-rules` | `skills/frontend-design/figma-create-design-system-rules/SKILL.md` | Generates custom design system rules for the user's codebase. Use when user says "create design system rules", "generate rules for my pro... |
| `figma-html-import` | `skills/frontend-design/figma-html-import/SKILL.md` | Build import-safe HTML screens for Figma import. |
| `framed-grid-layout` | `skills/frontend-design/framed-grid-layout/SKILL.md` | Create minimal framed grid layouts with thin visible boundary lines, L-shaped corner brackets, subtle diagonal line texture, and strict s... |
| `framed-tech-dark-border-gradient` | `skills/frontend-design/framed-tech-dark-border-gradient/SKILL.md` | Create a framed dark technical design system with border-gradient shells, asymmetrical grid panels, mono utility labeling, and restrained... |
| `frontend-design` | `skills/frontend-design/SKILL.md` | Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, ty... |
| `funky-purple-container-tech` | `skills/frontend-design/funky-purple-container-tech/SKILL.md` | Create a dark container-led technical design system with fuchsia-purple accents, layered rounded shells, crisp frame lines, and playful f... |
| `glass-dark-mode-clock` | `skills/frontend-design/glass-dark-mode-clock/SKILL.md` | Create a dark glass design system with frosted shells, soft beam grids, circular clock-like calibration dials, and precise sci-fi instrum... |
| `glass-dark-ui` | `skills/frontend-design/glass-dark-ui/SKILL.md` | Build dark-mode glassmorphism interfaces with readable contrast, frosted surfaces, and gradient borders using a pseudo-element mask. Use... |
| `glassmorphism` | `skills/frontend-design/glassmorphism/SKILL.md` | Use when building animated frosted-glass UI. |
| `gpt-taste` | `skills/frontend-design/gpt-taste/SKILL.md` | Elite UX/UI & Advanced GSAP Motion Engineer. Enforces Python-driven true randomization for layout variance, strict AIDA page structure, w... |
| `high-contrast-skeuomorphic-clean` | `skills/frontend-design/high-contrast-skeuomorphic-clean/SKILL.md` | Create a high-contrast clean skeuomorphic design system with molded dark surfaces, crisp light separation, tactile inset depth, and restr... |
| `high-end-visual-design` | `skills/frontend-design/high-end-visual-design/SKILL.md` | Teaches the AI to design like a high-end agency. Defines the exact fonts, spacing, shadows, card structures, and animations that make a w... |
| `html-prototype-build` | `skills/frontend-design/html-prototype-build/SKILL.md` | Use when building an HTML prototype or mockup from a brief. |
| `image-first-grid-layout` | `skills/frontend-design/image-first-grid-layout/SKILL.md` | Create an image-led grid design system with full-bleed photography, structural guide lines, anchored content blocks, and restrained techn... |
| `imagegen` | `skills/frontend-design/imagegen/SKILL.md` | Generate or edit raster images when the task benefits from AI-created bitmap visuals such as photos, illustrations, textures, sprites, mo... |
| `impeccable` | `skills/frontend-design/impeccable/SKILL.md` | Design, redesign, critique, or polish frontend UI: websites, landing pages, dashboards, app shells, forms, settings, onboarding, empty st... |
| `industrial-brutalist-ui` | `skills/frontend-design/industrial-brutalist-ui/SKILL.md` | Raw mechanical interfaces fusing Swiss typographic print with military terminal aesthetics. Rigid grids, extreme type scale contrast, uti... |
| `landing-page` | `skills/frontend-design/landing-page/SKILL.md` | Use when designing or rewriting a high-converting landing page (single-offer page) for SaaS/apps/services. Covers structure, layout patte... |
| `light-mode-paper-technical` | `skills/frontend-design/light-mode-paper-technical/SKILL.md` | Create a light-mode technical design system with warm paper surfaces, dark outer framing, subtle diagonal texture, precise bracketed geom... |
| `mesh-gradient-dark-blue-clean` | `skills/frontend-design/mesh-gradient-dark-blue-clean/SKILL.md` | Create a futuristic, premium, clean dark-blue mesh-gradient design system across background rendering, hero shell, navigation, floating n... |
| `minimalist-ui` | `skills/frontend-design/minimalist-ui/SKILL.md` | Clean editorial-style interfaces. Warm monochrome palette, typographic contrast, flat bento grids, muted pastels. No gradients, no heavy... |
| `motion-polish` | `skills/frontend-design/motion-polish/SKILL.md` | Use when adding or auditing motion or polish in a web app. |
| `motion-verification` | `skills/frontend-design/motion-verification/SKILL.md` | Use when proving UI animations run visibly in a browser. |
| `nested-container-clean-agency` | `skills/frontend-design/nested-container-clean-agency/SKILL.md` | Create a clean agency design system built from nested containers, with an outer editorial shell, inset dark feature blocks, rounded premi... |
| `openui` | `skills/frontend-design/openui/SKILL.md` | Generative UI with OpenUI: build apps and agents whose model responses render as live interfaces. Use when the task involves OpenUI, Open... |
| `orange-clean-paper-saas` | `skills/frontend-design/orange-clean-paper-saas/SKILL.md` | Create a clean paper-toned SaaS design system with warm neutrals, orange accent signals, rounded premium forms, and polished product illu... |
| `prototype` | `skills/frontend-design/prototype/SKILL.md` | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels rig... |
| `prototype-transplant` | `skills/frontend-design/prototype-transplant/SKILL.md` | Apply an exported HTML design prototype (Open Design exports, Figma HTML drops, financeprototypeapp-style archives with DESIGN-HANDOFF.md... |
| `redesign-existing-projects` | `skills/frontend-design/redesign-existing-projects/SKILL.md` | Upgrades existing websites and apps to premium quality. Audits current design, identifies generic AI patterns, and applies high-end desig... |
| `sensenova-image-gen` | `skills/frontend-design/sensenova-image-gen/SKILL.md` | Use when the user asks to generate an image. Free on xKiro. |
| `skeuomorphic-ui` | `skills/frontend-design/skeuomorphic-ui/SKILL.md` | Create skeuomorphic web UI surfaces with layered gradients, stacked inner and outer shadows, reflective gradient borders, micro texture,... |
| `split-layout-technical` | `skills/frontend-design/split-layout-technical/SKILL.md` | Create a technical split-screen design system with dual panels, fine frame lines, mono metadata, quiet editorial typography, and premium... |
| `tech-green-dark-mode-modern` | `skills/frontend-design/tech-green-dark-mode-modern/SKILL.md` | Create a modern dark-mode technical design system with matte-black surfaces, emerald signal accents, mono system labeling, framed dashboa... |
| `technical-wireframe-info-layout` | `skills/frontend-design/technical-wireframe-info-layout/SKILL.md` | Create a monochrome technical wireframe design system with exploded 3D structure, connector annotations, sparse information labels, and p... |
| `text-to-image-free` | `skills/frontend-design/text-to-image-free/SKILL.md` | Free AI text-to-image generation. Turn text descriptions into images. No API key required. Supports multiple models via Pollinations.ai f... |
| `ui-states` | `skills/frontend-design/ui-states/SKILL.md` | Design and build the UI states agents forget: first use, empty, loading, error, offline, no results, long content, permission denied and... |
| `web-design-guidelines` | `skills/frontend-design/web-design-guidelines/SKILL.md` | Review UI code for Web Interface Guidelines compliance. Use when asked to "review my UI", "check accessibility", "audit design", "review... |

## `gaming/` (9)

| Skill | Path | Description |
|---|---|---|
| `linux-anticheat-gaming` | `skills/gaming/linux-anticheat-gaming/SKILL.md` | Use when a Proton game is blocked by EAC/BattlEye. |
| `minecraft-modpack-server` | `skills/gaming/minecraft-modpack-server/SKILL.md` | Host modded Minecraft servers (CurseForge, Modrinth). |
| `proton-game-crash-triage` | `skills/gaming/proton-game-crash-triage/SKILL.md` | Use when a Proton game crashes, black-screens or lags. |
| `renpy-mod-installation` | `skills/gaming/renpy-mod-installation/SKILL.md` | Use when installing or layering Ren'Py mods and submods. |
| `renpy-vn-crash-fixes` | `skills/gaming/renpy-vn-crash-fixes/SKILL.md` | Use when a Ren'Py/DDLC mod crashes or a control no-ops. |
| `roblox-game-development` | `skills/gaming/roblox-game-development/SKILL.md` | Use when building or verifying a Roblox Luau/Rojo game. |
| `steam-proton-launch-fixes` | `skills/gaming/steam-proton-launch-fixes/SKILL.md` | Use when a Steam Proton game won't launch or dies fast. |
| `wine-app-crash-fixes` | `skills/gaming/wine-app-crash-fixes/SKILL.md` | Use when a Windows app under Wine crashes at a fixed action. |
| `wine-game-modding` | `skills/gaming/wine-game-modding/SKILL.md` | Use when modding Windows games under Wine or fixing mods. |

## `github/` (7)

| Skill | Path | Description |
|---|---|---|
| `github-auth` | `skills/github/github-auth/SKILL.md` | GitHub auth setup: HTTPS tokens, SSH keys, gh CLI login. |
| `github-code-review` | `skills/github/github-code-review/SKILL.md` | Review PRs: diffs, inline comments via gh or REST. |
| `github-fork-pr` | `skills/github/github-fork-pr/SKILL.md` | Use when gh cannot create a PR from a fork. Submit on web. |
| `github-issue-to-pr` | `skills/github/github-issue-to-pr/SKILL.md` | Carry a GitHub issue to a verified PR with honest CI state. |
| `github-issues` | `skills/github/github-issues/SKILL.md` | Create, triage, label, assign GitHub issues via gh or REST. |
| `github-pr-workflow` | `skills/github/github-pr-workflow/SKILL.md` | GitHub PR lifecycle: branch, commit, open, CI, merge. |
| `github-repo-management` | `skills/github/github-repo-management/SKILL.md` | Clone/create/fork repos; manage remotes, releases. |

## `health/` (1)

| Skill | Path | Description |
|---|---|---|
| `fitness-nutrition` | `skills/health/fitness-nutrition/SKILL.md` | Workout planning, macros, and body metrics via wger/USDA. |

## `marketing/` (1)

| Skill | Path | Description |
|---|---|---|
| `campaign-execution` | `skills/marketing/campaign-execution/SKILL.md` | Plan and draft evidence-driven marketing campaigns (Workflow B) combining RMBC copywriting, one-variable ad tests, CRO landing variants,... |

## `media/` (7)

| Skill | Path | Description |
|---|---|---|
| `gif-search` | `skills/media/gif-search/SKILL.md` | Search/download GIFs from Tenor via curl + jq. |
| `heartmula` | `skills/media/heartmula/SKILL.md` | HeartMuLa: Suno-like song generation from lyrics + tags. |
| `openmontage-production` | `skills/media/openmontage-production/SKILL.md` | Full OpenMontage video production pipeline wrapper. When the user asks to make, create, produce, or render any video content  -  animated... |
| `rea-video` | `skills/media/rea-video/SKILL.md` | Use when asked how a video was made. Shot-by-shot video forensics: live / AI / 3D / code, plus a remake plan. |
| `songsee` | `skills/media/songsee/SKILL.md` | Audio spectrograms/features (mel, chroma, MFCC) via CLI. |
| `video-ad-production` | `skills/media/video-ad-production/SKILL.md` | Produce finished, verified multi-aspect video advertisements (Workflow D) using Edge TTS voiceover, synced SRT/ASS subtitles, Pillow/Tess... |
| `youtube-content` | `skills/media/youtube-content/SKILL.md` | YouTube transcripts to summaries, threads, blogs. |

## `mlops/` (13)

| Skill | Path | Description |
|---|---|---|
| `evaluating-code-models` | `skills/mlops/evaluation/evaluating-code-models/SKILL.md` | Benchmark code-generation models with reproducible pass@k tasks. |
| `evaluating-llms-harness` | `skills/mlops/evaluation/evaluating-llms-harness/SKILL.md` | lm-eval-harness: benchmark LLMs (MMLU, GSM8K, etc.). |
| `huggingface-hub` | `skills/mlops/huggingface-hub/SKILL.md` | HuggingFace hf CLI: search/download/upload models, datasets. |
| `instructor` | `skills/mlops/instructor/SKILL.md` | Structured LLM outputs validated with Pydantic. |
| `llama-cpp` | `skills/mlops/inference/llama-cpp/SKILL.md` | llama.cpp local GGUF inference + HF Hub model discovery. |
| `ml-data-leakage-guard` | `skills/mlops/data-quality/ml-data-leakage-guard/SKILL.md` | Check ML features and preprocessing for prediction-time leakage. |
| `modal` | `skills/mlops/modal/SKILL.md` | Serverless GPU cloud for ML jobs and model APIs. |
| `nemo-curator` | `skills/mlops/nemo-curator/SKILL.md` | Curate LLM training data: dedupe, filter, PII redaction. |
| `serving-llms-vllm` | `skills/mlops/inference/serving-llms-vllm/SKILL.md` | vLLM: high-throughput LLM serving, OpenAI API, quantization. |
| `shap` | `skills/mlops/explainability/shap/SKILL.md` | Explain ML predictions and feature contributions with SHAP. |
| `transformer-lens-interpretability` | `skills/mlops/interpretability/transformer-lens-interpretability/SKILL.md` | Inspect transformer internals with activation caching and patching. |
| `weights-and-biases` | `skills/mlops/evaluation/weights-and-biases/SKILL.md` | W&B: log ML experiments, sweeps, model registry, dashboards. |
| `whisper` | `skills/mlops/whisper/SKILL.md` | Transcribe and translate speech in 99 languages. |

## `note-taking/` (3)

| Skill | Path | Description |
|---|---|---|
| `obsidian` | `skills/note-taking/obsidian/SKILL.md` | Read, search, create, and edit notes in the Obsidian vault. Also covers Obsidian Flavored Markdown (wikilinks, callouts, embeds, properti... |
| `obsidian-codebase-graph` | `skills/note-taking/obsidian-codebase-graph/SKILL.md` | Map a codebase into an interconnected Obsidian vault as folder, file, and symbol notes linked by code relationships. Use when the user as... |
| `obsidian-knowledge-graph` | `skills/note-taking/obsidian-knowledge-graph/SKILL.md` | Scan an Obsidian vault and produce an interactive knowledge graph: nodes (folders, notes, code blocks, tags, concepts) plus edges (contai... |

## `opencode-power-pack/` (1)

| Skill | Path | Description |
|---|---|---|
| `code-reviewer` | `skills/opencode-power-pack/code-reviewer/SKILL.md` | Review code for bugs, logic errors, security vulnerabilities, code quality issues, and adherence to project conventions, using confidence... |

## `ops/` (2)

| Skill | Path | Description |
|---|---|---|
| `google-colab-gpu` | `skills/ops/google-colab-gpu/SKILL.md` | Use when a Python job needs >4GB GPU. Runs it on Colab. |
| `startup-operations` | `skills/ops/startup-operations/SKILL.md` | Track startup projects, department KPIs, financial ledger entries, ADRs, 7-day LLM token telemetry, weekly executive digests, and Startup... |

## `orchestration/` (2)

| Skill | Path | Description |
|---|---|---|
| `planning-mode` | `skills/orchestration/planning-mode/SKILL.md` | Plan→approve→execute workflow for complex tasks. |
| `subagent-playbook` | `skills/orchestration/subagent-playbook/SKILL.md` | Patterns for getting reliable work out of subagents: strict read-only sandboxing, depth-vs-breadth role separation, recall-biased finding... |

## `payments/` (3)

| Skill | Path | Description |
|---|---|---|
| `mpp-agent` | `skills/payments/mpp-agent/SKILL.md` | Pay HTTP 402 APIs via Machine Payments Protocol (MPP). |
| `stripe-link-cli` | `skills/payments/stripe-link-cli/SKILL.md` | Agent payments via Stripe Link  -  cards, SPT, approvals. |
| `stripe-projects` | `skills/payments/stripe-projects/SKILL.md` | Provision SaaS services + sync creds via Stripe Projects. |

## `productivity/` (20)

| Skill | Path | Description |
|---|---|---|
| `box` | `skills/productivity/box/SKILL.md` | Box manages cloud files, sharing, search, and metadata. |
| `checkpoint` | `skills/productivity/checkpoint/SKILL.md` | Save and resume session state for long-running tasks. |
| `google-forms-automation` | `skills/productivity/google-forms-automation/SKILL.md` | Use when wiring, backfilling or verifying a Google Form. |
| `google-workspace` | `skills/productivity/google-workspace/SKILL.md` | Gmail, Calendar, Drive, Docs, Sheets via gws CLI or Python. |
| `markdown-exporter` | `skills/productivity/markdown-exporter/SKILL.md` | Convert Markdown text to professional document formats (DOCX, PPTX, XLSX, PDF, HTML, CSV, JSON, XML, LaTeX, IPYNB, code files). CLI tool... |
| `mcp-integrations` | `skills/productivity/mcp-integrations/SKILL.md` | MCP server setup patterns and integration workflows for Hermes Agent. Covers: adding MCP servers to config.yaml, configuring stdio/HTTP t... |
| `nano-pdf` | `skills/productivity/nano-pdf/SKILL.md` | Edit text in existing PDFs via natural-language prompts. |
| `notion` | `skills/productivity/notion/SKILL.md` | Notion API + ntn CLI: pages, databases, markdown, Workers. |
| `ocr-and-documents` | `skills/productivity/ocr-and-documents/SKILL.md` | Extract text from PDFs/scans (pymupdf, marker-pdf). |
| `ph-marketplace-price-research` | `skills/productivity/ph-marketplace-price-research/SKILL.md` | Use when price-hunting in PH marketplaces. Find best value. |
| `project-context` | `skills/productivity/project-context/SKILL.md` | Use when the user says 'add to our context' or hands docs. |
| `project-documentation` | `skills/productivity/project-documentation/SKILL.md` | Generate structured documentation folder for a codebase  -  overview, architecture, modules, data flow, dependencies, gaps. Creates 6 sub... |
| `scraping-bot-walled-sites` | `skills/productivity/scraping-bot-walled-sites/SKILL.md` | Get content from sites that block scrapers (Reddit, Cloudflare-walled forums). Use when web_extract/firecrawl/web_search 403, refuse the... |
| `self-verification` | `skills/productivity/self-verification/SKILL.md` | Use to detect drift and maintain honest behavior. |
| `session-history-mining` | `skills/productivity/session-history-mining/SKILL.md` | Recover past prompts and transcripts from Hermes' sessions. |
| `session-librarian` | `skills/productivity/session-librarian/SKILL.md` | Organize sessions by prompt: find, rename, archive, prune. |
| `shop` | `skills/productivity/shop/SKILL.md` | Shop catalog search, checkout, order tracking, returns. |
| `structured-memory` | `skills/productivity/structured-memory/SKILL.md` | Use for memory management and cross-session recall. |
| `supabase` | `skills/productivity/supabase/SKILL.md` | Use when doing ANY task involving Supabase. Triggers: Supabase products (Database, Auth, Edge Functions, Realtime, Storage, Vectors, Cron... |
| `task-tracker` | `skills/productivity/task-tracker/SKILL.md` | Per-task todo tracking with priorities and blockers. |

## `remotion/` (12)

| Skill | Path | Description |
|---|---|---|
| `remotion-best-practices` | `skills/remotion/remotion-best-practices/SKILL.md` | Router for all Remotion skills |
| `remotion-captions` | `skills/remotion/remotion-captions/SKILL.md` | Transcribing, displaying and animating captions |
| `remotion-create` | `skills/remotion/remotion-create/SKILL.md` | Create a new Remotion video |
| `remotion-docs` | `skills/remotion/remotion-docs/SKILL.md` | Search Remotion documentation |
| `remotion-interactivity` | `skills/remotion/remotion-interactivity/SKILL.md` | Structure Remotion markup for interactivity |
| `remotion-maps` | `skills/remotion/remotion-maps/SKILL.md` | Remotion Map animation knowledge |
| `remotion-markup` | `skills/remotion/remotion-markup/SKILL.md` | Content, animation and effects best practices |
| `remotion-multimedia` | `skills/remotion/remotion-multimedia/SKILL.md` | Interacting with Mediabunny |
| `remotion-render` | `skills/remotion/remotion-render/SKILL.md` | Export a Remotion video |
| `remotion-saas` | `skills/remotion/remotion-saas/SKILL.md` | Build an app with Remotion |
| `remotion-studio` | `skills/remotion/remotion-studio/SKILL.md` | Preview a Remotion video |
| `remotion-upgrade` | `skills/remotion/remotion-upgrade/SKILL.md` | Upgrade Remotion, and related packages |

## `research/` (26)

| Skill | Path | Description |
|---|---|---|
| `agent-reach` | `skills/research/agent-reach/SKILL.md` | MUST USE when user wants to research/search/look up/find anything on the internet  -  e.g. "research this topic", "do a deep dive on X",... |
| `arxiv` | `skills/research/arxiv/SKILL.md` | Search arXiv papers by keyword, author, category, or ID. |
| `blogwatcher` | `skills/research/blogwatcher/SKILL.md` | Monitor blogs and RSS/Atom feeds via blogwatcher-cli tool. |
| `domain-intel` | `skills/research/domain-intel/SKILL.md` | Passive recon of subdomains, SSL certs, WHOIS, and DNS. |
| `duckduckgo-search` | `skills/research/duckduckgo-search/SKILL.md` | Free keyless web, news, and image search via ddgs. |
| `firecrawl` | `skills/research/firecrawl/SKILL.md` | Search, scrape, and interact with the web via the Firecrawl CLI. Use this skill whenever the user wants to search the web, find articles,... |
| `firecrawl-deep-research` | `skills/research/firecrawl-deep-research/SKILL.md` | Produce an intensive, cited analytical report: executive summary, multi-angle findings, contrarian views, open questions, and full source... |
| `firecrawl-scrape` | `skills/research/firecrawl-scrape/SKILL.md` | Extract clean markdown from any URL, including JavaScript-rendered SPAs. Use this skill whenever the user provides a URL and wants its co... |
| `firecrawl-search` | `skills/research/firecrawl-search/SKILL.md` | Web search with full page content extraction. Use this skill whenever the user asks to search the web, find articles, research a topic, l... |
| `hvoy-api-verify` | `skills/research/hvoy-api-verify/SKILL.md` | Check whether the model this agent session is using is genuine, using hvoyai.com. Use when the user asks if you, this model, this session... |
| `llm-wiki` | `skills/research/llm-wiki/SKILL.md` | Karpathy's LLM Wiki: build/query interlinked markdown KB. |
| `osint-investigation` | `skills/research/osint-investigation/SKILL.md` | Follow the money via public records and sanctions data. |
| `parallel-cli` | `skills/research/parallel-cli/SKILL.md` | Agent-native web search, deep research, and enrichment. |
| `pinecone-research` | `skills/research/pinecone-research/SKILL.md` | Agent RAG and long-term memory with Pinecone. |
| `product-validation-prd` | `skills/research/product-validation-prd/SKILL.md` | Validate startup ideas with market/competitor evidence, customer discovery hypotheses, pricing logic, and prioritized PRDs before enginee... |
| `research-orchestrator` | `skills/research/research-orchestrator/SKILL.md` | Full research loop  -  decompose, parallel keyword search, cross-validate with conflict flagging, synthesize with claim-level citations.... |
| `research-paper-writing` | `skills/research/research-paper-writing/SKILL.md` | Write ML papers for NeurIPS/ICML/ICLR: design→submit. |
| `research-synthesis` | `skills/research/research-synthesis/SKILL.md` | Use for multi-source research with citation discipline. |
| `scrapling` | `skills/research/scrapling/SKILL.md` | Scrape sites with stealth browsing and Cloudflare bypass. |
| `tinyfish-authenticated` | `skills/research/tinyfish-authenticated/SKILL.md` | Automate websites the user is logged into, using TinyFish Browser Context Profiles and Vault credentials. Use when a task needs a signed-... |
| `tinyfish-automation` | `skills/research/tinyfish-automation/SKILL.md` | Goal-driven browser automation with TinyFish. Use when a task needs a real browser to act on a site  -  clicking, filling and submitting... |
| `tinyfish-browser` | `skills/research/tinyfish-browser/SKILL.md` | Create a remote stealth Chrome session with TinyFish and control it over CDP. Use when the task needs programmatic browser control from c... |
| `tinyfish-datasets` | `skills/research/tinyfish-datasets/SKILL.md` | Build a table of many entities found on the web with TinyFish Datasets  -  companies, products, places, people  -  each row with the same... |
| `tinyfish-monitor` | `skills/research/tinyfish-monitor/SKILL.md` | Watch a web page or a web topic over time with TinyFish Monitors. Use when the user wants to track, watch, or be alerted about changes  -... |
| `tinyfish-web` | `skills/research/tinyfish-web/SKILL.md` | Choose between reading the web for free and acting on it at a cost with TinyFish. Use when a web task may need interaction or a paid tool... |
| `tinyfish-websearch` | `skills/research/tinyfish-websearch/SKILL.md` | Free web search and page reading with TinyFish search and fetch_content. Use for any question needing current web information, reading kn... |

## `roblox/` (62)

| Skill | Path | Description |
|---|---|---|
| `roblox-analytics` | `skills/roblox/roblox-analytics/SKILL.md` | Use when adding, changing, or auditing Roblox analytics: AnalyticsService events, economy, funnels, onboarding traces, rate limits |
| `roblox-analytics-liveops` | `skills/roblox/roblox-analytics-liveops/SKILL.md` | Instrument Roblox analytics, funnels, and live ops. |
| `roblox-animation` | `skills/roblox/roblox-animation/SKILL.md` | Animate Roblox rigs, configure IKControl, tween UI/3D properties, and sync animation markers. Use for Animator tracks, priorities, blendi... |
| `roblox-animation-vfx` | `skills/roblox/roblox-animation-vfx/SKILL.md` | Use when adding, changing, or fixing Roblox animations, particles, beams, trails, tweens, camera shake, or other visual effects |
| `roblox-animations` | `skills/roblox/roblox-animations/SKILL.md` | Use when working with Roblox animation systems including playing, stopping, or blending animations on Humanoid characters or non-Humanoid... |
| `roblox-architecture` | `skills/roblox/roblox-architecture/SKILL.md` | Use when adding, moving, refactoring, or reviewing Roblox feature ownership, code layout, dependencies, startup, or client-server boundaries |
| `roblox-audio` | `skills/roblox/roblox-audio/SKILL.md` | Use when adding, changing, or fixing Roblox audio: playback, spatial sound, music, sound effects, SoundGroups, or dynamic effects |
| `roblox-building` | `skills/roblox/roblox-building/SKILL.md` | Use when building or editing geometry, maps, props, or generated assets with MCP or standalone Luau |
| `roblox-camera` | `skills/roblox/roblox-camera/SKILL.md` | Use when scripting or fixing Roblox camera behavior: CFrame placement, screen raycasts, first/third-person, shoulder views, cutscenes |
| `roblox-characters` | `skills/roblox/roblox-characters/SKILL.md` | Roblox player characters: CharacterAdded lifecycle, Humanoid and HumanoidRootPart, R6, R15 and custom rigs, respawn and Tools. Use when a... |
| `roblox-characters-animation` | `skills/roblox/roblox-characters-animation/SKILL.md` | Animate Roblox characters with IK and controllers. |
| `roblox-cloud` | `skills/roblox/roblox-cloud/SKILL.md` | Use for Roblox Open Cloud: API keys, OAuth 2.0, webhooks, scopes, token lifecycle, DataStore or messaging access from outside the game |
| `roblox-code-review` | `skills/roblox/roblox-code-review/SKILL.md` | Review Roblox/Luau code for exploits and performance. |
| `roblox-collaboration-mode` | `skills/roblox/roblox-collaboration-mode/SKILL.md` | Load FIRST for any Roblox task: build, change, fix, debug, review, audit, or plan. Sets initiative and which decisions need the user |
| `roblox-core` | `skills/roblox/roblox-core/SKILL.md` | Choose Roblox services, script locations, RunContext, Input Action System, ConfigService, Parallel Luau, and serialization rules. Use for... |
| `roblox-data` | `skills/roblox/roblox-data/SKILL.md` | Use when writing, changing, debugging, or auditing Roblox player saves: DataStore, ProfileStore, session locks, schemas, migrations |
| `roblox-data-stores` | `skills/roblox/roblox-data-stores/SKILL.md` | Persist player data with DataStores and session locks. |
| `roblox-datastores` | `skills/roblox/roblox-datastores/SKILL.md` | Implement or debug Roblox persistence and cross-server ephemeral state. Use for DataStoreService, MemoryStoreService, OrderedDataStore, U... |
| `roblox-debugging` | `skills/roblox/roblox-debugging/SKILL.md` | Use when finding or fixing a Roblox bug or a failing test: live-only bugs, logs, debugger, Studio vs live gaps, unit tests, CI test runs. |
| `roblox-dev-skill` | `skills/roblox/roblox-dev-skill/SKILL.md` | Write, review, and debug Roblox and Luau game code. |
| `roblox-game` | `skills/roblox/roblox-game-skill/SKILL.md` | Expert Roblox game development companion  -  Luau, Roblox Studio, MCP integration, simulator, tycoon, obby, RPG, horror, battle royale, g... |
| `roblox-game-design` | `skills/roblox/roblox-game-design/SKILL.md` | Use when designing or reworking a Roblox game: core loop, tutorial/FTUE, levels, economy, retention phases, juice, grind, curation |
| `roblox-game-developer` | `skills/roblox/roblox-game-developer/SKILL.md` | Use this skill for any Roblox related tasks |
| `roblox-game-systems` | `skills/roblox/roblox-game-systems/SKILL.md` | Implement Roblox currency, XP, rounds, and teams. |
| `roblox-gamepasses` | `skills/roblox/roblox-gamepasses/SKILL.md` | Implement Roblox game passes, developer products, subscriptions, Robux transfers, and PolicyService checks. Use for purchase prompts, Pro... |
| `roblox-growth` | `skills/roblox/roblox-growth/SKILL.md` | Use when diagnosing or fixing Roblox growth: Home recommendations, dashboard stats, Kids & Select gate, experiments, ads, thumbnails, Liv... |
| `roblox-growth-design` | `skills/roblox/roblox-growth-design/SKILL.md` | Use for Roblox growth: diagnosing stats, discovery, retention, onboarding, experiments, LiveOps, thumbnails, and packaging |
| `roblox-gui` | `skills/roblox/roblox-gui/SKILL.md` | Use when building or fixing Roblox menus, HUDs, shops, dialogs, or UI that must work on phones, tablets, desktop and console |
| `roblox-input` | `skills/roblox/roblox-input/SKILL.md` | Use when handling Roblox touch, gamepad, keyboard, mouse or motion input, on-screen action buttons, or cross-platform action binding |
| `roblox-lighting` | `skills/roblox/roblox-lighting/SKILL.md` | Use when setting up or changing Roblox lighting, atmosphere, day/night cycles, or post-processing effects |
| `roblox-localization` | `skills/roblox/roblox-localization/SKILL.md` | Use when adding or fixing Roblox translation: localization tables, auto-translation, locale-specific content, or region detection |
| `roblox-luau` | `skills/roblox/roblox-luau/SKILL.md` | Write type-safe Luau for Roblox games. |
| `roblox-luau-core` | `skills/roblox/roblox-luau-core/SKILL.md` | Use when writing, editing, or debugging any Luau: tables, control flow, string patterns, scope, closures, and errors ported from JS/Python |
| `roblox-luau-patterns` | `skills/roblox/roblox-luau-patterns/SKILL.md` | Use when writing or refactoring Roblox Luau modules, object lifecycles, signals, task scheduling, pcall, and cleanup |
| `roblox-luau-types` | `skills/roblox/roblox-luau-types/SKILL.md` | Use when adding or fixing Luau type annotations: generics, unions, narrowing, strict mode, sealed tables, module type exports, typed meta... |
| `roblox-mcp` | `skills/roblox/roblox-mcp/SKILL.md` | Connect an AI client to Roblox Studio via the official Studio MCP server. Use for MCP setup, multi-Studio targeting, opening/saving place... |
| `roblox-mm2-analytics-toolkit` | `skills/roblox/roblox-mm2-analytics-toolkit/SKILL.md` | Analytics and inventory management toolkit for Roblox Murder Mystery 2 gameplay optimization |
| `roblox-monetization` | `skills/roblox/roblox-monetization/SKILL.md` | Use when adding, changing, or auditing Roblox purchases: GamePasses, Developer Products, subscriptions, private servers, policy checks |
| `roblox-networking` | `skills/roblox/roblox-networking/SKILL.md` | Use when adding, changing, or auditing RemoteEvents/RemoteFunctions: argument validation, rate limits, server authority, exploit prevention |
| `roblox-npc-ai` | `skills/roblox/roblox-npc-ai/SKILL.md` | Use when creating or fixing Roblox NPCs, bots or enemies: pathfinding, state machines, line of sight, spawns, AI update loops |
| `roblox-npcs` | `skills/roblox/roblox-npcs/SKILL.md` | Build or debug Roblox NPC navigation, PathfindingService, modifiers, links, and patrol or chase behavior. Use when NPCs navigate obstacle... |
| `roblox-open-cloud` | `skills/roblox/roblox-open-cloud/SKILL.md` | Call Roblox Open Cloud APIs and HttpService. |
| `roblox-performance` | `skills/roblox/roblox-performance/SKILL.md` | Use when profiling or fixing Roblox performance: low FPS, lag, memory, network load, slow phones, hot paths |
| `roblox-physics` | `skills/roblox/roblox-physics/SKILL.md` | Use when building or fixing Roblox physics: vehicles, ragdolls, projectiles, elevators, constraints, forces, network ownership |
| `roblox-player-psychology` | `skills/roblox/roblox-player-psychology/SKILL.md` | Use when designing or reviewing player-behavior mechanics: first minute, rewards, streaks, daily rewards, pricing, RNG/pity, community |
| `roblox-publish-checklist` | `skills/roblox/roblox-publish-checklist/SKILL.md` | Use before publishing or updating a Roblox experience to run evidence-backed release gates and a pre-release audit |
| `roblox-remote-events` | `skills/roblox/roblox-remote-events/SKILL.md` | Use when implementing client-server communication in Roblox, firing events between LocalScripts and Scripts, passing data across the netw... |
| `roblox-rojo` | `skills/roblox/roblox-rojo/SKILL.md` | Set up or troubleshoot Rojo 7 filesystem projects, live sync, builds, sourcemaps, and syncback. Use when working with default.project.jso... |
| `roblox-security` | `skills/roblox/roblox-security/SKILL.md` | Use when auditing or hardening Roblox code against exploits: authority, remotes, economy, purchases, and DataStore flows |
| `roblox-server-data` | `skills/roblox/roblox-server-data/SKILL.md` | Use when building or fixing Roblox cross-server data: OrderedDataStore leaderboards, MessagingService, MemoryStore, world state, seasons |
| `roblox-simulator-economy` | `skills/roblox/roblox-simulator-economy/SKILL.md` | Roblox simulator, tycoon and idle-game economies in Luau: upgrade cost curves, income per second, rebirth pacing, big-number formatting a... |
| `roblox-studio-mcp` | `skills/roblox/roblox-studio-mcp/SKILL.md` | Roblox Studio via MCP: scripts, scenes, assets, playtest, screenshots, input. |
| `roblox-studio-workflow` | `skills/roblox/roblox-studio-workflow/SKILL.md` | Safely edits an existing Roblox place or Rojo project: finds the source of truth and proves changes with the right test mode or Studio MC... |
| `roblox-teleport` | `skills/roblox/roblox-teleport/SKILL.md` | Move Roblox players between places, public servers, or reserved servers. Use for TeleportAsync, GUID reserved-server routing, matchmaking... |
| `roblox-teleport-matchmaking` | `skills/roblox/roblox-teleport-matchmaking/SKILL.md` | Build multi-place Roblox teleports and matchmaking. |
| `roblox-testing` | `skills/roblox/roblox-testing/SKILL.md` | Test Roblox code with Jest Lua and Studio runs. |
| `roblox-text-chat` | `skills/roblox/roblox-text-chat/SKILL.md` | Add Roblox text chat with filters and moderation. |
| `roblox-tooling` | `skills/roblox/roblox-tooling/SKILL.md` | Use when setting up or fixing Roblox tooling: Rojo, Wally, pesde, Selene, StyLua, Lune, Rokit, luau-lsp, tests, or CI/CD |
| `roblox-ui` | `skills/roblox/roblox-ui/SKILL.md` | Build responsive Roblox UI with ScreenGui and layouts. |
| `roblox-user-interfaces` | `skills/roblox/roblox-user-interfaces/SKILL.md` | Build or debug Roblox HUDs, menus, UI StyleSheets/StyleQueries, and world-space GUIs. Use for GUI containers, responsive flex layouts, cr... |
| `roblox-vfx` | `skills/roblox/roblox-vfx/SKILL.md` | Build and optimize Roblox 3D visual effects. Use for ParticleEmitter, flipbooks, Beam, Trail, Highlight, one-shot bursts, and mobile fill... |
| `roblox-world-building` | `skills/roblox/roblox-world-building/SKILL.md` | Build Roblox terrain, meshes, and visual effects. |

## `sales/` (1)

| Skill | Path | Description |
|---|---|---|
| `customer-acquisition-crm` | `skills/sales/customer-acquisition-crm/SKILL.md` | Run Workflow C outbound sales using public-web lead research, ICP scoring, personalized outreach drafts, proposals, and local SQLite CRM... |

## `security-reverse/` (50)

| Skill | Path | Description |
|---|---|---|
| `api-security` | `skills/security-reverse/api-security/SKILL.md` | Use for authorized security assessment of REST, GraphQL, WebSocket, or SOAP APIs, including discovery, authentication, authorization, rat... |
| `apk-reverse` | `skills/security-reverse/apk-reverse/SKILL.md` | 在 CLI 环境下做 Android APK 逆向时使用。适用于 APK 解包、Java 反编译、smali 修改、重打包、Frida 动态 Hook，以及按需切换到 so/native 分析。优先使用本机已安装的 jadx、apktool、frida、adb、ida-re... |
| `attack-chain` | `skills/security-reverse/attack-chain/SKILL.md` | Use for authorized multi-stage attack-path planning and orchestration when a task spans reconnaissance, initial access, privilege escalat... |
| `binary-diff` | `skills/security-reverse/binary-diff/SKILL.md` | 跨版本符号迁移与二进制差分。当你有旧版本的符号/逆向结果，需要快速迁移到新版本时使用。 适用场景：内核缺 PDB 用旧版符号推导、程序更新后批量迁移函数名、应用更新后快速定位新偏移。 核心方法：用 LLM 做结构化差异比对，程序化输入输出，成本极低（200 函数 ~1 元）... |
| `binary-ninja-reverse` | `skills/security-reverse/binary-ninja-reverse/SKILL.md` | Use for authorized binary analysis in Binary Ninja, including HLIL/MLIL/LLIL inspection, strings/imports/exports, cross-references, types... |
| `browser-automation` | `skills/security-reverse/browser-automation/SKILL.md` | 统一自动化入口。覆盖浏览器自动化（Playwright）和 Windows 桌面应用自动化（OpenReverse）。 浏览器场景：打开网页、点击、填表、爬取、截图、自动化登录、渗透页面交互。 桌面场景：操作 IDA/x64dbg 等 GUI 工具、Windows UI A... |
| `browser-extension-reverse` | `skills/security-reverse/browser-extension-reverse/SKILL.md` | Use for authorized reverse engineering of browser extensions (Chrome/Firefox) including manifest analysis, background workers, and extens... |
| `case-review` | `skills/security-reverse/case-review/SKILL.md` | Reviews a reverse-skill case package for scope readiness, Evidence to Finding to Path traceability, work item coverage, timeline referenc... |
| `cloud-k8s` | `skills/security-reverse/cloud-k8s/SKILL.md` | Use for authorized cloud, container, and Kubernetes security assessment including metadata SSRF, IAM misconfig, container escape paths, a... |
| `code-audit` | `skills/security-reverse/code-audit/SKILL.md` | Use for authorized source-code security review and SAST workflows including Semgrep, CodeQL patterns, dangerous API hunting, and fix veri... |
| `ctf-sandbox` | `skills/security-reverse/ctf-sandbox/SKILL.md` | Thin PRIMARY for CTF / AWD / 靶场 multi-type orchestration. Hands off to the sidecar CTF-Sandbox-Orchestrator. Use when the user says CTF,... |
| `database-security` | `skills/security-reverse/database-security/SKILL.md` | Use for authorized database security assessment covering PostgreSQL/MySQL/MSSQL/Mongo/Redis exposure, authz, UDF/command paths, and misco... |
| `diagram-generator` | `skills/security-reverse/diagram-generator/SKILL.md` | generate, refine, validate, and render diagrams from natural language, notes, code snippets, schemas, tables, or existing diagram source.... |
| `digital-forensics` | `skills/security-reverse/digital-forensics/SKILL.md` | Use for authorized digital forensics including memory dumps, disk timelines, PCAP investigation, artifact triage, and IR evidence preserv... |
| `docs-generator` | `skills/security-reverse/docs-generator/SKILL.md` | Creates task-oriented technical documentation with progressive disclosure. Use when writing READMEs, API docs, architecture docs, or mark... |
| `dotnet-reverse` | `skills/security-reverse/dotnet-reverse/SKILL.md` | .NET / C# 二进制逆向。当目标是 .NET assembly（PE 头含 CLR、.exe/.dll 托管程序）、C# 编译产物（含 NativeAOT）、红队 Sharp* 工具（Rubeus / SharpHound / SharpHound 等）、.NET 混... |
| `dsl-vm-reverse` | `skills/security-reverse/reverse-engineering/dsl-vm-reverse/SKILL.md` | Reverse JavaScript-based custom DSL/VM interpreters, non-standard WASM-like runtimes, and risk-control engines. Use when analyzing IIFE o... |
| `edr-bypass-re` | `skills/security-reverse/edr-bypass-re/SKILL.md` | 逆向防御方实现 → 红队针对性绕过。把 EDR / Defender / AV 的 hook 表、ETW provider、AMSI 实现先逆向出来， 再写针对性的 unhook / 间接 syscall / ETW patch / call stack spoof。对照... |
| `email-security` | `skills/security-reverse/email-security/SKILL.md` | Use for authorized email security review including phishing analysis, header authentication (SPF/DKIM/DMARC), BEC patterns, and mailbox t... |
| `firmware-pentest` | `skills/security-reverse/firmware-pentest/SKILL.md` | 固件 / IoT 渗透链。从拿到一坨 .bin / .img 开始，闭环走完逆向 → 提取 → 模拟 → 利用。 方法论遵循 OWASP FSTM 九阶段；工具链以 binwalk v3、unblob、EMBA、Firmadyne、AFL++ 为主。 适用场景：路由器/摄像... |
| `ghidra-reverse` | `skills/security-reverse/ghidra-reverse/SKILL.md` | Use for free/open reverse engineering with Ghidra (headless or GUI), including decompile, cross-refs, and optional Ghidra MCP workflows w... |
| `go-rust-reverse` | `skills/security-reverse/go-rust-reverse/SKILL.md` | Use for reverse engineering stripped Go and Rust binaries including runtime recognition, pclntab/moduel data recovery, panic strings, and... |
| `hardware-security` | `skills/security-reverse/hardware-security/SKILL.md` | Use for authorized hardware and embedded interface security research including UART/JTAG discovery, debug pad triage, secure boot overvie... |
| `ida-reverse` | `skills/security-reverse/ida-reverse/SKILL.md` | IDA Pro 逆向分析辅助技能。当用户提到逆向、反编译、分析二进制/PE/ELF/APK/DLL/SO、破解、找密码、漏洞分析、病毒分析、firmware 固件分析，或需要分析 exe/dll/so/elf/macho/sys 等文件时，务必使用此技能。 Ensure t... |
| `identity-federation` | `skills/security-reverse/identity-federation/SKILL.md` | Use for authorized assessment of federated identity systems including SAML, OIDC, OAuth2 flows, SSO misconfiguration, and token confusion... |
| `js-reverse` | `skills/security-reverse/js-reverse/SKILL.md` | 在使用 js-reverse-mcp 做前端 JavaScript 逆向时使用，适用于签名链路定位、页面观察取证、运行时采样、本地补环境复现与证据化输出。优先适配当前环境里的 js-reverse_* 工具，需要更强的浏览器/CDP/Hook 面时联动 jshookmcp。 |
| `llm-security` | `skills/security-reverse/llm-security/SKILL.md` | Use for authorized security assessment of LLM applications and AI agents, including prompt injection, tool abuse, RAG exposure, memory po... |
| `macos-reverse` | `skills/security-reverse/macos-reverse/SKILL.md` | Use for authorized macOS and Mach-O reverse engineering including codesign, Objective-C/Swift recovery, endpoint security surfaces, and A... |
| `malware-analysis` | `skills/security-reverse/malware-analysis/SKILL.md` | Use when analyzing suspected malware through static, dynamic, and behavioral techniques, including IOC extraction, YARA or Sigma rules, s... |
| `mobile-reverse` | `skills/security-reverse/mobile-reverse/SKILL.md` | Use for authorized Android or iOS application reverse engineering and security testing, including APK or IPA analysis, runtime instrument... |
| `ot-ics` | `skills/security-reverse/ot-ics/SKILL.md` | Use for authorized OT/ICS security assessment covering Purdue model zoning, PLC/SCADA exposure, industrial protocol discovery, and safe p... |
| `patch-diff-exploit` | `skills/security-reverse/patch-diff-exploit/SKILL.md` | N-day 补丁差分到利用。从厂商发布的补丁里反推漏洞点、写 PoC、做成可用的攻击模块。 适用场景：已知 CVE 编号但只有补丁没有 PoC、SRC/红队需要打击未及时更新的资产、N-day 武器化、Patch Tuesday 跟进。 核心方法：拿 before/afte... |
| `pentest-tools` | `skills/security-reverse/pentest-tools/SKILL.md` | 主动渗透测试工具链。覆盖信息收集、端口扫描、漏洞扫描、Web 渗透、SQL 注入、目录爆破、密码破解等场景。 通过 MCP server（pentestMCP / mcp-security-hub）将 20+ 安全工具暴露给 AI agent。 触发关键词：渗透测试、端口扫... |
| `protocol-reverse` | `skills/security-reverse/protocol-reverse/SKILL.md` | Use for authorized reverse engineering of custom binary protocols, Protobuf/gRPC, WebSocket frames, and PCAP-driven protocol recovery. |
| `pwn-chain` | `skills/security-reverse/pwn-chain/SKILL.md` | 从逆向走到可用利用 (Working Exploit) 的全链路工程化方法。 适用场景：拿到了二进制 + 漏洞点 + 目标环境，需要写出一个能稳定打通的 exploit（不是只能本地复现一下、远程一打就崩的脚本）。 覆盖三大方向：栈溢出 / 堆利用 / 内核 pwn。强调"... |
| `radare2` | `skills/security-reverse/radare2/SKILL.md` | Analyze binaries with radare2/r2: disassembly, function analysis, strings, patching, binary diff, r2 scripts. PE/ELF/Mach-O/DEX/WASM. |
| `radio-sdr` | `skills/security-reverse/radio-sdr/SKILL.md` | Use for authorized RF/SDR security research including signal identification, replay feasibility study in shielded labs, and wireless prot... |
| `reverse-engineer-anything` | `skills/security-reverse/reverse-engineer-anything/SKILL.md` | Reverse engineer native, managed, Electron/JavaScript, packaged, firmware, and browser targets with REA. Use shipped-artifact or requeste... |
| `reverse-engineering` | `skills/security-reverse/reverse-engineering/SKILL.md` | Provides reverse engineering techniques. Use when the main job is to understand how a compiled, obfuscated, packed, or virtualized target... |
| `reverse-skill-router` | `skills/security-reverse/SKILL.md` | Routes reverse engineering, exploitation, penetration testing, malware, mobile, firmware, browser automation, documentation, and security... |
| `safe-file-patching` | `skills/security-reverse/safe-file-patching/SKILL.md` | Guides when to use patch vs complete rewrite, especially for syntax-sensitive files (JSX, JSON, Python, YAML). Use when editing existing... |
| `security-best-practices` | `skills/security-reverse/security-best-practices/SKILL.md` | Perform language and framework specific security best-practice reviews and suggest improvements. Trigger only when the user explicitly re... |
| `security-threat-model` | `skills/security-reverse/security-threat-model/SKILL.md` | Repository-grounded threat modeling that enumerates trust boundaries, assets, attacker capabilities, abuse paths, and mitigations, and wr... |
| `src-hunter` | `skills/security-reverse/pentest-tools/src-hunter/SKILL.md` | 实战 SRC / 众测 / Bug bounty 漏洞挖掘工作流 skill。包含：5 阶段方法论（intake → recon → enum → hunt → report）、19 个攻击类 playbook（SQLi/XSS/RCE/SSRF/IDOR/CSRF/Pat... |
| `supply-chain-security` | `skills/security-reverse/supply-chain-security/SKILL.md` | Use for software supply-chain security assessment covering SBOM, SCA, CI/CD pipelines, container images, build integrity, dependency prov... |
| `thick-client` | `skills/security-reverse/thick-client/SKILL.md` | Use for authorized security testing of desktop thick clients including local storage, update channels, IPC, traffic, and client-side trus... |
| `threat-hunting` | `skills/security-reverse/threat-hunting/SKILL.md` | Use for blue-team threat hunting, detection engineering with Sigma/YARA, SIEM query design, and incident detection validation. |
| `threat-intelligence` | `skills/security-reverse/threat-intelligence/SKILL.md` | Use for authorized OSINT and cyber threat intelligence that enriches IOCs, campaigns, impersonation, scams, or threat actors from public... |
| `wifi-wireless` | `skills/security-reverse/wifi-wireless/SKILL.md` | Use for authorized wireless security assessment including Wi-Fi capture, WPA handshake analysis, rogue AP detection research, and lab-onl... |
| `windows-ad` | `skills/security-reverse/windows-ad/SKILL.md` | Use for authorized Active Directory and Windows identity attacks including Kerberos, AD CS, BloodHound paths, NTLM relay, and domain priv... |

## `smart-home/` (1)

| Skill | Path | Description |
|---|---|---|
| `openhue` | `skills/smart-home/openhue/SKILL.md` | Control Philips Hue lights, scenes, rooms via OpenHue CLI. |

## `social-media/` (1)

| Skill | Path | Description |
|---|---|---|
| `xurl` | `skills/social-media/xurl/SKILL.md` | X/Twitter via xurl CLI: post, search, DM, media, v2 API. |

## `software-development/` (51)

| Skill | Path | Description |
|---|---|---|
| `110-java-maven-best-practices` | `skills/software-development/110-java-maven-best-practices/SKILL.md` | Java Maven: review, improve, or troubleshoot pom.xml  -  BOMs, plugins, version centralization, multi-module builds, profiles, best pract... |
| `2o-verification` | `skills/software-development/2o-verification/SKILL.md` | Human verification for AI agents. Submit claims, draft responses, or observation requests to human domain experts via the 2O API. Returns... |
| `api-mega-list` | `skills/software-development/api-mega-list/SKILL.md` | Search and browse the API Mega List  -  10,498 ready-to-use Apify-based APIs across 18 categories (AI, Social Media, E-commerce, Lead Gen... |
| `artemis-mobile-testing` | `skills/software-development/artemis-mobile-testing/SKILL.md` | Use when driving real Android devices/emulators through the ARTEMIS MCP (mobile_run_task, mobile_get_device_state, mobile_diagnose) or au... |
| `brand` | `skills/software-development/brand/SKILL.md` | Brand voice, visual identity, messaging frameworks, asset management, brand consistency. Use for brand voice, tone of voice, marketing as... |
| `cashflow-os` | `skills/software-development/cashflow-os/SKILL.md` | Use when building, extending, or reviewing CashFlow OS. |
| `cinnamon-desklet-development` | `skills/software-development/cinnamon-desklet-development/SKILL.md` | Cinnamon xlet development  -  desklets AND applets (GJS, Cairo, MPRIS, Clutter, PopupMenu). |
| `code-review` | `skills/software-development/code-review/SKILL.md` | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's d... |
| `code-wiki` | `skills/software-development/code-wiki/SKILL.md` | Generate wiki docs + Mermaid diagrams for any codebase. |
| `codebase-design` | `skills/software-development/codebase-design/SKILL.md` | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportuni... |
| `codebase-inspection` | `skills/software-development/codebase-inspection/SKILL.md` | Inspect codebases w/ pygount: LOC, languages, ratios. |
| `craft-anything` | `skills/software-development/craft-anything/SKILL.md` | Investigate how shipped software works (programs, apps, packages, firmware, web bundles) with evidence-backed answers through the Craft A... |
| `debug` | `skills/software-development/debug/SKILL.md` | Enable session debug logging. |
| `diagnosing-bugs` | `skills/software-development/diagnosing-bugs/SKILL.md` | Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/thr... |
| `dispatching-parallel-agents` | `skills/software-development/dispatching-parallel-agents/SKILL.md` | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies |
| `domain-modeling` | `skills/software-development/domain-modeling/SKILL.md` | Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a CONTEXT.md, or recording or ed... |
| `executing-plans` | `skills/software-development/executing-plans/SKILL.md` | Use when you have a written implementation plan to execute in a separate session with review checkpoints |
| `finishing-a-development-branch` | `skills/software-development/finishing-a-development-branch/SKILL.md` | Use when implementation is complete, all tests pass, and you need to decide how to integrate the work |
| `four-phase-debugging` | `skills/software-development/systematic-debugging/SKILL.md` | 4-phase root cause debugging: understand bugs before fixing. |
| `graphify-integrate` | `skills/software-development/graphify-integrate/SKILL.md` | Run Graphify codebase knowledge graph on any project and produce Obsidian-compatible notes. Covers: graph build, manual Obsidian note cre... |
| `hermes-agent-skill-authoring` | `skills/software-development/hermes-agent-skill-authoring/SKILL.md` | Author in-repo SKILL.md files: frontmatter and structure. |
| `implement` | `skills/software-development/implement/SKILL.md` | Implement a piece of work based on a spec or set of tickets. |
| `karpathy-guidelines` | `skills/software-development/karpathy-guidelines/SKILL.md` | Behavioral guidelines to reduce common LLM coding mistakes. Use when writing, reviewing, or refactoring code to avoid overcomplication, m... |
| `legacy-code-change-safety` | `skills/software-development/legacy-code-change-safety/SKILL.md` | Use when changing poorly tested or hard-to-change code. |
| `node-inspect-debugger` | `skills/software-development/node-inspect-debugger/SKILL.md` | Debug Node.js via --inspect + Chrome DevTools Protocol CLI. |
| `packet-tracer` | `skills/software-development/packet-tracer/SKILL.md` | Use when building, automating, or debugging Cisco Packet Tracer networks through the `packet-tracer` MCP (the `pt_*` tools)  -  planning... |
| `plan` | `skills/software-development/plan/SKILL.md` | Write a markdown plan to .hermes/plans/; no execution. |
| `playwright` | `skills/software-development/playwright/SKILL.md` | Use when the task requires automating a real browser from the terminal (navigation, form filling, snapshots, screenshots, data extraction... |
| `ponytail-mode` | `skills/software-development/ponytail/SKILL.md` | Lazy dev mode: reuse, stdlib, one-liner, YAGNI. |
| `pre-commit-review` | `skills/software-development/requesting-code-review/SKILL.md` | Pre-commit review: security scan, quality gates, auto-fix. |
| `pt-quickref` | `skills/software-development/pt-quickref/SKILL.md` | Packet Tracer quick reference + debug guide for local model sessions. Use when doing or troubleshooting anything in Cisco Packet Tracer v... |
| `python-debugpy` | `skills/software-development/python-debugpy/SKILL.md` | Debug Python: pdb REPL + debugpy remote (DAP). |
| `receiving-code-review` | `skills/software-development/receiving-code-review/SKILL.md` | Use when receiving code review feedback, before implementing suggestions, especially if feedback seems unclear or technically questionabl... |
| `red-green-refactor` | `skills/software-development/test-driven-development/SKILL.md` | TDD: enforce RED-GREEN-REFACTOR, tests before code. |
| `review-loop` | `skills/software-development/review-loop/SKILL.md` | Self-review with correction cycles after implementation. |
| `screenshot` | `skills/software-development/screenshot/SKILL.md` | Use when the user explicitly asks for a desktop or system screenshot (full screen, specific app or window, or a pixel region), or when to... |
| `sculta` | `skills/software-development/sculta/SKILL.md` | Create, modify, inspect, render, and export watertight 3D polyhedral models in milliseconds using Sculta (a ~1.7 MB native / ~0.8 MB WASM... |
| `sd-code-review` | `skills/software-development/sd-code-review/SKILL.md` | Review code diffs for correctness and cleanups. |
| `security-review` | `skills/software-development/security-review/SKILL.md` | Security review of code changes. |
| `setup` | `skills/software-development/setup/SKILL.md` | Analyze, research, and execute project/repo/tool setups. When the user says 'setup' followed by a repo URL, project name, or tool name, t... |
| `simplify` | `skills/software-development/simplify/SKILL.md` | Simplify and clean up changed code. |
| `software-engineering` | `skills/software-development/software-engineering/SKILL.md` | Use when building, modifying, debugging, hardening, deploying, or operating any software system. Production-grade engineering method: cor... |
| `subagent-driven-development` | `skills/software-development/subagent-driven-development/SKILL.md` | Execute plans via delegate_task subagents (2-stage review). |
| `tdd` | `skills/software-development/tdd/SKILL.md` | Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integr... |
| `update` | `skills/software-development/update/SKILL.md` | General-purpose ecosystem update workflow: take a new repo/tool URL, clone it, set it up, run Graphify on it, export to Obsidian vault, c... |
| `using-git-worktrees` | `skills/software-development/using-git-worktrees/SKILL.md` | Use when starting feature work that needs isolation from current workspace or before executing implementation plans - ensures an isolated... |
| `using-superpowers` | `skills/software-development/using-superpowers/SKILL.md` | Use when starting any conversation - establishes how to find and use skills, requiring skill invocation before ANY response including cla... |
| `verification-before-completion` | `skills/software-development/verification-before-completion/SKILL.md` | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - requires running verification commands a... |
| `verification-scaler` | `skills/software-development/verification-scaler/SKILL.md` | Risk-based verification selection for code changes. |
| `webapp-testing` | `skills/software-development/webapp-testing/SKILL.md` | Toolkit for interacting with and testing local web applications using Playwright. Supports verifying frontend functionality, debugging UI... |
| `writing-plans` | `skills/software-development/writing-plans/SKILL.md` | Use when you have a spec or requirements for a multi-step task, before touching code |

## `testing/` (2)

| Skill | Path | Description |
|---|---|---|
| `property-based-testing` | `skills/testing/property-based-testing/SKILL.md` | Design property-based tests with Hypothesis or fast-check. |
| `qa-suite-engineering` | `skills/testing/qa-suite-engineering/SKILL.md` | Use when building or maintaining UI/E2E test suites. |

## `trading/` (1)

| Skill | Path | Description |
|---|---|---|
| `ml-trading-bots` | `skills/trading/ml-trading-bots/SKILL.md` | Build ML trading signal bots with honest backtests. |

## `uncategorized/` (2)

| Skill | Path | Description |
|---|---|---|
| `database-migrations` | `skills/uncategorized/database-migrations/SKILL.md` | Database migration best practices for schema changes, data migrations, rollbacks, and zero-downtime deployments across PostgreSQL, MySQL,... |
| `react-performance` | `skills/uncategorized/react-performance/SKILL.md` | React and Next.js performance optimization patterns adapted from Vercel Engineering's React Best Practices (https://github.com/vercel-lab... |

## `web/` (2)

| Skill | Path | Description |
|---|---|---|
| `nextjs-seo-indexing` | `skills/web/nextjs-seo-indexing/SKILL.md` | Fix SEO indexing issues, crawl budget problems, and Search Console coverage errors for Next.js apps. Covers canonical tags, noindex audit... |
| `social-metadata-hardening` | `skills/web/social-metadata-hardening/SKILL.md` | Fix social sharing previews so URLs render as rich cards on Facebook, LinkedIn, X/Twitter, WhatsApp, Telegram, and more. Covers OG tags,... |

## `web-development/` (3)

| Skill | Path | Description |
|---|---|---|
| `page-agent` | `skills/web-development/page-agent/SKILL.md` | Embed an in-page natural-language GUI copilot in web apps. |
| `publish-site` | `skills/web-development/publish-site/SKILL.md` | Versioned site deploys to GitHub/Cloudflare/Netlify Pages. |
| `website-improvement-pass` | `skills/web-development/website-improvement-pass/SKILL.md` | Use when improving or redesigning an existing site. |

## `webapp/` (3)

| Skill | Path | Description |
|---|---|---|
| `vibe-security-guard` | `skills/webapp/vibe-security-guard/SKILL.md` | Run a 16-rule pre-launch static security checklist for AI-generated Next.js, Supabase, Stripe, and Node/Python web apps before deployment. |
| `vibe-shield` | `skills/webapp/vibe-shield/SKILL.md` | Audit Next.js, React, Express, Hono, Supabase SQL, Stripe webhooks, and SKILL.md or MCP configs across 92 static security and prompt-inje... |
| `webapp-release-qa` | `skills/webapp/webapp-release-qa/SKILL.md` | Use when auditing, stress-testing, or fixing a web app. |

## `workflow/` (29)

| Skill | Path | Description |
|---|---|---|
| `audit-agent-run-evidence` | `skills/workflow/audit-agent-run-evidence/SKILL.md` | Use when an agent, harness, gateway, MCP workflow, or multi-step automation claims completion and the available traces, checkpoints, appr... |
| `audit-verify-explain-grade-5` | `skills/workflow/audit-verify-explain-grade-5/SKILL.md` | Audit work, verify claims with concrete evidence, and explain the result in simple grade-5 language. Use when the user asks to review, au... |
| `brainstorming` | `skills/workflow/brainstorming/SKILL.md` | Creative ideation, ambiguous new features  -  brainstorm a genuinely new idea before building. NOT for small features, bug fixes, or clea... |
| `capstone-project-evaluation` | `skills/workflow/capstone-project-evaluation/SKILL.md` | Rank IoT capstone proposals by feasibility and defense. |
| `do` | `skills/workflow/do/SKILL.md` | Executes a task using the skills selected by the `decide` skill. Acts as the dispatcher that loads and applies the chosen skills to fulfi... |
| `ecosystem-audit` | `skills/workflow/ecosystem-audit/SKILL.md` | Weekly Hermes ecosystem audit: MCP, skills, cron. |
| `ethos-explore` | `skills/workflow/ethos-explore/SKILL.md` | Captures what an AI agent is supposed to do  -  its purpose, boundaries, and success criteria  -  as a durable snapshot for anyone buildi... |
| `ethos-orchestrate` | `skills/workflow/ethos-orchestrate/SKILL.md` | Entry point for an AI agent's ETHOS.md: a durable snapshot of what the agent is for, what it must not do, and what success looks like. Ro... |
| `ethos-write` | `skills/workflow/ethos-write/SKILL.md` | Writes an AI agent's ethos.md  -  a durable snapshot of its purpose, intended behavior, boundaries, and success criteria  -  from the ans... |
| `external-skill-import` | `skills/workflow/external-skill-import/SKILL.md` | Use when importing external skill repos into Hermes. |
| `grilling` | `skills/workflow/grilling/SKILL.md` | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' t... |
| `hermes-backup-workflow` | `skills/workflow/hermes-backup-workflow/SKILL.md` | Hermes backup, restore, credential sync, Google Drive/rclone, migrate to a new machine, plug-and-play recovery. |
| `hermes-cron-jobs` | `skills/workflow/hermes-cron-jobs/SKILL.md` | Create, audit, and fix Hermes cron jobs. Covers the script-field semantics (file path, NOT inline command), model-drift self-skip behavio... |
| `hermes-group-chat-rooms` | `skills/workflow/hermes-group-chat-rooms/SKILL.md` | Create Hermes group chat rooms from the CLI. |
| `pptx` | `skills/workflow/pptx/SKILL.md` | Create, read, edit, template, or review .pptx/.potx slide decks  -  any PowerPoint file as input, output, or both. |
| `skill-discovery-economy` | `skills/workflow/skill-discovery-economy/SKILL.md` | Use when skill-token cost or a skill picker is questioned. |
| `startup-orchestrator` | `skills/workflow/startup-orchestrator/SKILL.md` | Coordinate multi-department startup execution (Workflow A) across engineering, product/research, design, marketing, video ads, sales, and... |
| `task_tier` | `skills/workflow/task_tier/SKILL.md` | Use when classifying request scope. Gates probes. |
| `teach` | `skills/workflow/teach/SKILL.md` | Teach the user a new skill or concept, within this workspace. |
| `to-questionnaire` | `skills/workflow/to-questionnaire/SKILL.md` | Turn a decision you can't fully answer into a questionnaire for someone else to fill in. |
| `to-spec` | `skills/workflow/to-spec/SKILL.md` | Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've alread... |
| `to-tickets` | `skills/workflow/to-tickets/SKILL.md` | Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the... |
| `token-saver` | `skills/workflow/token-saver/SKILL.md` | Use before reading code or loading skills. CodeGraph + RAG first. |
| `triage` | `skills/workflow/triage/SKILL.md` | Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if needed, and write agent-ready briefs. |
| `vision-audit-deepseek-handoff` | `skills/workflow/vision-audit-deepseek-handoff/SKILL.md` | Audit UI with a vision model, hand fixes to a coder. |
| `wait-what` | `skills/workflow/wait-what/SKILL.md` | Stop. That last message did not land: re-pitch it. |
| `wayfinder` | `skills/workflow/wayfinder/SKILL.md` | Plan a huge chunk of work (more than one agent session can hold) as a shared map of decision tickets on your issue tracker, and resolve t... |
| `wizard` | `skills/workflow/wizard/SKILL.md` | Generate an interactive bash wizard that walks a human through steps only they can perform. Use when provisioning infrastructure, setting... |
| `yuanbao` | `skills/workflow/yuanbao/SKILL.md` | Yuanbao (元宝) groups: @mention users, query info/members. |

## Notes

**Count verification:** `find skills -name SKILL.md` currently returns 577 repository files. The active profile may expose a smaller or differently composed set. Use `hermes skills list` for live availability.
