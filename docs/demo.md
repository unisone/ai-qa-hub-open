# Replay the demos

## Pull request evidence

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/ai-qa-hub-pr.png">
  <img src="assets/ai-qa-hub-pr.gif" width="840" alt="AI QA Hub PR evidence changes from proceed to hold when the billing-route assertion fails. Both Playwright tests still pass.">
</picture>

[Static view](assets/ai-qa-hub-pr.png)

The animation renders the `proceed` and `hold` records from the
[CI example](../examples/ci/README.md#run-it-locally). Both Playwright checks
pass in the two runs. The billing regression fails `billing-route` in
Promptfoo, which changes the recommendation to `hold`.

After following the example, run this command from the repository root with
Node and FFmpeg. The [renderer](render-pr-demo.mjs) reads the normalized
records. Firefox captures the frames and FFmpeg writes the single-play GIF
and static PNG.

```sh
(cd examples/ci && PLAYWRIGHT_BROWSERS_PATH=0 ./node_modules/.bin/playwright install firefox)
node docs/render-pr-demo.mjs examples/ci/.evidence/proceed examples/ci/.evidence/hold
```

## README decision card

The [README card](assets/ai-qa-hub-pr-summary.png) renders the actual local
`hold` summary from the synthetic billing-regression run. The same runner
publishes its passing summary in [GitHub Actions](https://github.com/unisone/ai-qa-hub-open/actions/runs/48636181947).

After running the local example and installing Firefox as above, regenerate
the card from its `summary.md` with the [renderer](render-pr-summary.mjs).

```sh
node docs/render-pr-summary.mjs examples/ci/.evidence/hold/summary.md
```

## Terminal walkthrough

[Terminal GIF](assets/ai-qa-hub-demo.gif) · [Static view](assets/ai-qa-hub-demo.png)

The [Remotion source](demo.tsx) renders an annotated run of the CLI. Its track
states, counts, and recommendation come from the same synthetic assessment
used in the [quickstart](../README.md#quickstart). The GIF plays once. The PNG
shows the completed run.

Run the following from the repository root with Python 3.11+, Node.js 22+, npm,
and FFmpeg. The demo dependencies install in a temporary directory. Remotion
may fetch Chromium on its first run.

```sh
(
  set -eu
  repo_dir=$PWD
  demo_dir=$(mktemp -d)
  result_status=0

  python3 -m ai_qa_hub assess --subject demo-v1 \
    --junit examples/tests.xml \
    --agent-eval examples/agent-eval.json --json \
    > "$demo_dir/result.json" || result_status=$?
  test "$result_status" -eq 1
  python3 - "$demo_dir" <<'PY'
import json
from pathlib import Path
import sys

demo = Path(sys.argv[1])
result = json.loads((demo / "result.json").read_text())
assert result["recommendation"] == "hold"
(demo / "props.json").write_text(json.dumps({"result": result}))
PY

  cp docs/demo.tsx "$demo_dir/"
  cd "$demo_dir"
  npm install --save-exact remotion@4.0.549 @remotion/cli@4.0.549 react@19.2.0 react-dom@19.2.0
  npx --no-install remotion render demo.tsx ReadinessDemo frames \
    --sequence --image-format=png --image-sequence-pattern='frame-[frame].[ext]' \
    --props=props.json --concurrency=3

  ffmpeg -y -framerate 15 -i frames/frame-%02d.png \
    -filter_complex '[0:v]format=rgb24,split[a][b];[a]palettegen=max_colors=96:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle' \
    -map_metadata -1 -loop -1 "$repo_dir/docs/assets/ai-qa-hub-demo.gif"
  ffmpeg -y -i frames/frame-71.png -frames:v 1 -map_metadata -1 -update 1 \
    "$repo_dir/docs/assets/ai-qa-hub-demo.png"
)
```
