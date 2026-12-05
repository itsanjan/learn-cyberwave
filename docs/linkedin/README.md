# docs/linkedin: everything for the LinkedIn post

**Motive:** keep the post, its media and the posting checklist next to the code they describe, so the post can be updated (or redone after the Builders Program) without hunting for files.

| What | Where | In git? | Why |
|---|---|---|---|
| Post text (draft) | [`post.md`](post.md) | ✅ | Small text; versioning the wording is useful |
| Demo video | `media/cyberwave_demo_<time>.mov` | ❌ ignored | 50–200 MB; git keeps every version forever |
| GIFs | [`../gifs/`](../gifs/) | ✅ | About 1.3 MB each, also used by the README |
| Stills | [`../screenshots/`](../screenshots/) | ✅ | Already in the repo, so reuse them |

## Make the video

```bash
bash scripts/record_demo.sh     # terminal left, Chrome (Playground Mode) right, Do Not Disturb on
```

The video lands in `media/`. Back it up somewhere other than git (iCloud, Drive) if you want to keep it.

## Posting checklist

- [ ] Watch the video once at full screen: no notifications, emails or other private windows in frame.
- [ ] Repo visibility: the post and the video's final caption mention `github.com/itsanjan/learn-cyberwave`. It's **private** now, so either make it public or remove the link before posting.
- [ ] Attach: the video (best reach), *or* the 2 GIFs plus 2–3 stills (a carousel).
- [ ] Tag the hosts and organisers only with their OK; tag `@Cyberwave` and `@Technogise`, the venue.
- [ ] Post, then paste the post URL below.

Posted: _(link)_
