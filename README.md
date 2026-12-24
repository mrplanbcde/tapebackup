# Publishing queue

Prepared updates for tapebackup.org. The workflow `Publish queue` publishes one item every Tuesday and Friday:
it applies the patch to `main`, rebuilds the site, checks it, pushes, deploys and checks the live page.

- **See the plan:** `queue.json` (order, dates, pages).
- **Pause:** set `"paused": true` in `queue.json`, or disable the workflow in the Actions tab. This stops the scheduled runs. A run by hand with an item number still publishes.
- **Skip one item:** add `"skip": true` to it, then wait for the check on this branch. Later items may build on it and then need new patches.
- **Publish one now:** Actions > Publish queue > Run workflow, enter the number of the next item, untick "Test only". Not before its planned date, because the page shows that date.
- **Test:** every push to this branch or to `main` applies and builds all waiting items without publishing. Sentences without a translation are listed in the log ("UNTRANSLATED").
- If an item no longer fits `main`, nothing is published and an issue "Publishing queue stopped" is opened.
- If a deploy fails, the second run of the same day deploys again.
- After a price refresh on `main`: wait for the check, translate what it lists, and put the new translations on `main`.
- The branch `publish-queue-base` holds the versions the patches were made from. Git needs it to merge a patch when `main` has moved, so keep it. Push the new version whenever the patches are made again.
