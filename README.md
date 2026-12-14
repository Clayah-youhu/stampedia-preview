# Stampedia — GitHub Pages deployment starter

## Deployment
1. Review rights to publish the database, embedded art and images. Create a repository or use the existing team repository. Upload the contents (including hidden `.github` folder) to `main`, using Git or GitHub Desktop. Do not upload the ZIP itself.
2. Settings → Pages → Source → GitHub Actions. Actions → Build and deploy Stampedia → Run workflow.
3. Open the deployment URL. Test login redirect settings in Supabase and all UI chapters.
4. For future CAPI integration add `COLNECT_APP_ID` and `COLNECT_APP_SECRET` under Settings → Secrets and variables → Actions. Never commit credentials. The current workflow intentionally does not read them or call CAPI.

## Status
The full 5,065-record data and original interface are retained. Daily Picks rotates locally each day. The existing 28 curated fallback specimens remain. The build adds approved cache entries to the shared Daily Picks and immersive gallery pool. `image_cache.json` starts empty; no image is claimed verified automatically. Museum and country pages are unchanged. The daily workflow rebuilds the website, but does not fetch new images until the API adapter is completed.

## Cache format
Each approved entry: `{"record_key":"<SHA256>","image_url":"https://i.colnect.net/images/t/.../name.jpg","approved":true}`. Use the `key()` function in scripts/build.py to generate the fingerprint of the exact source record. Only approve after confirming image identity against the catalog and applicable rights. URL/picture ID deduplication is not visual hash verification. Prefer cached image bytes only if Colnect permits redistribution and storage; currently only approved URLs are embedded. Remote servers can still return incorrect content.

## Before enabling the API
Official help screenshot confirms Capi-Timestamp and Capi-Hash, HTTPS, no CORS; detailed authentication and endpoint pages were inaccessible. Existing team script and third-party library indicate HMAC-SHA256 over path + `>|<` + timestamp, HTTP/2, ordinary `list/cat/stamps/country/{cid}` and `item/cat/stamps/id/{ids}` routes. Confirm official schema, quota accounting, reset timezone, cache/image rights and original numeric catalog IDs. Existing `item_id` in cleaned data is a title, not numeric catalog ID; never assume response order equals request order. Do not copy the old fetch script: it contains a hardcoded credential; rotate it if it was shared. No secret is included in this package. Proposed budget: 30 normal requests per day shared with team, zero image search calls, reserve budget before each request with durable ledger and serialized runs; stop on quota errors, ambiguous matches or unexpected schema. Do not enable API workflow until validated. 
