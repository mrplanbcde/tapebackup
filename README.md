# Publishing queue

Prepared updates for tapebackup.org. The workflow `Publish queue` publishes one item every Tuesday and Friday:
it applies the patch to `main`, rebuilds the site, checks it, pushes, deploys and checks the live page.

- **See the plan:** `queue.json` (order, dates, pages).
- **Pause:** set `"paused": true` in `queue.json`, or disable the workflow in the Actions tab.
- **Skip one item:** add `"skip": true` to it.
- **Publish one now:** Actions > Publish queue > Run workflow, enter the item number, untick "Test only".
- **Test:** every push to this branch applies and builds all waiting items without publishing.
- If an item no longer fits `main`, nothing is published and an issue "Publishing queue stopped" is opened.
