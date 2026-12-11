# TapeBackup.org live SEO audit

| Scope | Observation |
| --- | --- |
| Date and source | 2026-12-11. Live responses from `https://tapebackup.org`. Source baseline `160e4173`. |
| Sitemap discovery | The live `robots.txt` declares one sitemap, `/sitemap.xml`. It is a URL set with 712 distinct entries across nine languages. |
| Page requests | curl GET with redirect following. Recorded response codes and final URLs. Parsed response HTML and headers for metadata, canonical, H1, robots, hreflang, and JSON-LD. Character counts use decoded Unicode characters. Duplicate text was compared after folding case and normalizing whitespace. |
| Link requests | Extracted HTTP and HTTPS anchors and image map links from the 712 indexable sitemap pages. Also checked linked internal HTML outside the sitemap for eligibility. Used GET for internal URLs and checked internal fragments against IDs and named anchors. Used HEAD for outbound URLs, with bounded GET retries for failed or ambiguous responses and an HTTP/1.1 retry for selected transport errors. |
| Coverage limits | The link counts cover server HTML. Browser only links, form endpoints, scripts, and other asset references are outside the anchor crawl. For outbound URLs, HTTP success alone establishes a response and can miss a soft 404, a substituted product, or an interstitial. JSON-LD checks were local syntax, context, type, common field and date shape, and duplication checks. Rich result eligibility was reviewed for the flagged QAPage use. |

## Live page findings and source fixes

