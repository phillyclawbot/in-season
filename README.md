# Weekly flyer deals

This branch only holds the flyer prices for https://grocery-list-6531b.web.app.
The app on the main branch is separate.

- `deals.json`: the current deals. The site reads this file.
- `check.py`: checks new deals before they go into `deals.json`.
- `names.txt`: item names the site already has photos for.

A scheduled Claude task updates it every Thursday and Friday morning.
