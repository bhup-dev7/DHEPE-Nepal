# Local performance review

Django development server, clean test browser on Linux. Mobile Lighthouse simulated lab runs, cold load. Values are single measurements under variable host load. No production caching, CDN or field INP is represented.

|English route|Performance|Accessibility|Best practices|SEO|LCP seconds|CLS|
|---|---:|---:|---:|---:|---:|---:|
|Home|98|100|100|100|2.20|0.016|
|Conditions|100|100|100|100|1.45|0|
|COPD|98|100|100|100|2.29|0|
|Library|100|100|100|100|1.36|0|
|Community days|98|100|100|100|2.34|0.011|
|Search for COPD|99|100|100|69|2.06|0|

The first mobile runs exposed movement when the mobile navigation and filters were initialised after first paint. The early mode check and reserved layout brought library CLS from 0.899 to zero. Serving existing 640px artwork to phones reduced Home transfer from 625,172 to 446,736 bytes. A first COPD run measured 3.11s LCP and 0.216 CLS. The initial correction reached 2.54s. The final pass reduced the mobile artwork to 62,352 bytes and moved the repeated brand block to print only. The retest reached 2.29s, under the 2.5s target. Search is intentionally excluded from indexing, accounting for the crawler score. Preserve this privacy decision.

## Local Chromium observations

Cold Playwright contexts before the final COPD image and heading refinement. One navigation per size, sampled 480ms after font readiness. Values include lazy assets requested in that window. The learning paper was an authenticated draft in an isolated database, excluded from public Lighthouse testing.

|Route|390px LCP ms|390px CLS|Bytes|1440px LCP ms|1440px CLS|Bytes|
|---|---:|---:|---:|---:|---:|---:|
|/en/|252|0.0000|447323|240|0.0001|718531|
|/ne/|280|0.0001|551211|476|0.0114|822419|
|/en/conditions/|144|0.0000|356653|172|0.0001|356653|
|/en/conditions/copd/|200|0.0161|446403|680|0.0039|547563|
|/en/library/|156|0.0000|358669|408|0.0053|358669|
|/en/programmes/community-days/|136|0.0000|354511|392|0.0001|354511|
|/en/search/?q=copd|136|0.0000|353958|436|0.0001|353958|
|Staff paper|144|0.0000|381620|764|0.0015|381620|

## Illustrated reader and responsive photography

In the local public Home sample, Chromium reported 459,756 encoded subresource bytes across 19 requests at 390px and 730,664 across 20 at 1440px. These figures exclude the HTML document. The populated staff Home sweep deliberately decoded visible and below-fold assets for screenshots. It measured 962,745 and 1,087,413 encoded subresource bytes respectively across 26 requests. This is a full capture workload, not a network speed estimate. No full original PDF was embedded in Home. The browser selects a responsive image. Original documents load on demand. Reader thumbnails and covers are separate from the full print set. Optional pre-generation reduces first-view processing. No production timing or real-device battery measurement was made.