| Check | Live evidence | Impact and source action |
| --- | --- | --- |
| HTTP status and redirects | 712 of 712 returned 200 directly, with zero redirect hops. | All sitemap routes resolve directly. |
| Title | 712 pages have one nonempty title. Zero identical titles after normalization. Two titles exceed 60 characters. | Long titles can be clipped in search displays. Shortened the English tape backup solutions title and the Dutch LTO-7 failure title. Both retain their page topic. |
| Meta description | 712 pages have one nonempty description. Zero identical descriptions after normalization. 179 descriptions fall below 120 characters and zero exceed 160. | Extended or replaced 179 with page specific details, within the requested range. Several Chinese descriptions previously showed unrelated snippets. The two LTO-10 buyer guide descriptions in Japanese and Chinese also had a malformed rendering of the article date. |
| Canonical | 712 pages have exactly one absolute canonical equal to the requested URL. All canonical targets returned 200 directly. | Canonicals already align with sitemap URLs. |
| H1 | 712 pages have exactly one nonempty H1. | The heading check passed across all languages. |
| Hreflang | 79 groups of nine localized pages. Each of the 711 pages in a group lists nine language entries and an English `x-default` in HTML and in the sitemap. All targets returned 200 directly, are self canonical, and have reciprocal alternate sets. The English archive advisor has no alternate cluster. | No broken pairs. The advisor is published as an English page. |
| Robots | All 712 pages use `index, follow`. No crawler specific robots meta or `X-Robots-Tag` appeared on these pages. Their paths are allowed by the live robots file. | The sitemap pages are eligible for indexing from these observed signals. |
| JSON-LD | All 3,756 script blocks parse. All pages carry JSON-LD. Five editorial answer routes across nine languages each carry 49 QAPage blocks in addition to the FAQ and breadcrumb markup. | Repeated and competing markup describes the same question. Removed all 2,205 legacy QAPage blocks in sitemap pages and the same legacy markup on 17 English Q&A pages already excluded from the sitemap. Retained the existing FAQ and breadcrumb data. The build had been adding another QAPage block after HTML serialization changed the marker syntax. The pages contain editorial answers without user answer submissions. [Google QAPage guidelines](https://developers.google.com/search/docs/appearance/structured-data/qapage) |

| Language | Sitemap pages | Titles over 60 live | Descriptions under 120 live | Remaining length findings in source |
| --- | ---: | ---: | ---: | ---: |
| en | 80 | 1 | 6 | 0 |
| de | 79 | 0 | 0 | 0 |
| fr | 79 | 0 | 0 | 0 |
| it | 79 | 0 | 0 | 0 |
| es | 79 | 0 | 5 | 0 |
| nl | 79 | 1 | 2 | 0 |
| pl | 79 | 0 | 8 | 0 |
| ja | 79 | 0 | 79 | 0 |
| zh-Hans | 79 | 0 | 79 | 0 |

## Link findings

| Link checks | Count | Notes |
| --- | ---: | --- |
| Internal anchor occurrences | 49,794 | 30,026 distinct source page and target pairs, including fragments. The crawl checked 772 distinct HTTP destinations and eight distinct internal URL and fragment combinations. |
| Internal destination results | 772 | 770 direct HTTP 200 responses, one resolved 301, and one 404. All eight HTML fragment checks passed. |
| Outbound anchor occurrences | 7,042 | 6,241 distinct source page and target pairs. The crawl checked 1,578 distinct outbound HTTP destinations. |
| Outbound HTTP 2xx | 1,380 | Three LTO Program URLs supplied 200 headers before retransfers timed out. |
| Outbound HTTP 404 or 410 | 9 | Responses reproduced with GET. The table below lists each source page. |
| Outbound unresolved | 189 | 185 HTTP 403 responses and 4 transport failures. These responses leave the linked content unverified. |

| Internal target | Live result | Source action |
| --- | --- | --- |
| `/why-tape/lto-vs-cloud` | HTTP 404 from nine language versions of `/blog/air-gap-backup-physical-tape-vs-cloud`. | Replaced the href in the article and its publishing script with the existing `/comparisons/tape-vs-cloud-5-year-cost` route. Each translated article points to the comparison in its own language. All nine targets returned 200 directly. |
| `/home` | HTTP 301 to `/`, then 200. Linked from 99 article pages. | Existing alias works. Direct link cleanup is optional. |

| Outbound destination | HEAD | GET | Source path |
| --- | ---: | ---: | --- |
| `https://hellorse.fr/produits/0768268043442` | 410 | 410 | `/fr/lto-tape-price-trend/lto6-price` |
| `https://sklep.octacom.pl/serwery/hpe-lto-6-ultrium-625tb-rw-data-tape.html` | 404 | 404 | `/pl/lto-tape-price-trend/lto6-price` |
| `https://sklep.octacom.pl/serwery/ibm-lto7-6tb-15tb.html` | 404 | 404 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://sklep.octacom.pl/serwery/str-tape-lto8-quantum-12tb-30tb-ultrium.html` | 404 | 404 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://www.amazon.it/dp/B00AHQUV3S` | 405 | 404 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.future-x.de/HPE-LTO-Ultrium-9-x-20-18-TB-Speichermedium/999360140` | 404 | 404 | `/de/lto-tape-price-trend/lto9-price` |
| `https://www.future-x.de/HPE-RW-Data-Cartridge-LTO-Ultrium-8-x-1-12-TB-Speichermedium/991866646` | 404 | 404 | `/de/lto-tape-price-trend/lto8-price` |
| `https://www.future-x.de/HPE-Ultrium-RW-Data-Cartridge-LTO-Ultrium-7-x-1-6-TB-Speichermedium/991092213` | 404 | 404 | `/de/lto-tape-price-trend/lto7-price` |
| `https://www.future-x.de/Quantum-LTO-8-Ultrium-18-TB-45-TB-Worm/999363983` | 404 | 404 | `/de/lto-tape-price-trend/lto9-price` |

<details>
<summary>Outbound destinations that need manual verification</summary>

| Outbound destination | Observed outcome | Example source path |
| --- | --- | --- |
| `https://allegro.pl/produkt/naped-tasmowy-lto-8-ultrium-30750-ext-tape-drive-bc023a-88e9eb1f-34cf-4fa6-8994-76faf96d202a` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://allegro.pl/produkt/tasma-hpe-lto-7-ultrium-data-cartridge-c7977an-fca70224-df9c-4a7e-ab68-a274ec90e323` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://allegro.pl/produkt/tasma-hpe-lto-9-ultrium-45tb-rw-do-streamera-61271cf6-1d66-43be-b15e-369ac92c42c0` | HTTP 403 | `/pl/lto-tape-price-trend/lto9-price` |
| `https://allegro.pl/produkt/tasma-ibm-ibm-lto8-ultrium-12tb-30tb-rw-4fb76ef9-b0a1-4d1f-a154-4b39eae01df3` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://allegro.pl/produkt/tasma-lto-6-hp-6-25tb-rw-c7976a-241d238a-b32a-4c35-86eb-3d8fcfc4c308` | HTTP 403 | `/pl/lto-tape-price-trend/lto6-price` |
| `https://allegro.pl/produkt/tasma-lto-7-hewlett-packard-enterprise-15tb-ultrium-rw-do-streamerow-d9136bb6-d6f2-4e60-9213-02edf19430a4` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://documentation.arcserve.com/Arcserve-UDP/Available/V6/ENU/Bookshelf_Files/HTML/Solutions%20Guide/udp_add_arch_2_tape_task.htm` | HTTP 403 | `/best-tape-backup-software` |
| `https://es.rs-online.com/web/p/cintas-de-datos/1239647` | HTTP 403 | `/es/lto-tape-price-trend/lto6-price` |
| `https://ledenicheur.fr/search?query=LTO-10` | HTTP 403 | `/fr/lto-tape-price-trend/lto10-price` |
| `https://ledenicheur.fr/search?query=LTO-9` | HTTP 403 | `/fr/lto-tape-price-trend/lto9-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/fuifilm-lto-ultrium-6-data-cartridge-178458` | HTTP 403 | `/nl/lto-tape-price-trend/lto6-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/fuifilm-lto-ultrium-7-data-cartridge-178459` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/fuifilm-lto-ultrium-8-data-cartridge-241291` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/fuifilm-lto-ultrium-9-data-cartridge-221384` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/hpe-lto-10-ultrium-75tb-rw-data-cartridge-375605` | HTTP 403 | `/nl/lto-tape-price-trend/lto10-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/hpe-lto-6-ultrium-rw-data-cartridge-purple-047529` | HTTP 403 | `/nl/lto-tape-price-trend/lto6-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/hpe-lto-7-ultrium-rw-data-cartridge-049111` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/hpe-lto-8-ultrium-rw-data-cartridge-135230` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/hpe-lto-9-ultrium-45tb-rw-data-cartridge-221386` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/ibm-lto-10-ultrium-data-cartridge-30tb-srfe-375571` | HTTP 403 | `/nl/lto-tape-price-trend/lto10-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/ibm-lto-6-ultrium-2-5-tb-data-cartridge-bafe-178456` | HTTP 403 | `/nl/lto-tape-price-trend/lto6-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/ibm-lto-7-data-cartridge-ultrium-6tb-178462` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/ibm-lto-8-ultrium-data-cartridge-12tb-178457` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/ibm-lto-9-ultrium-data-cartridge-with-barium-ferri-221383` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/quantum-lto-10-ultrium-data-tape-cartridge-30tb-na-375602` | HTTP 403 | `/nl/lto-tape-price-trend/lto10-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/quantum-lto-7-ultrium-data-tape-cartridge-178484` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/quantum-lto-8-ultrium-data-tape-cartridge-178485` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://shop.diginet.pro/en-us/editing/storage/tape-storage/quantum-lto-9-ultrium-data-tape-cartridge-with-bar-221385` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://www.bacula.org/free-tape-backup-software/` | No final HTTP status | `/best-tape-backup-software` |
| `https://www.carrefour.es/cinta-hpe-lto-9-ultrium-45-tb/0190017480527/p` | HTTP 403 | `/es/lto-tape-price-trend/lto9-price` |
| `https://www.cohesity.com/blogs/archiving-data-tape/` | HTTP 403 | `/best-tape-backup-software` |
| `https://www.conrad.fr/fr/p/hpe-lto-9-45tb-rw-non-custom-label-pack-818546814.html` | HTTP 403 | `/fr/lto-tape-price-trend/lto9-price` |
| `https://www.conrad.fr/fr/p/hpe-lto-9-ultrium-45tb-rw-data-cartridge-818513250.html` | HTTP 403 | `/fr/lto-tape-price-trend/lto9-price` |
| `https://www.conrad.it/it/search.html?search=lto%20ultrium` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.dell.com/support/home/en-us/product-support/product/powervault-lto9/docs` | HTTP 403 | `/de/why-tape/lto-tape-drive` |
| `https://www.dell.com/support/kbdoc/en-au/000122049/how-to-handle-backup-tapes` | HTTP 403 | `/de/resources/how-to-store-lto-tapes` |
| `https://www.dell.com/support/manuals/en-us/networker/nw_p_nwadmin_19.9/overview-of-tape-device-storage?guid=guid-45ea2d3f-3956-4890-aa44-db554f1db3da&lang=en-us` | HTTP 403 | `/best-tape-backup-software` |
| `https://www.eprice.it/FUJIFILM-Cartuccia-Dati-LTO-Ultrium-9-da-18TB-45TB-16659047/d-68716070` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.eprice.it/FUJIFILM-LTO-8-Ultrium-Nastro-di-Archiviazione-con-Custodia-16551221/d-13389662` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/FUJIFILM-LTO-Ultrium-7-WORM-6000GB-LTO-16495661/d-10681862` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.eprice.it/FUJIFILM-Lto-7-Ultrium-6tb-Nativi-15tb-Compr-16456574/d-8499782` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.eprice.it/HP-E-Ultrium-WORM-Data-Cartridge-LTO-Ultrium-WORM-8-Q2078W/d-11174810` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/HP-Lettore-di-Cassetta-Esterna-Lto-8-Ultrium-30750-BC023A-ABZ/d-13647129` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/HP-Lto-6-Ultrium-6-25-Tb-Mp-Worm-D-C7976W/d-4998338` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.eprice.it/HPE-Cartucce-D-inchiostro-LTO-8-Ultrium-da-30-TB-RW-Q2078A/d-11949269` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/HPE-Unita-a-Nastro-Interna-LTO-7-Ultrium-15000-BB873A/d-10986403` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.eprice.it/IBM-Cartridge-Lto-Ultrium-7-Worm-6-15-Tb-Barium-Ferr/d-68945364` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.eprice.it/IBM-LTO-8-ULTRIUM-12TB-30TB-IBTU12000R/d-11630442` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/IBM-Lto-6-Ultrium-2-5tb-6-25tb-00V7590/d-4726308` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.eprice.it/IBM-Lto-Ultrium-6-Tape-Cartridge-Worm-2-5tb-00V7591/d-8617716` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.eprice.it/QUANTUM-Cartuccia-MR-L9MQN-01-Multimediale-su-Nastro-LTO-9/d-67652682` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.eprice.it/QUANTUM-Data-Cartridge-Lto-6-Media-Cartridge-MR-L6MQN-03/d-9674361` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.eprice.it/QUANTUM-LTO-9-Disco-di-archiviazione-Cartuccia-a-nastro-18-TC-L92AN-BR/d-67773888` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.eprice.it/QUANTUM-Lto-8-Td-Half-Height-Internal-6gb-S-Sas-5-25in-B-TC-L82AN-BR/d-11116173` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/QUANTUM-Lto-8-Td-Half-Height-Tabletop-Gb-S-Sas-Black-TC-L82BN-AR/d-11116204` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/QUANTUM-MR-L6WQN-BC-LTO-2500-GB-6250-GB-Nero-Grigio-MR-L6MQN-02/d-6768118` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.eprice.it/QUANTUM-Ultrium-8-Supporto-di-Archiviazione-di-Backup-Nast-MR-L8MQN-01/d-11102820` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.eprice.it/TANDBERG-Cartuccia-Dati-Lto-9-18000-GB-434180/d-66392702` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.eprice.it/lto-ultrium-HP/d-5311701` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.hpe.com/psnow/doc/PSN4249221INEN.pdf` | No final HTTP status | `/de/resources/ltfs` |
| `https://www.hpe.com/psnow/doc/a00026511enw` | No final HTTP status | `/de/lto-tape-library` |
| `https://www.hpe.com/us/en/collaterals/collateral.c04123270.html` | No final HTTP status | `/de/why-tape/lto-tape-drive` |
| `https://www.ibm.com/docs/en/STAKKZ/con_LTOdrive_cartridges_handling_environment.html` | HTTP 403 | `/de/resources/how-to-store-lto-tapes` |
| `https://www.ibm.com/docs/en/storage-archive-sde/2.4.8?topic=planning-system-requirements` | HTTP 403 | `/de/resources/ltfs` |
| `https://www.ibm.com/docs/en/ts4300-tape-library?topic=reference-lto-media` | HTTP 403 | `/de/lto-tape` |
| `https://www.idealo.es/precios/202333684/quantum-lto-ultrium-9.html` | HTTP 403 | `/es/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.es/precios/202474609/ibm-lto-8-ultrium-tape-01pl041.html` | HTTP 403 | `/es/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.es/precios/207081259/hp-lto-ultrium-9.html` | HTTP 403 | `/es/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.es/precios/211401766/dell-lto-ultrium-9-cinta-de-datos-pack-de-1-440-bbju.html` | HTTP 403 | `/es/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.es/precios/211404809/fujifilm-lto-ultrium-7-worm-cinta-de-datos-6tb-16495661.html` | HTTP 403 | `/es/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.es/precios/211421862/ibm-cartucho-de-datos-ultrium-lto-9-18tb-45tb-02xw568.html` | HTTP 403 | `/es/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.es/precios/213711642/hpe-ultrium-8-rw-cartuchos-de-datos-library-pack-20x-12gb-30tb-q2078ah.html` | HTTP 403 | `/es/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.es/precios/213764805/hpe-lto-ultrium-9-cartucho-de-datos-rw-18tb-45tb-q2079a.html` | HTTP 403 | `/es/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.es/precios/3707364/hp-lto-6-ultrium-single.html` | HTTP 403 | `/es/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.es/precios/4384415/quantum-lto-6-ultrium-cartridge-single.html` | HTTP 403 | `/es/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.es/precios/5445863/quantum-mr-l7mqn-01.html` | HTTP 403 | `/es/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.es/precios/5445882/hp-lto-ultrium-7.html` | HTTP 403 | `/es/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.es/precios/5445903/quantum-mr-l6mqn-03.html` | HTTP 403 | `/es/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.es/precios/5445918/ibm-38l7302.html` | HTTP 403 | `/es/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.es/precios/6033465/ibm-lto-ultrium-6-00v7590.html` | HTTP 403 | `/es/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.es/precios/6033527/ibm-lto-ultrium-6-worm-00v7591.html` | HTTP 403 | `/es/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.es/precios/6041323/quantum-lto-ultrium-8.html` | HTTP 403 | `/es/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.es/precios/6041422/hp-lto-6-ultrium-eco-pack.html` | HTTP 403 | `/es/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.es/precios/6123550/hp-lto-8-ultrium-30-tb-rw-non-custom-labeled-eco-pack.html` | HTTP 403 | `/es/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.es/precios/6123554/hp-lto-8-ultrium-30-tb-rw-single.html` | HTTP 403 | `/es/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.es/precios/6123565/hp-lto-8-ultrium-30-tb-worm.html` | HTTP 403 | `/es/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.fr/prechcat.html?q=LTO-10` | HTTP 403 | `/fr/lto-tape-price-trend/lto10-price` |
| `https://www.idealo.fr/prix/204454794/quantum-lto-9-hh-sas-tc-l92an-br.html` | HTTP 403 | `/fr/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.fr/prix/215520209/hpe-lto-10-ultrium-75tb-rw-cartouche-de-donnees-q2080a.html` | HTTP 403 | `/fr/lto-tape-price-trend/lto10-price` |
| `https://www.idealo.it/confronta-prezzi/202333684/quantum-lto-ultrium-9.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/202474609/ibm-lto-8-ultrium-tape-01pl041.html` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.it/confronta-prezzi/207081259/hp-lto-ultrium-9.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/207562529/fujifilm-lto-ultrium-9-cartuccia-dati-18-tb-45-tb-16659047.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/207568619/quantum-lto-ultrium-9-worm-media-cartridge-mr-l9mqn-02.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/211404809/fujifilm-lto-ultrium-7-worm-nastro-dati-6tb-16495661.html` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.it/confronta-prezzi/211421862/ibm-cartuccia-dati-ultrium-lto-9-18tb-45tb-02xw568.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/211495607/hp-cartuccia-dati-lto-9-worm-45tb-q2079w.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/211505359/fujifilm-nastro-lto-ultrium-10-30tb-75tb-compresso-16944686.html` | HTTP 403 | `/it/lto-tape-price-trend/lto10-price` |
| `https://www.idealo.it/confronta-prezzi/213600318/quantum-cartuccia-dati-lto-ultrium-7-worm-6gb-15gb-mr-l7mqn-02.html` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.it/confronta-prezzi/213638969/ibm-cartuccia-dati-lto-ultrium-6-2-5tb-6-25tb-bafe-00v7590.html` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.it/confronta-prezzi/213711642/hpe-ultrium-8-rw-cartucce-dati-library-pack-20x-12gb-30tb-q2078ah.html` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.it/confronta-prezzi/213739468/hpe-lto-9-ultrium-45tb-rw-20-cartucce-dati-con-custodie-q2079an.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/213764805/hpe-lto-ultrium-9-cartuccia-dati-rw-18tb-45tb-q2079a.html` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.idealo.it/confronta-prezzi/213802868/tandberg-cartuccia-dati-lto-ultrium-7-6tb-15tb-ot-lto7.html` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.it/confronta-prezzi/215520209/hpe-lto-10-ultrium-75tb-rw-cartuccia-dati-q2080a.html` | HTTP 403 | `/it/lto-tape-price-trend/lto10-price` |
| `https://www.idealo.it/confronta-prezzi/3707364/hp-lto-6-ultrium-single.html` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.it/confronta-prezzi/4384415/quantum-lto-6-ultrium-cartridge-single.html` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.it/confronta-prezzi/5445863/quantum-mr-l7mqn-01.html` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.it/confronta-prezzi/5445903/quantum-mr-l6mqn-03.html` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.it/confronta-prezzi/5445918/ibm-38l7302.html` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.it/confronta-prezzi/5446062/fujifilm-16456574.html` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.idealo.it/confronta-prezzi/6041446/hp-lto-6-ultrium-worm-single.html` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.idealo.it/confronta-prezzi/6123554/hp-lto-8-ultrium-30-tb-rw-single.html` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.idealo.it/risultati.html?q=MR-L10MQN-01` | HTTP 403 | `/it/lto-tape-price-trend/lto10-price` |
| `https://www.idealo.it/risultati.html?q=Q2080A` | HTTP 403 | `/it/lto-tape-price-trend/lto10-price` |
| `https://www.idealo.it/risultati.html?q=lto-10` | HTTP 403 | `/it/lto-tape-price-trend/lto10-price` |
| `https://www.inmac-wstore.com/cartouche-magnetique-lto-dat-dlt/c887.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto10-price` |
| `https://www.inmac-wstore.com/hpe-lto-ultrium-9-x-1-18-to-support-de-stockage/p7277677.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto9-price` |
| `https://www.inmac-wstore.com/hpe-lto-ultrium-9-x-20-18-to-support-de-stockage/p7327930.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto9-price` |
| `https://www.inmac-wstore.com/hpe-rw-data-cartridge-lto-ultrium-8-x-1-12-to-support-de-stockage/p7167521.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto8-price` |
| `https://www.inmac-wstore.com/hpe-storage-lto-10-ultrium-rw-data-cartridge-lto-ultrium-10-x-1-30-to-support-de-stockage/p7544051.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto10-price` |
| `https://www.inmac-wstore.com/hpe-ultrium-rw-data-cartridge-lto-ultrium-x-1-6-to-support-de-stockage/p7017981.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto7-price` |
| `https://www.inmac-wstore.com/hpe-ultrium-rw-data-cartridge-lto-ultrium-x-1-support-de-stockage/p2643733.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto6-price` |
| `https://www.inmac-wstore.com/hpe-ultrium-worm-data-cartridge-lto-ultrium-worm-7-x-1-6-to-support-de-stockage/p7197472.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto7-price` |
| `https://www.inmac-wstore.com/hpe-ultrium-worm-data-cartridge-lto-ultrium-worm-8-x-1-12-to-support-de-stockage/p7185985.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto8-price` |
| `https://www.inmac-wstore.com/ibm-lto-ultrium-7-x-1-6-to-support-de-stockage/p7063075.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto7-price` |
| `https://www.inmac-wstore.com/ibm-lto-ultrium-8-x-1-12-to-support-de-stockage/p7181368.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto8-price` |
| `https://www.inmac-wstore.com/ibm-lto-ultrium-9-x-1-18-to-support-de-stockage/p7277678.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto9-price` |
| `https://www.inmac-wstore.com/ibm-totalstorage-lto-ultrium-6-x-1-2-5-to-support-de-stockage/p2651486.htm` | HTTP 403 | `/fr/lto-tape-price-trend/lto6-price` |
| `https://www.kelkoo.es/c/informatica/consumibles-y-almacenamiento/unidades-de-cinta-100043113/` | HTTP 403 | `/es/lto-tape-price-trend/lto8-price` |
| `https://www.kieskeurig.be/server/product/10972008-ibm-lto-ultrium-7-data-cartridge` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://www.kieskeurig.be/server/product/11376552-fujifilm-lto-ultrium-7-615tb-lto-data-cartridge` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://www.kieskeurig.be/server/product/12579852-ibm-lto-ultrium-8` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://www.kieskeurig.be/server/product/4523159-hp-ultrium-lto-7-c-7977-a` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://www.kieskeurig.be/server/product/52767429-ibm-lto-ultrium-9-18-tb-45-tb-ongelabeld-groen` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://www.kieskeurig.be/tapestations/product/52199561-fujifilm-data-cartridge-lto-ultrium-8` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://www.kieskeurig.be/tapestations/product/52200201-fujifilm-data-cartridge-fujifilm-lto9-ultrium` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://www.kieskeurig.be/toner-en-inkjetcartridges/product/50220877-hp-lto-ultrium-8-tape-12tb-30tb-q2078a` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://www.kieskeurig.nl/lege-media/product/52135386-quantum-mr-l9mqn-01-back-up-opslagmedium-lege-gegevenscartridge-18-tb-lto-126-cm` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://www.kieskeurig.nl/server/product/11376552-fujifilm-lto-ultrium-7-615tb-lto-data-cartridge` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://www.kieskeurig.nl/server/product/12579852-ibm-lto-ultrium-8` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://www.kieskeurig.nl/server/product/4521136-quantum-ultrium-8-12000gb-lto` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://www.kieskeurig.nl/server/product/4523159-hp-ultrium-lto-7-c-7977-a` | HTTP 403 | `/nl/lto-tape-price-trend/lto7-price` |
| `https://www.kieskeurig.nl/server/product/52767429-ibm-lto-ultrium-9-18-tb-45-tb-ongelabeld-groen` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://www.kieskeurig.nl/server/product/53348347-hpe-storage-lto-10-ultrium-75tb-rw-data-cartridge-30-tb-126-cm` | HTTP 403 | `/nl/lto-tape-price-trend/lto10-price` |
| `https://www.kieskeurig.nl/tapestations/product/52199561-fujifilm-data-cartridge-lto-ultrium-8` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://www.kieskeurig.nl/tapestations/product/52200201-fujifilm-data-cartridge-fujifilm-lto9-ultrium` | HTTP 403 | `/nl/lto-tape-price-trend/lto9-price` |
| `https://www.kieskeurig.nl/toner-en-inkjetcartridges/product/50220877-hp-lto-ultrium-8-tape-12tb-30tb-q2078a` | HTTP 403 | `/nl/lto-tape-price-trend/lto8-price` |
| `https://www.prix.net/prix/lecteur-de-bande-lto-3864515490710375872.html` | HTTP 403 | `/fr/lto-tape-price-trend/lto7-price` |
| `https://www.proshop.pl/Naped-stacja-dyskietek/HP-E-StoreEver-LTO-7-Ultrium-15000/2739114` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://www.proshop.pl/Naped-stacja-dyskietek/Hewlett-Packard-Enterprise-HPE-StoreEver-LTO-8-Ultrium-30750/3515124` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/HP-E-LTO-8-Ultrium-30TB-RW-Data-Cartridge/2804489` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/HP-E-Ultrium-Non-Custom-Labeled-Data-Cartridge/2532290` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/HP-E-Ultrium-RW-Data-Cartridge/2631964` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/HP-E-Ultrium-WORM-Data-Cartridge/2631965` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/HP-E-Ultrium-WORM-Data-Cartridge/2867758` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/HP-Ultrium-RW-Data-Cartridge-LTO-Ultrium-x-1/2390218` | HTTP 403 | `/pl/lto-tape-price-trend/lto6-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/IBM-LTO-Ultrium-8-x-1-12-TB-storage-media/2828000` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/IBM-Media-Tape-LTO7/2784242` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/IBM-TotalStorage-LTO-Ultrium-6-x-1-25-TB/2430863` | HTTP 403 | `/pl/lto-tape-price-trend/lto6-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/Quantum-LTO-Ultrium-6-x-1-25-TB-storage-media/2583616` | HTTP 403 | `/pl/lto-tape-price-trend/lto6-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/Quantum-LTO-Ultrium-9-18-TB-storage-media/3084719` | HTTP 403 | `/pl/lto-tape-price-trend/lto9-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/Quantum-LTO-Ultrium-x-1-12-TB-lagringsmedie/2649978` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/Quantum-LTO-Ultrium-x-1/2556976` | HTTP 403 | `/pl/lto-tape-price-trend/lto7-price` |
| `https://www.proshop.pl/Nosnik-kopii-zapasowej/Quantum-Ultrium-8-Data-Cartridge/3017353` | HTTP 403 | `/pl/lto-tape-price-trend/lto8-price` |
| `https://www.rubrik.com/blog/products-solutions/18/1/rubrik-qstar-tape-integration` | HTTP 403 | `/best-tape-backup-software` |
| `https://www.slgstore.it/catalogsearch/result/?q=LTO` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.trm.fr/cartouche-de-stockage/cartouche-lto8-fuji/` | HTTP 403 | `/fr/lto-tape-price-trend/lto8-price` |
| `https://www.trm.fr/consommables/cartouche-lto6-fuji/` | HTTP 403 | `/fr/lto-tape-price-trend/lto6-price` |
| `https://www.trm.fr/consommables/cartouche-lto7-fuji/` | HTTP 403 | `/fr/lto-tape-price-trend/lto7-price` |
| `https://www.trovaprezzi.it/prezzo_accessori-ricambi-macchine-ufficio_lto-6.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.trovaprezzi.it/prezzo_accessori-ricambi-macchine-ufficio_lto-9.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.trovaprezzi.it/prezzo_accessori-ricambi-macchine-ufficio_q2079a.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.trovaprezzi.it/prezzo_altro-informatica_02xw568.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.trovaprezzi.it/prezzo_altro-informatica_lto-8.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.trovaprezzi.it/prezzo_altro-informatica_mr-l9mqn-01.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.trovaprezzi.it/prezzo_cd-dvd-vergini_lto-10.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto10-price` |
| `https://www.trovaprezzi.it/prezzo_cd-dvd-vergini_lto-6.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.trovaprezzi.it/prezzo_cd-dvd-vergini_lto-7.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.trovaprezzi.it/prezzo_cd-dvd-vergini_lto-8.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.trovaprezzi.it/prezzo_cd-dvd-vergini_lto_9.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.trovaprezzi.it/prezzo_storage-backup_lto-7.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto7-price` |
| `https://www.trovaprezzi.it/prezzo_storage-backup_lto-8.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.trovaprezzi.it/prezzo_storage-backup_lto-9.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.trovaprezzi.it/prezzo_storage-backup_lto6_lto6.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.trovaprezzi.it/prezzo_storage-backup_nastri_lto.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto8-price` |
| `https://www.trovaprezzi.it/prezzo_storage-backup_ultrium.aspx?page=2` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |
| `https://www.trovaprezzi.it/prezzo_storage-backup_unita_nastro_lto.aspx` | HTTP 403 | `/it/lto-tape-price-trend/lto9-price` |
| `https://www.yeppon.it/collections/storage-lto-dat` | HTTP 403 | `/it/lto-tape-price-trend/lto6-price` |

</details>

## Items for human review

| Item | Why it remains |
| --- | --- |
| Nine confirmed outbound failures | These are seller product references on archived price pages. A replacement needs the same SKU and market, with the historical source relationship preserved. |
| Outbound access and transport failures | Verify the destination content in a browser in the relevant market. |
| Price refresh flags | The site's checker reports ten moves above 30 percent and one lost US LTO-6 external drive datapoint on the existing October and December snapshots. These are source data review flags. |
| Cloudflare production behavior after the source fixes | The reports above describe the current public build. The recrawl of updated HTML was local. |

## Verification

| Check | Result |
| --- | --- |
| Site build | `python3 scripts/build_site.py` succeeded twice with the final fixes and produced identical bytes on affected files. All eight translated builds reported complete segment coverage and the build emitted 712 sitemap routes. |
| package.json | It declares dependencies and contains no build, test, or lint script. The Python builder is the repository's build entry point. |
| JavaScript syntax | `node --check` passed on tracked JavaScript. |
| Repository price diagnostic | `python3 scripts/check_price_refresh.py 2026-10 2026-12` exited successfully with the 11 review flags listed above. |
| Rebuilt SEO checks | All 712 rebuilt pages have unique titles of 60 characters or fewer and unique descriptions of 120 to 160 characters. Canonical, hreflang, H1, robots, and the sitemap URL set passed again. All 1,551 remaining JSON-LD blocks passed the local checks. |
| Rebuilt body and links | Compared each rebuilt body with the live HTML. The only body changes were the nine corrected hrefs. All internal targets in rebuilt sitemap pages map to a live HTTP 200 response, including the home alias after its redirect. |
| Diff integrity | `git diff --check` passed. The baseline build regenerated unrelated sitemap date stamps, so the existing sitemap was restored after verifying its URL and alternate sets. |

<details>
<summary>Per URL audit for all 712 sitemap entries</summary>

Lengths and JSON-LD counts show live values followed by rebuilt values where they differ. `Self` means the canonical equals the full HTTPS URL. `10 reciprocal` includes the language self reference and `x-default`. `Parse OK` refers to JSON syntax. Duplicate markup is listed separately.

| URL path | Language | HTTP | Redirects | Title length | Description length | Canonical | H1 | Hreflang | Robots meta | JSON-LD |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | --- | --- | --- |
| `/` | en | 200 | 0 | 55 | 145 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de` | de | 200 | 0 | 55 | 136 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr` | fr | 200 | 0 | 54 | 145 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it` | it | 200 | 0 | 51 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es` | es | 200 | 0 | 55 | 154 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl` | nl | 200 | 0 | 55 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl` | pl | 200 | 0 | 54 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja` | ja | 200 | 0 | 39 | 80 → 135 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh` | zh-Hans | 200 | 0 | 35 | 63 → 142 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/lto-tape-price-trend` | en | 200 | 0 | 57 | 146 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/lto-tape-price-trend` | de | 200 | 0 | 47 | 129 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/lto-tape-price-trend` | fr | 200 | 0 | 48 | 126 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/lto-tape-price-trend` | it | 200 | 0 | 42 | 130 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/lto-tape-price-trend` | es | 200 | 0 | 48 | 118 → 160 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/lto-tape-price-trend` | nl | 200 | 0 | 46 | 132 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/lto-tape-price-trend` | pl | 200 | 0 | 41 | 117 → 155 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/lto-tape-price-trend` | ja | 200 | 0 | 44 | 101 → 132 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/lto-tape-price-trend` | zh-Hans | 200 | 0 | 42 | 98 → 135 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/lto-tape-price-trend/lto6-price` | en | 200 | 0 | 34 | 140 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-price-trend/lto6-price` | de | 200 | 0 | 35 | 123 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-price-trend/lto6-price` | fr | 200 | 0 | 49 | 132 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-price-trend/lto6-price` | it | 200 | 0 | 53 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-price-trend/lto6-price` | es | 200 | 0 | 53 | 116 → 159 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-price-trend/lto6-price` | nl | 200 | 0 | 45 | 126 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-price-trend/lto6-price` | pl | 200 | 0 | 40 | 126 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-price-trend/lto6-price` | ja | 200 | 0 | 33 | 92 → 122 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-price-trend/lto6-price` | zh-Hans | 200 | 0 | 28 | 80 → 123 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape-price-trend/lto7-price` | en | 200 | 0 | 55 | 137 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-price-trend/lto7-price` | de | 200 | 0 | 54 | 134 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-price-trend/lto7-price` | fr | 200 | 0 | 50 | 133 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-price-trend/lto7-price` | it | 200 | 0 | 45 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-price-trend/lto7-price` | es | 200 | 0 | 52 | 115 → 153 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-price-trend/lto7-price` | nl | 200 | 0 | 50 | 140 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-price-trend/lto7-price` | pl | 200 | 0 | 39 | 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-price-trend/lto7-price` | ja | 200 | 0 | 42 | 86 → 122 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-price-trend/lto7-price` | zh-Hans | 200 | 0 | 40 | 77 → 127 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape-price-trend/lto8-price` | en | 200 | 0 | 55 | 160 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-price-trend/lto8-price` | de | 200 | 0 | 54 | 134 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-price-trend/lto8-price` | fr | 200 | 0 | 51 | 134 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-price-trend/lto8-price` | it | 200 | 0 | 45 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-price-trend/lto8-price` | es | 200 | 0 | 46 | 120 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-price-trend/lto8-price` | nl | 200 | 0 | 47 | 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-price-trend/lto8-price` | pl | 200 | 0 | 39 | 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-price-trend/lto8-price` | ja | 200 | 0 | 42 | 96 → 124 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-price-trend/lto8-price` | zh-Hans | 200 | 0 | 40 | 92 → 127 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape-price-trend/lto9-price` | en | 200 | 0 | 58 | 140 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-price-trend/lto9-price` | de | 200 | 0 | 56 | 136 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-price-trend/lto9-price` | fr | 200 | 0 | 52 | 135 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-price-trend/lto9-price` | it | 200 | 0 | 47 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-price-trend/lto9-price` | es | 200 | 0 | 48 | 122 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-price-trend/lto9-price` | nl | 200 | 0 | 48 | 129 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-price-trend/lto9-price` | pl | 200 | 0 | 39 | 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-price-trend/lto9-price` | ja | 200 | 0 | 45 | 89 → 125 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-price-trend/lto9-price` | zh-Hans | 200 | 0 | 43 | 80 → 125 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape-price-trend/lto10-price` | en | 200 | 0 | 52 | 158 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-price-trend/lto10-price` | de | 200 | 0 | 51 | 131 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-price-trend/lto10-price` | fr | 200 | 0 | 52 | 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-price-trend/lto10-price` | it | 200 | 0 | 56 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-price-trend/lto10-price` | es | 200 | 0 | 56 | 119 → 155 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-price-trend/lto10-price` | nl | 200 | 0 | 50 | 131 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-price-trend/lto10-price` | pl | 200 | 0 | 40 | 127 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-price-trend/lto10-price` | ja | 200 | 0 | 43 | 98 → 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-price-trend/lto10-price` | zh-Hans | 200 | 0 | 42 | 95 → 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape-price-trend/history` | en | 200 | 0 | 49 | 139 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/history` | de | 200 | 0 | 55 | 153 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/history` | fr | 200 | 0 | 57 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/history` | it | 200 | 0 | 56 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/history` | es | 200 | 0 | 60 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/history` | nl | 200 | 0 | 54 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/history` | pl | 200 | 0 | 51 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/history` | ja | 200 | 0 | 33 | 76 → 134 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/history` | zh-Hans | 200 | 0 | 32 | 80 → 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/lto-tape-price-trend/oct-2026` | en | 200 | 0 | 51 | 117 → 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/oct-2026` | de | 200 | 0 | 45 | 135 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/oct-2026` | fr | 200 | 0 | 51 | 134 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/oct-2026` | it | 200 | 0 | 54 | 136 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/oct-2026` | es | 200 | 0 | 56 | 142 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/oct-2026` | nl | 200 | 0 | 51 | 139 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/oct-2026` | pl | 200 | 0 | 55 | 117 → 155 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/oct-2026` | ja | 200 | 0 | 36 | 71 → 124 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/oct-2026` | zh-Hans | 200 | 0 | 32 | 56 → 126 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/lto-tape-price-trend/sep-2026` | en | 200 | 0 | 53 | 119 → 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/sep-2026` | de | 200 | 0 | 51 | 132 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/sep-2026` | fr | 200 | 0 | 57 | 134 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/sep-2026` | it | 200 | 0 | 56 | 138 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/sep-2026` | es | 200 | 0 | 54 | 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/sep-2026` | nl | 200 | 0 | 53 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/sep-2026` | pl | 200 | 0 | 51 | 116 → 154 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/sep-2026` | ja | 200 | 0 | 36 | 70 → 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/sep-2026` | zh-Hans | 200 | 0 | 33 | 54 → 122 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/lto-tape-price-trend/aug-2026` | en | 200 | 0 | 50 | 107 → 139 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/aug-2026` | de | 200 | 0 | 48 | 123 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/aug-2026` | fr | 200 | 0 | 53 | 120 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/aug-2026` | it | 200 | 0 | 46 | 127 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/aug-2026` | es | 200 | 0 | 52 | 120 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/aug-2026` | nl | 200 | 0 | 52 | 136 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/aug-2026` | pl | 200 | 0 | 52 | 110 → 142 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/aug-2026` | ja | 200 | 0 | 33 | 59 → 124 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/aug-2026` | zh-Hans | 200 | 0 | 34 | 49 → 120 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/lto-tape-price-trend/mar-2026` | en | 200 | 0 | 46 | 112 → 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/mar-2026` | de | 200 | 0 | 48 | 125 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/mar-2026` | fr | 200 | 0 | 48 | 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/mar-2026` | it | 200 | 0 | 47 | 132 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/mar-2026` | es | 200 | 0 | 53 | 124 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/mar-2026` | nl | 200 | 0 | 52 | 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/mar-2026` | pl | 200 | 0 | 47 | 112 → 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/mar-2026` | ja | 200 | 0 | 27 | 66 → 128 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/mar-2026` | zh-Hans | 200 | 0 | 26 | 55 → 121 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/lto-tape-price-trend/jan-2026` | en | 200 | 0 | 51 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/jan-2026` | de | 200 | 0 | 44 | 136 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/jan-2026` | fr | 200 | 0 | 56 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/jan-2026` | it | 200 | 0 | 54 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/jan-2026` | es | 200 | 0 | 55 | 152 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/jan-2026` | nl | 200 | 0 | 51 | 116 → 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/jan-2026` | pl | 200 | 0 | 51 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/jan-2026` | ja | 200 | 0 | 33 | 67 → 123 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/jan-2026` | zh-Hans | 200 | 0 | 34 | 61 → 126 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/lto-tape-price-trend/nov-dec-2025` | en | 200 | 0 | 54 | 113 → 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/nov-dec-2025` | de | 200 | 0 | 51 | 125 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/nov-dec-2025` | fr | 200 | 0 | 47 | 125 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/nov-dec-2025` | it | 200 | 0 | 47 | 131 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/nov-dec-2025` | es | 200 | 0 | 47 | 136 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/nov-dec-2025` | nl | 200 | 0 | 47 | 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/nov-dec-2025` | pl | 200 | 0 | 52 | 110 → 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/nov-dec-2025` | ja | 200 | 0 | 34 | 61 → 120 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/nov-dec-2025` | zh-Hans | 200 | 0 | 39 | 55 → 122 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/lto-tape-price-trend/sep-oct-2025` | en | 200 | 0 | 54 | 113 → 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/lto-tape-price-trend/sep-oct-2025` | de | 200 | 0 | 51 | 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/lto-tape-price-trend/sep-oct-2025` | fr | 200 | 0 | 48 | 125 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/lto-tape-price-trend/sep-oct-2025` | it | 200 | 0 | 47 | 131 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/lto-tape-price-trend/sep-oct-2025` | es | 200 | 0 | 47 | 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/lto-tape-price-trend/sep-oct-2025` | nl | 200 | 0 | 47 | 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/lto-tape-price-trend/sep-oct-2025` | pl | 200 | 0 | 54 | 113 → 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/lto-tape-price-trend/sep-oct-2025` | ja | 200 | 0 | 39 | 59 → 131 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/lto-tape-price-trend/sep-oct-2025` | zh-Hans | 200 | 0 | 33 | 53 → 120 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/resources/lto-tape-migration` | en | 200 | 0 | 42 | 151 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/lto-tape-migration` | de | 200 | 0 | 47 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/lto-tape-migration` | fr | 200 | 0 | 49 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/lto-tape-migration` | it | 200 | 0 | 58 | 135 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/lto-tape-migration` | es | 200 | 0 | 53 | 147 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/lto-tape-migration` | nl | 200 | 0 | 42 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/lto-tape-migration` | pl | 200 | 0 | 44 | 129 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/lto-tape-migration` | ja | 200 | 0 | 19 | 68 → 123 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/lto-tape-migration` | zh-Hans | 200 | 0 | 16 | 52 → 124 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources/tape-storage-market` | en | 200 | 0 | 51 | 153 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/tape-storage-market` | de | 200 | 0 | 58 | 150 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/tape-storage-market` | fr | 200 | 0 | 49 | 152 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/tape-storage-market` | it | 200 | 0 | 53 | 151 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/tape-storage-market` | es | 200 | 0 | 54 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/tape-storage-market` | nl | 200 | 0 | 49 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/tape-storage-market` | pl | 200 | 0 | 51 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/tape-storage-market` | ja | 200 | 0 | 21 | 73 → 126 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/tape-storage-market` | zh-Hans | 200 | 0 | 22 | 82 → 145 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/comparisons/tape-vs-cloud-5-year-cost` | en | 200 | 0 | 43 | 152 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/comparisons/tape-vs-cloud-5-year-cost` | de | 200 | 0 | 54 | 154 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/comparisons/tape-vs-cloud-5-year-cost` | fr | 200 | 0 | 45 | 155 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/comparisons/tape-vs-cloud-5-year-cost` | it | 200 | 0 | 46 | 149 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/comparisons/tape-vs-cloud-5-year-cost` | es | 200 | 0 | 49 | 144 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/comparisons/tape-vs-cloud-5-year-cost` | nl | 200 | 0 | 52 | 153 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/comparisons/tape-vs-cloud-5-year-cost` | pl | 200 | 0 | 53 | 148 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/comparisons/tape-vs-cloud-5-year-cost` | ja | 200 | 0 | 21 | 92 → 136 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/comparisons/tape-vs-cloud-5-year-cost` | zh-Hans | 200 | 0 | 16 | 88 → 133 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/backup-calculator` | en | 200 | 0 | 49 | 148 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/backup-calculator` | de | 200 | 0 | 52 | 155 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/backup-calculator` | fr | 200 | 0 | 56 | 151 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/backup-calculator` | it | 200 | 0 | 52 | 150 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/backup-calculator` | es | 200 | 0 | 54 | 154 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/backup-calculator` | nl | 200 | 0 | 48 | 154 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/backup-calculator` | pl | 200 | 0 | 51 | 153 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/backup-calculator` | ja | 200 | 0 | 22 | 72 → 121 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/backup-calculator` | zh-Hans | 200 | 0 | 19 | 56 → 128 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/backup-software-finder` | en | 200 | 0 | 46 | 153 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/backup-software-finder` | de | 200 | 0 | 47 | 151 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/backup-software-finder` | fr | 200 | 0 | 51 | 133 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/backup-software-finder` | it | 200 | 0 | 39 | 141 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/backup-software-finder` | es | 200 | 0 | 43 | 155 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/backup-software-finder` | nl | 200 | 0 | 49 | 143 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/backup-software-finder` | pl | 200 | 0 | 51 | 149 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/backup-software-finder` | ja | 200 | 0 | 24 | 74 → 131 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/backup-software-finder` | zh-Hans | 200 | 0 | 20 | 73 → 132 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/tape-archive-advisor` | en | 200 | 0 | 49 | 159 | Self | 1 | English only | index, follow | 3 blocks, parse OK |
| `/lto-storage` | en | 200 | 0 | 56 | 133 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-storage` | de | 200 | 0 | 50 | 132 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-storage` | fr | 200 | 0 | 47 | 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-storage` | it | 200 | 0 | 50 | 122 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-storage` | es | 200 | 0 | 53 | 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-storage` | nl | 200 | 0 | 54 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-storage` | pl | 200 | 0 | 53 | 120 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-storage` | ja | 200 | 0 | 25 | 61 → 126 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-storage` | zh-Hans | 200 | 0 | 19 | 57 → 127 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources/how-to-store-lto-tapes` | en | 200 | 0 | 52 | 148 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/how-to-store-lto-tapes` | de | 200 | 0 | 47 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/how-to-store-lto-tapes` | fr | 200 | 0 | 48 | 155 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/how-to-store-lto-tapes` | it | 200 | 0 | 54 | 155 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/how-to-store-lto-tapes` | es | 200 | 0 | 49 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/how-to-store-lto-tapes` | nl | 200 | 0 | 47 | 152 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/how-to-store-lto-tapes` | pl | 200 | 0 | 55 | 144 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/how-to-store-lto-tapes` | ja | 200 | 0 | 25 | 79 → 120 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/how-to-store-lto-tapes` | zh-Hans | 200 | 0 | 20 | 46 → 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources/how-to-back-up-to-tape` | en | 200 | 0 | 49 | 145 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/how-to-back-up-to-tape` | de | 200 | 0 | 48 | 137 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/how-to-back-up-to-tape` | fr | 200 | 0 | 46 | 151 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/how-to-back-up-to-tape` | it | 200 | 0 | 56 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/how-to-back-up-to-tape` | es | 200 | 0 | 46 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/how-to-back-up-to-tape` | nl | 200 | 0 | 51 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/how-to-back-up-to-tape` | pl | 200 | 0 | 42 | 135 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/how-to-back-up-to-tape` | ja | 200 | 0 | 27 | 99 → 133 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/how-to-back-up-to-tape` | zh-Hans | 200 | 0 | 12 | 13 → 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources/owc-lto-tape-drives` | en | 200 | 0 | 54 | 140 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/owc-lto-tape-drives` | de | 200 | 0 | 50 | 142 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/owc-lto-tape-drives` | fr | 200 | 0 | 50 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/owc-lto-tape-drives` | it | 200 | 0 | 51 | 144 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/owc-lto-tape-drives` | es | 200 | 0 | 53 | 154 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/owc-lto-tape-drives` | nl | 200 | 0 | 52 | 152 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/owc-lto-tape-drives` | pl | 200 | 0 | 46 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/owc-lto-tape-drives` | ja | 200 | 0 | 47 | 108 → 131 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/owc-lto-tape-drives` | zh-Hans | 200 | 0 | 45 | 90 → 133 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/comparisons/lto-vs-object-storage` | en | 200 | 0 | 52 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/comparisons/lto-vs-object-storage` | de | 200 | 0 | 47 | 148 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/comparisons/lto-vs-object-storage` | fr | 200 | 0 | 48 | 135 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/comparisons/lto-vs-object-storage` | it | 200 | 0 | 52 | 151 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/comparisons/lto-vs-object-storage` | es | 200 | 0 | 48 | 147 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/comparisons/lto-vs-object-storage` | nl | 200 | 0 | 55 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/comparisons/lto-vs-object-storage` | pl | 200 | 0 | 51 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/comparisons/lto-vs-object-storage` | ja | 200 | 0 | 29 | 81 → 125 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/comparisons/lto-vs-object-storage` | zh-Hans | 200 | 0 | 24 | 58 → 123 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/best-tape-backup-software` | en | 200 | 0 | 56 | 142 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/best-tape-backup-software` | de | 200 | 0 | 57 | 153 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/best-tape-backup-software` | fr | 200 | 0 | 53 | 132 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/best-tape-backup-software` | it | 200 | 0 | 55 | 132 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/best-tape-backup-software` | es | 200 | 0 | 59 | 149 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/best-tape-backup-software` | nl | 200 | 0 | 55 | 139 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/best-tape-backup-software` | pl | 200 | 0 | 57 | 128 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/best-tape-backup-software` | ja | 200 | 0 | 31 | 86 → 132 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/best-tape-backup-software` | zh-Hans | 200 | 0 | 24 | 69 → 123 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/why-tape` | en | 200 | 0 | 48 | 157 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/why-tape` | de | 200 | 0 | 60 | 136 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/why-tape` | fr | 200 | 0 | 54 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/why-tape` | it | 200 | 0 | 57 | 145 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/why-tape` | es | 200 | 0 | 57 | 151 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/why-tape` | nl | 200 | 0 | 48 | 142 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/why-tape` | pl | 200 | 0 | 55 | 150 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/why-tape` | ja | 200 | 0 | 27 | 70 → 127 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/why-tape` | zh-Hans | 200 | 0 | 21 | 60 → 132 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/why-tape/lto-tape-drive` | en | 200 | 0 | 52 | 149 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/de/why-tape/lto-tape-drive` | de | 200 | 0 | 46 | 143 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/fr/why-tape/lto-tape-drive` | fr | 200 | 0 | 52 | 135 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/it/why-tape/lto-tape-drive` | it | 200 | 0 | 47 | 140 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/es/why-tape/lto-tape-drive` | es | 200 | 0 | 50 | 114 → 149 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/nl/why-tape/lto-tape-drive` | nl | 200 | 0 | 50 | 138 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/pl/why-tape/lto-tape-drive` | pl | 200 | 0 | 52 | 136 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/ja/why-tape/lto-tape-drive` | ja | 200 | 0 | 44 | 98 → 131 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/zh/why-tape/lto-tape-drive` | zh-Hans | 200 | 0 | 40 | 81 → 120 | Self | 1 | 10 reciprocal | index, follow | 5 blocks, parse OK |
| `/why-tape/lto-vs-hdd` | en | 200 | 0 | 49 | 154 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/why-tape/lto-vs-hdd` | de | 200 | 0 | 54 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/why-tape/lto-vs-hdd` | fr | 200 | 0 | 48 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/why-tape/lto-vs-hdd` | it | 200 | 0 | 56 | 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/why-tape/lto-vs-hdd` | es | 200 | 0 | 55 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/why-tape/lto-vs-hdd` | nl | 200 | 0 | 54 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/why-tape/lto-vs-hdd` | pl | 200 | 0 | 51 | 138 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/why-tape/lto-vs-hdd` | ja | 200 | 0 | 23 | 81 → 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/why-tape/lto-vs-hdd` | zh-Hans | 200 | 0 | 18 | 59 → 123 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape` | en | 200 | 0 | 50 | 136 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/lto-tape` | de | 200 | 0 | 52 | 152 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/lto-tape` | fr | 200 | 0 | 54 | 150 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/lto-tape` | it | 200 | 0 | 44 | 143 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/lto-tape` | es | 200 | 0 | 50 | 147 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/lto-tape` | nl | 200 | 0 | 50 | 138 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/lto-tape` | pl | 200 | 0 | 49 | 123 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/lto-tape` | ja | 200 | 0 | 18 | 64 → 121 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/lto-tape` | zh-Hans | 200 | 0 | 17 | 44 → 135 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/lto-tape-capacity` | en | 200 | 0 | 54 | 151 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/lto-tape-capacity` | de | 200 | 0 | 54 | 144 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/lto-tape-capacity` | fr | 200 | 0 | 45 | 142 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/lto-tape-capacity` | it | 200 | 0 | 46 | 145 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/lto-tape-capacity` | es | 200 | 0 | 51 | 160 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/lto-tape-capacity` | nl | 200 | 0 | 54 | 146 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/lto-tape-capacity` | pl | 200 | 0 | 46 | 151 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/lto-tape-capacity` | ja | 200 | 0 | 31 | 55 → 130 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/lto-tape-capacity` | zh-Hans | 200 | 0 | 26 | 63 → 125 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/lto-tape-library` | en | 200 | 0 | 54 | 140 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-library` | de | 200 | 0 | 53 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-library` | fr | 200 | 0 | 48 | 155 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-library` | it | 200 | 0 | 53 | 137 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-library` | es | 200 | 0 | 49 | 147 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-library` | nl | 200 | 0 | 53 | 138 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-library` | pl | 200 | 0 | 50 | 147 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-library` | ja | 200 | 0 | 21 | 66 → 122 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-library` | zh-Hans | 200 | 0 | 14 | 48 → 128 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape-news` | en | 200 | 0 | 48 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-news` | de | 200 | 0 | 40 | 150 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-news` | fr | 200 | 0 | 49 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-news` | it | 200 | 0 | 48 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-news` | es | 200 | 0 | 52 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-news` | nl | 200 | 0 | 41 | 153 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-news` | pl | 200 | 0 | 56 | 147 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-news` | ja | 200 | 0 | 36 | 84 → 123 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-news` | zh-Hans | 200 | 0 | 31 | 72 → 131 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources/ltfs` | en | 200 | 0 | 52 | 127 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/de/resources/ltfs` | de | 200 | 0 | 52 | 146 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/fr/resources/ltfs` | fr | 200 | 0 | 54 | 138 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/it/resources/ltfs` | it | 200 | 0 | 53 | 129 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/es/resources/ltfs` | es | 200 | 0 | 52 | 126 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/nl/resources/ltfs` | nl | 200 | 0 | 51 | 134 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/pl/resources/ltfs` | pl | 200 | 0 | 42 | 142 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/ja/resources/ltfs` | ja | 200 | 0 | 31 | 80 → 121 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/zh/resources/ltfs` | zh-Hans | 200 | 0 | 29 | 60 → 121 | Self | 1 | 10 reciprocal | index, follow | 4 blocks, parse OK |
| `/resources/lto-tape-data-recovery` | en | 200 | 0 | 47 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/lto-tape-data-recovery` | de | 200 | 0 | 51 | 158 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/lto-tape-data-recovery` | fr | 200 | 0 | 52 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/lto-tape-data-recovery` | it | 200 | 0 | 45 | 139 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/lto-tape-data-recovery` | es | 200 | 0 | 52 | 136 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/lto-tape-data-recovery` | nl | 200 | 0 | 50 | 152 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/lto-tape-data-recovery` | pl | 200 | 0 | 56 | 137 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/lto-tape-data-recovery` | ja | 200 | 0 | 27 | 60 → 134 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/lto-tape-data-recovery` | zh-Hans | 200 | 0 | 25 | 57 → 134 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/why-tape/lto-tape-lifespan` | en | 200 | 0 | 48 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/why-tape/lto-tape-lifespan` | de | 200 | 0 | 53 | 150 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/why-tape/lto-tape-lifespan` | fr | 200 | 0 | 51 | 145 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/why-tape/lto-tape-lifespan` | it | 200 | 0 | 50 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/why-tape/lto-tape-lifespan` | es | 200 | 0 | 56 | 144 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/why-tape/lto-tape-lifespan` | nl | 200 | 0 | 49 | 144 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/why-tape/lto-tape-lifespan` | pl | 200 | 0 | 57 | 126 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/why-tape/lto-tape-lifespan` | ja | 200 | 0 | 18 | 64 → 133 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/why-tape/lto-tape-lifespan` | zh-Hans | 200 | 0 | 19 | 47 → 132 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources/lto-cleaning-tapes-and-labels` | en | 200 | 0 | 44 | 146 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/lto-cleaning-tapes-and-labels` | de | 200 | 0 | 52 | 159 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/lto-cleaning-tapes-and-labels` | fr | 200 | 0 | 49 | 134 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/lto-cleaning-tapes-and-labels` | it | 200 | 0 | 45 | 127 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/lto-cleaning-tapes-and-labels` | es | 200 | 0 | 47 | 154 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/lto-cleaning-tapes-and-labels` | nl | 200 | 0 | 48 | 138 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/lto-cleaning-tapes-and-labels` | pl | 200 | 0 | 41 | 147 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/lto-cleaning-tapes-and-labels` | ja | 200 | 0 | 25 | 56 → 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/lto-cleaning-tapes-and-labels` | zh-Hans | 200 | 0 | 16 | 55 → 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/comparisons` | en | 200 | 0 | 50 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/comparisons` | de | 200 | 0 | 57 | 154 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/comparisons` | fr | 200 | 0 | 59 | 153 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/comparisons` | it | 200 | 0 | 56 | 151 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/comparisons` | es | 200 | 0 | 57 | 150 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/comparisons` | nl | 200 | 0 | 56 | 150 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/comparisons` | pl | 200 | 0 | 55 | 153 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/comparisons` | ja | 200 | 0 | 34 | 61 → 129 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/comparisons` | zh-Hans | 200 | 0 | 26 | 49 → 130 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/lto-tape-brand` | en | 200 | 0 | 49 | 136 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/lto-tape-brand` | de | 200 | 0 | 53 | 147 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/lto-tape-brand` | fr | 200 | 0 | 60 | 144 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/lto-tape-brand` | it | 200 | 0 | 53 | 143 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/lto-tape-brand` | es | 200 | 0 | 59 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/lto-tape-brand` | nl | 200 | 0 | 44 | 141 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/lto-tape-brand` | pl | 200 | 0 | 45 | 137 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/lto-tape-brand` | ja | 200 | 0 | 17 | 74 → 131 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/lto-tape-brand` | zh-Hans | 200 | 0 | 20 | 77 → 121 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources` | en | 200 | 0 | 49 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/resources` | de | 200 | 0 | 52 | 148 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/resources` | fr | 200 | 0 | 60 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/resources` | it | 200 | 0 | 53 | 154 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/resources` | es | 200 | 0 | 55 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/resources` | nl | 200 | 0 | 55 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/resources` | pl | 200 | 0 | 48 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/resources` | ja | 200 | 0 | 31 | 60 → 130 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/resources` | zh-Hans | 200 | 0 | 8 | 6 → 130 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/resources/cheap-lto-tapes` | en | 200 | 0 | 44 | 150 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/de/resources/cheap-lto-tapes` | de | 200 | 0 | 52 | 154 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/fr/resources/cheap-lto-tapes` | fr | 200 | 0 | 54 | 154 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/it/resources/cheap-lto-tapes` | it | 200 | 0 | 58 | 149 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/es/resources/cheap-lto-tapes` | es | 200 | 0 | 57 | 153 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/nl/resources/cheap-lto-tapes` | nl | 200 | 0 | 47 | 145 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/pl/resources/cheap-lto-tapes` | pl | 200 | 0 | 46 | 152 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/ja/resources/cheap-lto-tapes` | ja | 200 | 0 | 24 | 57 → 132 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/zh/resources/cheap-lto-tapes` | zh-Hans | 200 | 0 | 18 | 56 → 120 | Self | 1 | 10 reciprocal | index, follow | 3 blocks, parse OK |
| `/resources/tape-backup-software/catalogicdpx` | en | 200 | 0 | 49 | 138 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/resources/tape-backup-software/catalogicdpx` | de | 200 | 0 | 55 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/resources/tape-backup-software/catalogicdpx` | fr | 200 | 0 | 52 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/resources/tape-backup-software/catalogicdpx` | it | 200 | 0 | 57 | 151 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/resources/tape-backup-software/catalogicdpx` | es | 200 | 0 | 55 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/resources/tape-backup-software/catalogicdpx` | nl | 200 | 0 | 54 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/resources/tape-backup-software/catalogicdpx` | pl | 200 | 0 | 54 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/resources/tape-backup-software/catalogicdpx` | ja | 200 | 0 | 33 | 70 → 122 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/resources/tape-backup-software/catalogicdpx` | zh-Hans | 200 | 0 | 29 | 60 → 120 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/about` | en | 200 | 0 | 51 | 141 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/about` | de | 200 | 0 | 55 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/about` | fr | 200 | 0 | 55 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/about` | it | 200 | 0 | 51 | 154 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/about` | es | 200 | 0 | 57 | 147 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/about` | nl | 200 | 0 | 54 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/about` | pl | 200 | 0 | 49 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/about` | ja | 200 | 0 | 31 | 66 → 128 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/about` | zh-Hans | 200 | 0 | 29 | 75 → 137 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/contact` | en | 200 | 0 | 51 | 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/contact` | de | 200 | 0 | 52 | 134 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/contact` | fr | 200 | 0 | 58 | 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/contact` | it | 200 | 0 | 46 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/contact` | es | 200 | 0 | 58 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/contact` | nl | 200 | 0 | 48 | 137 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/contact` | pl | 200 | 0 | 46 | 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/contact` | ja | 200 | 0 | 34 | 75 → 136 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/contact` | zh-Hans | 200 | 0 | 27 | 56 → 125 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog` | en | 200 | 0 | 60 | 141 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog` | de | 200 | 0 | 50 | 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog` | fr | 200 | 0 | 55 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog` | it | 200 | 0 | 56 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog` | es | 200 | 0 | 55 | 135 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog` | nl | 200 | 0 | 59 | 135 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog` | pl | 200 | 0 | 53 | 138 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog` | ja | 200 | 0 | 31 | 58 → 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog` | zh-Hans | 200 | 0 | 30 | 51 → 126 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | en | 200 | 0 | 59 | 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | de | 200 | 0 | 59 | 137 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | fr | 200 | 0 | 55 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | it | 200 | 0 | 57 | 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | es | 200 | 0 | 59 | 143 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | nl | 200 | 0 | 58 | 131 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | pl | 200 | 0 | 48 | 142 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | ja | 200 | 0 | 36 | 57 → 136 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage` | zh-Hans | 200 | 0 | 32 | 58 → 128 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | en | 200 | 0 | 58 | 143 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | de | 200 | 0 | 51 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | fr | 200 | 0 | 51 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | it | 200 | 0 | 54 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | es | 200 | 0 | 57 | 155 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | nl | 200 | 0 | 61 → 41 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | pl | 200 | 0 | 52 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | ja | 200 | 0 | 38 | 65 → 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you` | zh-Hans | 200 | 0 | 39 | 51 → 135 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/air-gap-backup-physical-tape-vs-cloud` | en | 200 | 0 | 55 | 147 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/air-gap-backup-physical-tape-vs-cloud` | de | 200 | 0 | 48 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/air-gap-backup-physical-tape-vs-cloud` | fr | 200 | 0 | 52 | 140 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/air-gap-backup-physical-tape-vs-cloud` | it | 200 | 0 | 54 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/air-gap-backup-physical-tape-vs-cloud` | es | 200 | 0 | 55 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/air-gap-backup-physical-tape-vs-cloud` | nl | 200 | 0 | 55 | 148 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/air-gap-backup-physical-tape-vs-cloud` | pl | 200 | 0 | 55 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/air-gap-backup-physical-tape-vs-cloud` | ja | 200 | 0 | 35 | 74 → 121 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/air-gap-backup-physical-tape-vs-cloud` | zh-Hans | 200 | 0 | 30 | 73 → 128 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | en | 200 | 0 | 59 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | de | 200 | 0 | 54 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | fr | 200 | 0 | 59 | 124 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | it | 200 | 0 | 53 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | es | 200 | 0 | 54 | 152 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | nl | 200 | 0 | 57 | 135 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | pl | 200 | 0 | 57 | 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | ja | 200 | 0 | 36 | 67 → 121 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks` | zh-Hans | 200 | 0 | 30 | 52 → 131 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/best-value-per-terabyte-tape-backup-us` | en | 200 | 0 | 58 | 149 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/best-value-per-terabyte-tape-backup-us` | de | 200 | 0 | 53 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/best-value-per-terabyte-tape-backup-us` | fr | 200 | 0 | 55 | 141 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/best-value-per-terabyte-tape-backup-us` | it | 200 | 0 | 59 | 142 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/best-value-per-terabyte-tape-backup-us` | es | 200 | 0 | 58 | 141 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/best-value-per-terabyte-tape-backup-us` | nl | 200 | 0 | 53 | 139 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/best-value-per-terabyte-tape-backup-us` | pl | 200 | 0 | 54 | 135 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/best-value-per-terabyte-tape-backup-us` | ja | 200 | 0 | 38 | 73 → 122 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/best-value-per-terabyte-tape-backup-us` | zh-Hans | 200 | 0 | 34 | 57 → 127 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | en | 200 | 0 | 56 | 142 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | de | 200 | 0 | 50 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | fr | 200 | 0 | 48 | 154 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | it | 200 | 0 | 57 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | es | 200 | 0 | 53 | 139 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | nl | 200 | 0 | 47 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | pl | 200 | 0 | 53 | 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | ja | 200 | 0 | 31 | 66 → 131 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts` | zh-Hans | 200 | 0 | 29 | 56 → 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/fujifilm-lto-tape-production-increase` | en | 200 | 0 | 56 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/fujifilm-lto-tape-production-increase` | de | 200 | 0 | 54 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/fujifilm-lto-tape-production-increase` | fr | 200 | 0 | 53 | 144 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/fujifilm-lto-tape-production-increase` | it | 200 | 0 | 53 | 145 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/fujifilm-lto-tape-production-increase` | es | 200 | 0 | 57 | 149 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/fujifilm-lto-tape-production-increase` | nl | 200 | 0 | 59 | 148 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/fujifilm-lto-tape-production-increase` | pl | 200 | 0 | 57 | 144 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/fujifilm-lto-tape-production-increase` | ja | 200 | 0 | 41 | 86 → 121 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/fujifilm-lto-tape-production-increase` | zh-Hans | 200 | 0 | 41 | 76 → 131 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | en | 200 | 0 | 53 | 138 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | de | 200 | 0 | 57 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | fr | 200 | 0 | 55 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | it | 200 | 0 | 52 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | es | 200 | 0 | 53 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | nl | 200 | 0 | 56 | 141 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | pl | 200 | 0 | 47 | 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | ja | 200 | 0 | 30 | 54 → 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software` | zh-Hans | 200 | 0 | 27 | 47 → 127 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | en | 200 | 0 | 60 | 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | de | 200 | 0 | 57 | 141 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | fr | 200 | 0 | 53 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | it | 200 | 0 | 58 | 137 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | es | 200 | 0 | 57 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | nl | 200 | 0 | 57 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | pl | 200 | 0 | 55 | 136 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | ja | 200 | 0 | 36 | 69 → 120 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs` | zh-Hans | 200 | 0 | 31 | 60 → 122 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/lto-10-price-compatibility-buyers-guide` | en | 200 | 0 | 53 | 146 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/lto-10-price-compatibility-buyers-guide` | de | 200 | 0 | 49 | 143 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/lto-10-price-compatibility-buyers-guide` | fr | 200 | 0 | 51 | 139 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/lto-10-price-compatibility-buyers-guide` | it | 200 | 0 | 57 | 140 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/lto-10-price-compatibility-buyers-guide` | es | 200 | 0 | 59 | 143 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/lto-10-price-compatibility-buyers-guide` | nl | 200 | 0 | 55 | 133 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/lto-10-price-compatibility-buyers-guide` | pl | 200 | 0 | 50 | 125 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/lto-10-price-compatibility-buyers-guide` | ja | 200 | 0 | 33 | 78 → 131 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/lto-10-price-compatibility-buyers-guide` | zh-Hans | 200 | 0 | 32 | 75 → 123 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/lto-roadmap-365tb-tape-cartridge-capacity` | en | 200 | 0 | 54 | 148 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/lto-roadmap-365tb-tape-cartridge-capacity` | de | 200 | 0 | 53 | 140 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/lto-roadmap-365tb-tape-cartridge-capacity` | fr | 200 | 0 | 59 | 154 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/lto-roadmap-365tb-tape-cartridge-capacity` | it | 200 | 0 | 58 | 140 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/lto-roadmap-365tb-tape-cartridge-capacity` | es | 200 | 0 | 56 | 155 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/lto-roadmap-365tb-tape-cartridge-capacity` | nl | 200 | 0 | 54 | 143 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/lto-roadmap-365tb-tape-cartridge-capacity` | pl | 200 | 0 | 60 | 138 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/lto-roadmap-365tb-tape-cartridge-capacity` | ja | 200 | 0 | 45 | 78 → 126 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/lto-roadmap-365tb-tape-cartridge-capacity` | zh-Hans | 200 | 0 | 43 | 13 → 133 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/lto-tape-backup-costs-workflow-reality` | en | 200 | 0 | 59 | 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/lto-tape-backup-costs-workflow-reality` | de | 200 | 0 | 50 | 143 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/lto-tape-backup-costs-workflow-reality` | fr | 200 | 0 | 46 | 152 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/lto-tape-backup-costs-workflow-reality` | it | 200 | 0 | 58 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/lto-tape-backup-costs-workflow-reality` | es | 200 | 0 | 54 | 153 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/lto-tape-backup-costs-workflow-reality` | nl | 200 | 0 | 32 | 155 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/lto-tape-backup-costs-workflow-reality` | pl | 200 | 0 | 55 | 152 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/lto-tape-backup-costs-workflow-reality` | ja | 200 | 0 | 33 | 69 → 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/lto-tape-backup-costs-workflow-reality` | zh-Hans | 200 | 0 | 29 | 57 → 126 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | en | 200 | 0 | 59 | 145 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | de | 200 | 0 | 51 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | fr | 200 | 0 | 57 | 136 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | it | 200 | 0 | 54 | 142 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | es | 200 | 0 | 54 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | nl | 200 | 0 | 58 | 137 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | pl | 200 | 0 | 54 | 144 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | ja | 200 | 0 | 53 | 99 → 129 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive` | zh-Hans | 200 | 0 | 51 | 83 → 126 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | en | 200 | 0 | 51 | 149 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | de | 200 | 0 | 47 | 134 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | fr | 200 | 0 | 46 | 150 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | it | 200 | 0 | 55 | 144 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | es | 200 | 0 | 56 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | nl | 200 | 0 | 48 | 133 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | pl | 200 | 0 | 49 | 149 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | ja | 200 | 0 | 19 | 61 → 132 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/offsite-tape-backups-still-beat-most-good-enough-plans` | zh-Hans | 200 | 0 | 19 | 46 → 131 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | en | 200 | 0 | 55 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | de | 200 | 0 | 59 | 154 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | fr | 200 | 0 | 54 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | it | 200 | 0 | 55 | 154 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | es | 200 | 0 | 49 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | nl | 200 | 0 | 59 | 143 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | pl | 200 | 0 | 48 | 152 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | ja | 200 | 0 | 31 | 65 → 135 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag` | zh-Hans | 200 | 0 | 26 | 47 → 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | en | 200 | 0 | 60 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | de | 200 | 0 | 51 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | fr | 200 | 0 | 49 | 147 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | it | 200 | 0 | 57 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | es | 200 | 0 | 58 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | nl | 200 | 0 | 58 | 152 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | pl | 200 | 0 | 57 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | ja | 200 | 0 | 34 | 69 → 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/scriptable-linux-tape-backups-still-have-a-process-problem` | zh-Hans | 200 | 0 | 30 | 57 → 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/tape-backup-5-year-total-cost-of-ownership` | en | 200 | 0 | 57 | 138 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/tape-backup-5-year-total-cost-of-ownership` | de | 200 | 0 | 50 | 120 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/tape-backup-5-year-total-cost-of-ownership` | fr | 200 | 0 | 45 | 120 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/tape-backup-5-year-total-cost-of-ownership` | it | 200 | 0 | 55 | 136 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/tape-backup-5-year-total-cost-of-ownership` | es | 200 | 0 | 49 | 124 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/tape-backup-5-year-total-cost-of-ownership` | nl | 200 | 0 | 46 | 115 → 154 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/tape-backup-5-year-total-cost-of-ownership` | pl | 200 | 0 | 46 | 116 → 157 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/tape-backup-5-year-total-cost-of-ownership` | ja | 200 | 0 | 34 | 54 → 131 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/tape-backup-5-year-total-cost-of-ownership` | zh-Hans | 200 | 0 | 31 | 50 → 129 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/tape-backup-encryption-security-compared` | en | 200 | 0 | 59 | 151 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/tape-backup-encryption-security-compared` | de | 200 | 0 | 51 | 131 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/tape-backup-encryption-security-compared` | fr | 200 | 0 | 50 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/tape-backup-encryption-security-compared` | it | 200 | 0 | 52 | 135 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/tape-backup-encryption-security-compared` | es | 200 | 0 | 45 | 145 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/tape-backup-encryption-security-compared` | nl | 200 | 0 | 49 | 147 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/tape-backup-encryption-security-compared` | pl | 200 | 0 | 45 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/tape-backup-encryption-security-compared` | ja | 200 | 0 | 36 | 65 → 131 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/tape-backup-encryption-security-compared` | zh-Hans | 200 | 0 | 30 | 56 → 131 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/tape-backup-energy-use-and-operating-cost` | en | 200 | 0 | 58 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/tape-backup-energy-use-and-operating-cost` | de | 200 | 0 | 56 | 137 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/tape-backup-energy-use-and-operating-cost` | fr | 200 | 0 | 49 | 140 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/tape-backup-energy-use-and-operating-cost` | it | 200 | 0 | 53 | 135 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/tape-backup-energy-use-and-operating-cost` | es | 200 | 0 | 51 | 144 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/tape-backup-energy-use-and-operating-cost` | nl | 200 | 0 | 58 | 151 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/tape-backup-energy-use-and-operating-cost` | pl | 200 | 0 | 50 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/tape-backup-energy-use-and-operating-cost` | ja | 200 | 0 | 34 | 65 → 129 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/tape-backup-energy-use-and-operating-cost` | zh-Hans | 200 | 0 | 28 | 52 → 129 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/tape-backup-software-integration-tradeoffs` | en | 200 | 0 | 59 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/tape-backup-software-integration-tradeoffs` | de | 200 | 0 | 54 | 154 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/tape-backup-software-integration-tradeoffs` | fr | 200 | 0 | 47 | 133 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/tape-backup-software-integration-tradeoffs` | it | 200 | 0 | 57 | 134 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/tape-backup-software-integration-tradeoffs` | es | 200 | 0 | 50 | 146 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/tape-backup-software-integration-tradeoffs` | nl | 200 | 0 | 52 | 142 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/tape-backup-software-integration-tradeoffs` | pl | 200 | 0 | 56 | 146 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/tape-backup-software-integration-tradeoffs` | ja | 200 | 0 | 34 | 70 → 133 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/tape-backup-software-integration-tradeoffs` | zh-Hans | 200 | 0 | 27 | 64 → 120 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/tape-backup-solutions` | en | 200 | 0 | 70 → 48 | 149 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/de/blog/tape-backup-solutions` | de | 200 | 0 | 55 | 142 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/fr/blog/tape-backup-solutions` | fr | 200 | 0 | 59 | 155 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/it/blog/tape-backup-solutions` | it | 200 | 0 | 56 | 154 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/es/blog/tape-backup-solutions` | es | 200 | 0 | 58 | 144 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/nl/blog/tape-backup-solutions` | nl | 200 | 0 | 59 | 152 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/pl/blog/tape-backup-solutions` | pl | 200 | 0 | 58 | 153 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/ja/blog/tape-backup-solutions` | ja | 200 | 0 | 39 | 76 → 129 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/zh/blog/tape-backup-solutions` | zh-Hans | 200 | 0 | 39 | 59 → 132 | Self | 1 | 10 reciprocal | index, follow | 2 blocks, parse OK |
| `/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | en | 200 | 0 | 58 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | de | 200 | 0 | 57 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | fr | 200 | 0 | 52 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | it | 200 | 0 | 58 | 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | es | 200 | 0 | 52 | 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | nl | 200 | 0 | 58 | 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | pl | 200 | 0 | 54 | 142 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | ja | 200 | 0 | 31 | 55 → 134 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again` | zh-Hans | 200 | 0 | 29 | 56 → 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | en | 200 | 0 | 57 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | de | 200 | 0 | 55 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | fr | 200 | 0 | 54 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | it | 200 | 0 | 57 | 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | es | 200 | 0 | 49 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | nl | 200 | 0 | 50 | 141 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | pl | 200 | 0 | 55 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | ja | 200 | 0 | 35 | 65 → 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test` | zh-Hans | 200 | 0 | 29 | 70 → 126 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | en | 200 | 0 | 60 | 135 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | de | 200 | 0 | 53 | 132 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | fr | 200 | 0 | 60 | 126 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | it | 200 | 0 | 53 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | es | 200 | 0 | 55 | 141 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | nl | 200 | 0 | 60 | 138 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | pl | 200 | 0 | 55 | 139 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | ja | 200 | 0 | 33 | 59 → 134 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures` | zh-Hans | 200 | 0 | 31 | 42 → 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | en | 200 | 0 | 56 | 141 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | de | 200 | 0 | 44 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | fr | 200 | 0 | 52 | 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | it | 200 | 0 | 57 | 151 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | es | 200 | 0 | 39 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | nl | 200 | 0 | 55 | 143 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | pl | 200 | 0 | 58 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | ja | 200 | 0 | 32 | 58 → 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy` | zh-Hans | 200 | 0 | 28 | 56 → 121 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | en | 200 | 0 | 59 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | de | 200 | 0 | 54 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | fr | 200 | 0 | 53 | 144 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | it | 200 | 0 | 54 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | es | 200 | 0 | 57 | 153 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | nl | 200 | 0 | 59 | 141 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | pl | 200 | 0 | 56 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | ja | 200 | 0 | 29 | 56 → 130 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them` | zh-Hans | 200 | 0 | 33 | 55 → 128 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | en | 200 | 0 | 59 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | de | 200 | 0 | 51 | 148 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | fr | 200 | 0 | 51 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | it | 200 | 0 | 56 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | es | 200 | 0 | 54 | 139 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | nl | 200 | 0 | 50 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | pl | 200 | 0 | 50 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | ja | 200 | 0 | 29 | 58 → 132 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/which-lto-drive-should-you-buy-without-regretting-it-later` | zh-Hans | 200 | 0 | 29 | 53 → 132 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | en | 200 | 0 | 60 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | de | 200 | 0 | 55 | 153 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | fr | 200 | 0 | 58 | 142 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | it | 200 | 0 | 60 | 145 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | es | 200 | 0 | 57 | 149 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | nl | 200 | 0 | 60 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | pl | 200 | 0 | 60 | 143 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | ja | 200 | 0 | 34 | 70 → 123 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying` | zh-Hans | 200 | 0 | 37 | 58 → 133 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/tape-q-and-a` | en | 200 | 0 | 52 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/de/tape-q-and-a` | de | 200 | 0 | 52 | 146 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/fr/tape-q-and-a` | fr | 200 | 0 | 51 | 127 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/it/tape-q-and-a` | it | 200 | 0 | 60 | 132 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/es/tape-q-and-a` | es | 200 | 0 | 51 | 150 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/nl/tape-q-and-a` | nl | 200 | 0 | 56 | 134 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/pl/tape-q-and-a` | pl | 200 | 0 | 49 | 140 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/ja/tape-q-and-a` | ja | 200 | 0 | 28 | 62 → 129 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/zh/tape-q-and-a` | zh-Hans | 200 | 0 | 25 | 49 → 120 | Self | 1 | 10 reciprocal | index, follow | 1 blocks, parse OK |
| `/tape-q-and-a/mainframe-open-systems-archive` | en | 200 | 0 | 58 | 153 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/de/tape-q-and-a/mainframe-open-systems-archive` | de | 200 | 0 | 45 | 141 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/fr/tape-q-and-a/mainframe-open-systems-archive` | fr | 200 | 0 | 52 | 143 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/it/tape-q-and-a/mainframe-open-systems-archive` | it | 200 | 0 | 54 | 148 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/es/tape-q-and-a/mainframe-open-systems-archive` | es | 200 | 0 | 51 | 143 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/nl/tape-q-and-a/mainframe-open-systems-archive` | nl | 200 | 0 | 59 | 140 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/pl/tape-q-and-a/mainframe-open-systems-archive` | pl | 200 | 0 | 58 | 143 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/ja/tape-q-and-a/mainframe-open-systems-archive` | ja | 200 | 0 | 31 | 67 → 121 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/zh/tape-q-and-a/mainframe-open-systems-archive` | zh-Hans | 200 | 0 | 20 | 49 → 129 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/tape-q-and-a/multi-tier-data-protection-strategy` | en | 200 | 0 | 52 | 154 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/de/tape-q-and-a/multi-tier-data-protection-strategy` | de | 200 | 0 | 41 | 141 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/fr/tape-q-and-a/multi-tier-data-protection-strategy` | fr | 200 | 0 | 54 | 151 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/it/tape-q-and-a/multi-tier-data-protection-strategy` | it | 200 | 0 | 60 | 151 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/es/tape-q-and-a/multi-tier-data-protection-strategy` | es | 200 | 0 | 50 | 143 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/nl/tape-q-and-a/multi-tier-data-protection-strategy` | nl | 200 | 0 | 55 | 154 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/pl/tape-q-and-a/multi-tier-data-protection-strategy` | pl | 200 | 0 | 50 | 155 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/ja/tape-q-and-a/multi-tier-data-protection-strategy` | ja | 200 | 0 | 26 | 62 → 132 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/zh/tape-q-and-a/multi-tier-data-protection-strategy` | zh-Hans | 200 | 0 | 20 | 47 → 128 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | en | 200 | 0 | 53 | 151 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/de/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | de | 200 | 0 | 41 | 152 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/fr/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | fr | 200 | 0 | 52 | 141 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/it/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | it | 200 | 0 | 57 | 147 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/es/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | es | 200 | 0 | 55 | 141 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/nl/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | nl | 200 | 0 | 54 | 154 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/pl/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | pl | 200 | 0 | 49 | 140 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/ja/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | ja | 200 | 0 | 27 | 51 → 121 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/zh/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport` | zh-Hans | 200 | 0 | 20 | 46 → 133 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | en | 200 | 0 | 54 | 155 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/de/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | de | 200 | 0 | 54 | 150 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/fr/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | fr | 200 | 0 | 46 | 149 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/it/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | it | 200 | 0 | 49 | 141 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/es/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | es | 200 | 0 | 46 | 135 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/nl/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | nl | 200 | 0 | 55 | 139 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/pl/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | pl | 200 | 0 | 51 | 152 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/ja/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | ja | 200 | 0 | 23 | 61 → 132 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/zh/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage` | zh-Hans | 200 | 0 | 20 | 42 → 126 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | en | 200 | 0 | 60 | 146 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/de/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | de | 200 | 0 | 48 | 130 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/fr/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | fr | 200 | 0 | 58 | 120 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/it/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | it | 200 | 0 | 56 | 148 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/es/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | es | 200 | 0 | 55 | 139 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/nl/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | nl | 200 | 0 | 55 | 136 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/pl/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | pl | 200 | 0 | 51 | 135 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/ja/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | ja | 200 | 0 | 28 | 58 → 140 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |
| `/zh/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems` | zh-Hans | 200 | 0 | 24 | 42 → 136 | Self | 1 | 10 reciprocal | index, follow | 51 → 2 blocks, parse OK, repeated QAPage removed |

</details>

<details>
<summary>Changed files</summary>

| File |
| --- |
| `api/_knowledge.js` |
| `blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `blog/tape-backup-solutions/index.html` |
| `data/i18n/tm/de.1.json` |
| `data/i18n/tm/es.1.json` |
| `data/i18n/tm/fr.1.json` |
| `data/i18n/tm/it.1.json` |
| `data/i18n/tm/ja.1.json` |
| `data/i18n/tm/nl.1.json` |
| `data/i18n/tm/pl.1.json` |
| `data/i18n/tm/zh.1.json` |
| `data/seo-metadata.json` |
| `de/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `de/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `de/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `de/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `de/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `de/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `docs/AUDIT-2026-12-11-codex.md` |
| `es/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `es/lto-tape-price-trend/index.html` |
| `es/lto-tape-price-trend/lto10-price/index.html` |
| `es/lto-tape-price-trend/lto6-price/index.html` |
| `es/lto-tape-price-trend/lto7-price/index.html` |
| `es/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `es/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `es/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `es/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `es/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `es/why-tape/lto-tape-drive/index.html` |
| `fr/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `fr/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `fr/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `fr/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `fr/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `fr/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `it/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `it/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `it/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `it/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `it/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `it/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `ja/about/index.html` |
| `ja/backup-calculator/index.html` |
| `ja/backup-software-finder/index.html` |
| `ja/best-tape-backup-software/index.html` |
| `ja/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage/index.html` |
| `ja/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you/index.html` |
| `ja/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `ja/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks/index.html` |
| `ja/blog/best-value-per-terabyte-tape-backup-us/index.html` |
| `ja/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts/index.html` |
| `ja/blog/fujifilm-lto-tape-production-increase/index.html` |
| `ja/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software/index.html` |
| `ja/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs/index.html` |
| `ja/blog/index.html` |
| `ja/blog/lto-10-price-compatibility-buyers-guide/index.html` |
| `ja/blog/lto-roadmap-365tb-tape-cartridge-capacity/index.html` |
| `ja/blog/lto-tape-backup-costs-workflow-reality/index.html` |
| `ja/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive/index.html` |
| `ja/blog/offsite-tape-backups-still-beat-most-good-enough-plans/index.html` |
| `ja/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag/index.html` |
| `ja/blog/scriptable-linux-tape-backups-still-have-a-process-problem/index.html` |
| `ja/blog/tape-backup-5-year-total-cost-of-ownership/index.html` |
| `ja/blog/tape-backup-encryption-security-compared/index.html` |
| `ja/blog/tape-backup-energy-use-and-operating-cost/index.html` |
| `ja/blog/tape-backup-software-integration-tradeoffs/index.html` |
| `ja/blog/tape-backup-solutions/index.html` |
| `ja/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again/index.html` |
| `ja/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test/index.html` |
| `ja/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures/index.html` |
| `ja/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy/index.html` |
| `ja/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them/index.html` |
| `ja/blog/which-lto-drive-should-you-buy-without-regretting-it-later/index.html` |
| `ja/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying/index.html` |
| `ja/comparisons/index.html` |
| `ja/comparisons/lto-vs-object-storage/index.html` |
| `ja/comparisons/tape-vs-cloud-5-year-cost/index.html` |
| `ja/contact/index.html` |
| `ja/index.html` |
| `ja/lto-storage/index.html` |
| `ja/lto-tape-brand/index.html` |
| `ja/lto-tape-capacity/index.html` |
| `ja/lto-tape-library/index.html` |
| `ja/lto-tape-news/index.html` |
| `ja/lto-tape-price-trend/aug-2026/index.html` |
| `ja/lto-tape-price-trend/history/index.html` |
| `ja/lto-tape-price-trend/index.html` |
| `ja/lto-tape-price-trend/jan-2026/index.html` |
| `ja/lto-tape-price-trend/lto10-price/index.html` |
| `ja/lto-tape-price-trend/lto6-price/index.html` |
| `ja/lto-tape-price-trend/lto7-price/index.html` |
| `ja/lto-tape-price-trend/lto8-price/index.html` |
| `ja/lto-tape-price-trend/lto9-price/index.html` |
| `ja/lto-tape-price-trend/mar-2026/index.html` |
| `ja/lto-tape-price-trend/nov-dec-2025/index.html` |
| `ja/lto-tape-price-trend/oct-2026/index.html` |
| `ja/lto-tape-price-trend/sep-2026/index.html` |
| `ja/lto-tape-price-trend/sep-oct-2025/index.html` |
| `ja/lto-tape/index.html` |
| `ja/resources/cheap-lto-tapes/index.html` |
| `ja/resources/how-to-back-up-to-tape/index.html` |
| `ja/resources/how-to-store-lto-tapes/index.html` |
| `ja/resources/index.html` |
| `ja/resources/ltfs/index.html` |
| `ja/resources/lto-cleaning-tapes-and-labels/index.html` |
| `ja/resources/lto-tape-data-recovery/index.html` |
| `ja/resources/lto-tape-migration/index.html` |
| `ja/resources/owc-lto-tape-drives/index.html` |
| `ja/resources/tape-backup-software/catalogicdpx/index.html` |
| `ja/resources/tape-storage-market/index.html` |
| `ja/tape-q-and-a/index.html` |
| `ja/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `ja/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `ja/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `ja/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `ja/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `ja/why-tape/index.html` |
| `ja/why-tape/lto-tape-drive/index.html` |
| `ja/why-tape/lto-tape-lifespan/index.html` |
| `ja/why-tape/lto-vs-hdd/index.html` |
| `llms-full.txt` |
| `llms.txt` |
| `lto-tape-price-trend/aug-2026/index.html` |
| `lto-tape-price-trend/mar-2026/index.html` |
| `lto-tape-price-trend/nov-dec-2025/index.html` |
| `lto-tape-price-trend/oct-2026/index.html` |
| `lto-tape-price-trend/sep-2026/index.html` |
| `lto-tape-price-trend/sep-oct-2025/index.html` |
| `nl/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you/index.html` |
| `nl/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `nl/blog/tape-backup-5-year-total-cost-of-ownership/index.html` |
| `nl/lto-tape-price-trend/jan-2026/index.html` |
| `nl/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `nl/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `nl/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `nl/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `nl/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `pl/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `pl/blog/tape-backup-5-year-total-cost-of-ownership/index.html` |
| `pl/lto-tape-price-trend/aug-2026/index.html` |
| `pl/lto-tape-price-trend/index.html` |
| `pl/lto-tape-price-trend/mar-2026/index.html` |
| `pl/lto-tape-price-trend/nov-dec-2025/index.html` |
| `pl/lto-tape-price-trend/oct-2026/index.html` |
| `pl/lto-tape-price-trend/sep-2026/index.html` |
| `pl/lto-tape-price-trend/sep-oct-2025/index.html` |
| `pl/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `pl/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `pl/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `pl/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `pl/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `scripts/build_site.py` |
| `scripts/publish_news_post.py` |
| `tape-q-and-a/ai-analytics-storage-at-scale/index.html` |
| `tape-q-and-a/ai-media-workflow-automation/index.html` |
| `tape-q-and-a/collaborative-video-production-archive/index.html` |
| `tape-q-and-a/how-can-creative-teams-quickly-deploy-a-media-asset-management-system-to-organize-and-search-growing-video-libraries/index.html` |
| `tape-q-and-a/how-can-educational-webinars-help-it-professionals-better-understand-modern-enterprise-backup-and-data-protection-strategies/index.html` |
| `tape-q-and-a/how-can-on-demand-webinars-help-it-teams-understand-modern-storage-infrastructure-for-high-performance-data-workloads/index.html` |
| `tape-q-and-a/how-can-organizations-design-storage-architectures-that-reliably-support-the-performance-demands-of-large-scale-4k-video-production-workflows/index.html` |
| `tape-q-and-a/how-can-organizations-test-and-evaluate-enterprise-backup-storage-solutions-before-deploying-them-in-production-environments/index.html` |
| `tape-q-and-a/how-can-personalized-outreach-programs-help-technology-vendors-build-stronger-relationships-with-targeted-enterprise-customers/index.html` |
| `tape-q-and-a/how-is-nvme-technology-changing-storage-architectures-for-modern-media-and-entertainment-production-workflows/index.html` |
| `tape-q-and-a/how-should-media-organizations-evaluate-different-storage-options-when-building-a-long-term-archive-strategy-for-large-video-and-media-content-libraries/index.html` |
| `tape-q-and-a/how-should-organizations-return-removable-storage-dock-systems-and-cartridges-for-repair-in-enterprise-environments-in-the-asia-pacific-region/index.html` |
| `tape-q-and-a/hybrid-cloud-object-storage/index.html` |
| `tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `tape-q-and-a/modern-backup-infrastructure/index.html` |
| `tape-q-and-a/modern-data-infrastructure-for-ai/index.html` |
| `tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `tape-q-and-a/resilient-data-protection-architecture/index.html` |
| `tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `tape-q-and-a/what-are-the-spectre-and-meltdown-vulnerabilities-and-how-do-they-allow-attackers-to-access-protected-system-memory/index.html` |
| `tape-q-and-a/what-challenges-do-media-organizations-face-when-transitioning-from-traditional-hd-production-to-modern-4k-video-workflows/index.html` |
| `tape-q-and-a/what-factors-should-organizations-consider-when-choosing-between-cloud-storage-and-on-premises-solutions-for-long-term-media-archives/index.html` |
| `tape-q-and-a/what-happens-after-submitting-a-request-to-schedule-a-meeting-with-a-technical-solutions-team/index.html` |
| `tape-q-and-a/what-happens-after-you-submit-a-request-for-information-about-large-scale-archival-storage-solutions/index.html` |
| `tape-q-and-a/what-infrastructure-and-workflow-changes-are-required-when-media-organizations-transition-from-hd-production-to-full-4k-content-creation/index.html` |
| `tape-q-and-a/what-is-a-sql-injection-vulnerability-in-backup-appliance-management-interfaces-and-how-should-organizations-address-it/index.html` |
| `tape-q-and-a/what-is-an-api-authentication-vulnerability-in-a-storage-appliance-controller-and-how-should-organizations-mitigate-the-risk/index.html` |
| `tape-q-and-a/what-is-an-rmi-session-hijacking-vulnerability-in-media-asset-management-servers-and-how-should-organizations-respond/index.html` |
| `tape-q-and-a/what-is-the-apache-struts-rest-plug-in-vulnerability-and-how-can-organizations-mitigate-the-associated-security-risk/index.html` |
| `tape-q-and-a/what-is-the-correct-procedure-for-returning-standalone-enterprise-tape-drives-for-repair-in-europe-the-middle-east-and-africa/index.html` |
| `tape-q-and-a/what-is-the-correct-procedure-for-returning-standalone-enterprise-tape-drives-for-repair-in-north-america/index.html` |
| `tape-q-and-a/what-is-the-correct-process-for-returning-enterprise-tape-autoloaders-or-tape-drive-units-for-repair-in-the-asia-pacific-region/index.html` |
| `tape-q-and-a/what-is-the-correct-process-for-returning-enterprise-tape-media-under-warranty-in-north-america/index.html` |
| `tape-q-and-a/what-is-the-ghost-glibc-vulnerability-and-why-is-it-considered-a-serious-risk-for-linux-based-systems/index.html` |
| `tape-q-and-a/what-is-the-heartbleed-vulnerability-in-openssl-and-how-can-it-impact-systems-that-use-encrypted-communications/index.html` |
| `tape-q-and-a/what-is-the-log4j-remote-code-execution-vulnerability-and-why-did-it-become-a-major-concern-for-enterprise-software-environments/index.html` |
| `tape-q-and-a/what-is-the-petya-ransomware-attack-and-how-does-it-spread-within-enterprise-networks/index.html` |
| `tape-q-and-a/what-is-the-proper-procedure-for-returning-a-dead-on-arrival-enterprise-tape-drive-for-warranty-processing-in-europe-the-middle-east-and-africa/index.html` |
| `tape-q-and-a/what-is-the-proper-procedure-for-returning-a-dead-on-arrival-enterprise-tape-drive-in-north-america/index.html` |
| `tape-q-and-a/what-is-the-proper-procedure-for-returning-enterprise-tape-media-cartridges-for-warranty-processing-in-europe-the-middle-east-and-africa/index.html` |
| `tape-q-and-a/what-is-the-proper-procedure-for-returning-removable-storage-dock-systems-and-cartridges-for-warranty-service-in-europe-the-middle-east-and-africa/index.html` |
| `tape-q-and-a/what-is-the-proper-procedure-for-returning-standalone-enterprise-tape-drives-for-repair-in-the-asia-pacific-region/index.html` |
| `tape-q-and-a/what-is-the-recommended-procedure-for-returning-defective-standalone-tape-drives-in-enterprise-environments-within-the-asia-pacific-region/index.html` |
| `tape-q-and-a/what-is-the-recommended-procedure-for-returning-enterprise-tape-autoloaders-or-drive-modules-for-repair-in-europe-the-middle-east-and-africa/index.html` |
| `tape-q-and-a/what-is-the-recommended-process-for-returning-enterprise-tape-media-cartridges-for-warranty-service-in-the-asia-pacific-region/index.html` |
| `tape-q-and-a/what-is-the-recommended-process-for-returning-standalone-enterprise-tape-drives-for-repair-in-europe-the-middle-east-and-africa/index.html` |
| `tape-q-and-a/what-is-the-recommended-process-for-returning-standalone-enterprise-tape-drives-for-repair-or-replacement-in-europe-the-middle-east-and-africa/index.html` |
| `tape-q-and-a/what-is-the-recommended-process-for-returning-standalone-enterprise-tape-drives-for-warranty-service-in-the-asia-pacific-region/index.html` |
| `tape-q-and-a/what-is-the-samba-heimdal-kerberos-vulnerability-and-why-can-it-allow-server-impersonation-attacks/index.html` |
| `tape-q-and-a/what-is-the-sambacry-vulnerability-and-how-can-it-lead-to-remote-code-execution-on-file-servers/index.html` |
| `tape-q-and-a/what-is-the-shellshock-vulnerability-in-the-gnu-bash-shell-and-why-does-it-pose-a-major-security-risk-for-linux-based-systems/index.html` |
| `tape-q-and-a/what-is-wannacry-ransomware-and-how-does-it-spread-across-enterprise-systems/index.html` |
| `tape-q-and-a/what-occurs-after-submitting-a-request-for-information-about-enterprise-data-infrastructure-or-storage-technologies/index.html` |
| `tape-q-and-a/what-risks-can-arise-from-exposed-development-ports-in-a-system-s-monitoring-or-statistics-interface/index.html` |
| `tape-q-and-a/what-security-risks-can-arise-from-vulnerabilities-in-a-storage-management-web-interface-api/index.html` |
| `tape-q-and-a/what-storage-strategies-can-help-modern-content-creators-manage-growing-media-libraries-while-keeping-infrastructure-costs-under-control/index.html` |
| `tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `tape-q-and-a/why-do-enterprise-storage-and-data-infrastructure-vendors-publish-open-source-license-information-for-their-software-and-hardware-platforms/index.html` |
| `tape-q-and-a/why-is-it-important-for-organizations-managing-large-media-libraries-to-carefully-plan-their-long-term-archive-storage-strategy/index.html` |
| `tape-q-and-a/why-should-organizations-update-their-apache-web-server-when-it-is-used-as-a-reverse-proxy-for-media-asset-management-systems-in-a-dmz/index.html` |
| `tape-q-and-a/why-should-organizations-upgrade-management-applications-that-use-older-versions-of-the-log4j-library-in-hyperconverged-infrastructure-environments/index.html` |
| `zh/about/index.html` |
| `zh/backup-calculator/index.html` |
| `zh/backup-software-finder/index.html` |
| `zh/best-tape-backup-software/index.html` |
| `zh/blog/500-dreams-and-magnetic-tape-fantasies-the-addictive-illusion-of-cheap-lto-storage/index.html` |
| `zh/blog/6-000-for-a-paperweight-when-enterprise-grade-storage-quietly-fails-you/index.html` |
| `zh/blog/air-gap-backup-physical-tape-vs-cloud/index.html` |
| `zh/blog/backup-strategy-gets-serious-when-your-archive-outgrows-disks/index.html` |
| `zh/blog/best-value-per-terabyte-tape-backup-us/index.html` |
| `zh/blog/buying-a-few-cheap-lto-tapes-is-how-the-rabbit-hole-starts/index.html` |
| `zh/blog/fujifilm-lto-tape-production-increase/index.html` |
| `zh/blog/i-built-it-because-nothing-else-worked-the-raw-messy-reality-of-reinventing-tape-backup-software/index.html` |
| `zh/blog/i-replaced-hard-drives-with-tape-and-accidentally-signed-up-for-a-lifetime-of-noise-bugs-and-obs/index.html` |
| `zh/blog/index.html` |
| `zh/blog/lto-10-price-compatibility-buyers-guide/index.html` |
| `zh/blog/lto-roadmap-365tb-tape-cartridge-capacity/index.html` |
| `zh/blog/lto-tape-backup-costs-workflow-reality/index.html` |
| `zh/blog/mlogic-vault-lto-thunderbolt-5-desktop-tape-drive/index.html` |
| `zh/blog/offsite-tape-backups-still-beat-most-good-enough-plans/index.html` |
| `zh/blog/one-bad-archive-and-it-s-gone-forever-the-brutal-trade-off-nobody-warns-you-about-in-tape-storag/index.html` |
| `zh/blog/scriptable-linux-tape-backups-still-have-a-process-problem/index.html` |
| `zh/blog/tape-backup-5-year-total-cost-of-ownership/index.html` |
| `zh/blog/tape-backup-encryption-security-compared/index.html` |
| `zh/blog/tape-backup-energy-use-and-operating-cost/index.html` |
| `zh/blog/tape-backup-software-integration-tradeoffs/index.html` |
| `zh/blog/tape-backup-solutions/index.html` |
| `zh/blog/tape-is-dead-right-then-why-are-people-quietly-building-backup-systems-around-it-again/index.html` |
| `zh/blog/the-best-lto-backup-software-is-usually-the-one-youll-actually-test/index.html` |
| `zh/blog/the-day-my-tape-drive-went-rogue-inside-the-frustrating-reality-of-lto-6-failures/index.html` |
| `zh/blog/the-home-lto-setup-gets-real-when-you-stop-treating-it-like-a-toy/index.html` |
| `zh/blog/used-lto-libraries-are-chaos-and-thats-why-people-love-them/index.html` |
| `zh/blog/which-lto-drive-should-you-buy-without-regretting-it-later/index.html` |
| `zh/blog/your-used-lto-8-drive-isnt-broken-until-the-sas-path-stops-lying/index.html` |
| `zh/comparisons/index.html` |
| `zh/comparisons/lto-vs-object-storage/index.html` |
| `zh/comparisons/tape-vs-cloud-5-year-cost/index.html` |
| `zh/contact/index.html` |
| `zh/index.html` |
| `zh/lto-storage/index.html` |
| `zh/lto-tape-brand/index.html` |
| `zh/lto-tape-capacity/index.html` |
| `zh/lto-tape-library/index.html` |
| `zh/lto-tape-news/index.html` |
| `zh/lto-tape-price-trend/aug-2026/index.html` |
| `zh/lto-tape-price-trend/history/index.html` |
| `zh/lto-tape-price-trend/index.html` |
| `zh/lto-tape-price-trend/jan-2026/index.html` |
| `zh/lto-tape-price-trend/lto10-price/index.html` |
| `zh/lto-tape-price-trend/lto6-price/index.html` |
| `zh/lto-tape-price-trend/lto7-price/index.html` |
| `zh/lto-tape-price-trend/lto8-price/index.html` |
| `zh/lto-tape-price-trend/lto9-price/index.html` |
| `zh/lto-tape-price-trend/mar-2026/index.html` |
| `zh/lto-tape-price-trend/nov-dec-2025/index.html` |
| `zh/lto-tape-price-trend/oct-2026/index.html` |
| `zh/lto-tape-price-trend/sep-2026/index.html` |
| `zh/lto-tape-price-trend/sep-oct-2025/index.html` |
| `zh/lto-tape/index.html` |
| `zh/resources/cheap-lto-tapes/index.html` |
| `zh/resources/how-to-back-up-to-tape/index.html` |
| `zh/resources/how-to-store-lto-tapes/index.html` |
| `zh/resources/index.html` |
| `zh/resources/ltfs/index.html` |
| `zh/resources/lto-cleaning-tapes-and-labels/index.html` |
| `zh/resources/lto-tape-data-recovery/index.html` |
| `zh/resources/lto-tape-migration/index.html` |
| `zh/resources/owc-lto-tape-drives/index.html` |
| `zh/resources/tape-backup-software/catalogicdpx/index.html` |
| `zh/resources/tape-storage-market/index.html` |
| `zh/tape-q-and-a/index.html` |
| `zh/tape-q-and-a/mainframe-open-systems-archive/index.html` |
| `zh/tape-q-and-a/multi-tier-data-protection-strategy/index.html` |
| `zh/tape-q-and-a/what-are-the-recommended-packaging-practices-for-shipping-enterprise-tape-cartridges-safely-for-return-or-transport/index.html` |
| `zh/tape-q-and-a/what-warranty-coverage-is-typically-offered-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage/index.html` |
| `zh/tape-q-and-a/what-warranty-protections-are-commonly-provided-for-enterprise-tape-media-cartridges-used-in-backup-and-archival-storage-systems/index.html` |
| `zh/why-tape/index.html` |
| `zh/why-tape/lto-tape-drive/index.html` |
| `zh/why-tape/lto-tape-lifespan/index.html` |
| `zh/why-tape/lto-vs-hdd/index.html` |

</details>
