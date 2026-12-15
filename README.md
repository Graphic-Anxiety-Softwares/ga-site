# meridian-site

Public website and the Validator's demand-test pages. `python tools/build.py` turns `tools/ventures.json` into
`index.html` and one page per idea in `p/`; GitHub Pages serves it for free from the `main` branch (the github-pages environment only allows main); work happens on `meridian` and is merged to `main` to publish. Each page's waitlist form writes to the
Supabase `public.waitlist` table using the publishable key, which can only INSERT (no reads), so the key is safe in
public HTML. Signups and "would pay" counts feed the product factory's Validate gate.
