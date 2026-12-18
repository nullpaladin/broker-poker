# Potential new brokers, categorized (2026-12-17)

All 601 lines of `potential_new_brokers.txt`, each in exactly one list.

| # | List | Count |
|---|---|---|
| 1 | Very unlikely to be a data broker (high confidence in URL) | 14 |
| 2 | Uncertain if data broker (any confidence in URL) | 45 |
| 3 | Not a US company (high confidence in URL) | 175 |
| 4 | Highly likely data broker (high confidence in URL and in being a broker) | 332 |
| 5 | Not yet tested | 0 |
| 6 | Already in broker poker (web form or email, high confidence in URL) | 35 |

## How to read this

- In scope: any site that sells or shares personal data (name, location, email, phone and so on), including ancestry and similar sites. "Data broker" below means this wider sense. Sharing for targeted advertising by a large consumer platform counts; website-cookie sharing by an ordinary business site does not on its own.
- Also checked against your research sheet (`MCDPA_Research_1.pdf`). The "Your sheet" column matches by company name, or by domain where no name matches. `red` marks rows you found unlikely to be data brokers in your own testing. No rows were added from the sheet.
- Validated against `brokers.json` from github.com/gary23w/f-ck_data_brokers (downloaded 2026-12-17). The "Validation" column shows the state registries its matching entry comes from; `no match` means the line rests on the first pass only.
- A state-registry entry (the company filed itself as a data broker) moved a line to list 4, unless it is non-US (3) or already in broker poker (6).
- Evidence: each candidate homepage was fetched; web search was used for names the fetch did not settle. Lines settled by the fetch were not also searched.
- "High confidence" does not mean legally verified. Many entries rest on a homepage title and description. Opt-out catalog sites (mainly offlist.me) are third-party sources.
- When more than one list fits, the order is 6, then 3, then 1 / 2 / 4. A non-US broker is in list 3.
- List 6 includes companies covered only through a parent or sister company in broker poker (see note). Confirm the parent request covers them.
- List 2 notes give URL confidence as (high), (medium) or (low). `?` means no URL was found.

## 1. Very unlikely to be a data broker (high confidence in URL) (14)

| Line | Name | URL | Validation | Your sheet | Note |
|---|---|---|---|---|---|
| 143 | Cyndx | cyndx.com | no match | same site | winding down |
| 159 | Dataverify | dataverify.com | no match | same site | mortgage fraud/workflow software |
| 260 | Harmonresearch | harmonresearch.com | no match | same site | market research fieldwork |
| 285 | Innovairre | innovairre.com | no match | same site | policy read: does not sell personal information; shares only with service providers |
| 349 | Luce Research | luceresearch.com | no match | same site | market research |
| 363 | Milestone Systems | milestonesys.com | no match | same site | video management software |
| 445 | Public Opinion Research | publicopinionresearch.net | no match | listed, other URL | policy read: does not sell; shares only with service providers |
| 479 | S2smarketing | s2smarketing.com | no match | same site | seminar marketing services |
| 481 | Saifr | saifr.ai | no match | same site | compliance software |
| 483 | Scanbuy, Inc. | kezzler.com | no match | listed, other URL | QR code platform |
| 543 | Trexin | trexin.com | no match | same site | AI consultancy |
| 544 | True Opulence Corporation | trueopulence.com | no match | same site | policy read: does not sell; shares only with service providers |
| 565 | vanguard ai llc | electhq.net | TX | red | red on your sheet (your testing); campaign software. It did register as a data broker in TX |
| 577 | Vote Shield | voteshield.us | no match | light red | voter-roll integrity nonprofit; light red on your sheet |

## 2. Uncertain if data broker (any confidence in URL) (45)

| Line | Name | URL | Validation | Your sheet | Note |
|---|---|---|---|---|---|
| 28 | alumni us | alumnius.net | listed, no registry | not found | alumni directory; owner location unknown (low); policy read: says information can often be shared with third parties |
| 60 | Avenue Code (UOL) | avenuecode.com | no match | same site | IT consultancy; US and Brazil, owner UOL (high url); policy read (parent UOL): shares only with consent or as law requires |
| 86 | Brian Lacy | brianlacy.com | no match | same site | URL from your sheet; fundraising consultancy with data services (high); policy read: shares with business partners, no sale statement |
| 88 | BrightCheck Inc. | brightcheck.com | no match | same site | identity/background checks; site did not load (medium); policy not read: did not load |
| 106 | Centeda | centeda.com | no match | same site | domain seized by court order (Atlas v. Radaris); nothing to opt out of; no policy to read: domain shows only a seizure notice |
| 112 | Clear Insights | clearinsightsgroup.com | no match | same site | URL from your sheet, which notes telephone surveys (high); policy not read: no policy found on the site |
| 126 | Connect And Sell | connectandsell.com | no match | same site | sales dialer that handles prospect phone numbers; privacy policy not read (medium); policy not read: no policy found on the site |
| 128 | Connext Digital, LLC | connextdigital.com | no match | same site | California-registered broker; domain unconfirmed (medium); policy not read: did not load |
| 142 | Cyber Check | cybercheck.ai | no match | same site | URL from your sheet; cyber intelligence vendor (medium); policy read in an earlier pass: no sale statement; site refused this time |
| 147 | data locator group ltd (consumer lifestyles surveyscouk) | surveys.co.uk | listed, no registry | not found | list gives surveys.co.uk, which did not load (low); policy not read: did not load |
| 163 | Ddotslab | ddotslab.com | no match | same site | unclear product (low); policy not read: site refused the request |
| 196 | Emailtracer | emailtracer.com | no match | same site | URL from your sheet; did not load (low); policy not read: did not load |
| 199 | Enertex | enertexmarketing.com | no match | same site | URL from your sheet; site says unavailable (medium); policy not read: no policy found on the site |
| 245 | Geospy | geospy.ai | no match | same site | photo geolocation (high url); policy read: some disclosures may count as a sale; says no sale under Nevada law |
| 251 | Governmentregistry | governmentregistry.org | no match | same site | URL from your sheet; did not load (low); policy not read: did not load |
| 252 | Govregistry | govregistry.us | no match | same site | redirects away; no clear site (low); policy not read: did not load |
| 258 | gutenberg ag (adressenli) | adressenli.ch | no match | not found | gutenberg.ch is a personal site; this domain is inferred (medium); policy not read: did not load |
| 266 | Homemetry | homemetry.com | no match | same site | property/resident lookup; did not load (medium); policy not read: did not load |
| 268 | Hudwayglass | hudwayglass.com | no match | same site | URL from your sheet; domain transferred by court order to Atlas Data Privacy (medium); no policy to read: domain shows only a seizure notice |
| 272 | Identitypi | identitypi.com | no match | same site | empty page (low); policy not read: no policy found on the site |
| 278 | Infinite Knot Inc. | contacts411.com | no match | same site | URL from your sheet; did not load (low); policy not read: did not load |
| 289 | Instantbackgroundreport | instantbackgroundreport.com | no match | same site | people search; site did not load (medium); policy not read: did not load |
| 294 | IPQS (IP Quality Score) | ipqualityscore.com | no match | same site | scores emails, phones and IPs; says it does not sell or share that processed data, but has a Do Not Sell or Share link; policy read: only its own website tracking may count as sale or share |
| 307 | Keono | keono.com | no match | same site | empty page (low); policy not read: no policy found on the site |
| 325 | Leads Online | leadsonline.com | no match | same site | law-enforcement data (high url); policy read: says it does not sell or share |
| 330 | licensedata | californialicensing.org | listed, no registry | not found | empty page (low); policy read: covers visitors only; site publishes licensee records from public sources |
| 332 | Limeleads | limeleads.com | no match | same site | B2B lead lists; site not configured (medium); policy not read: no policy found on the site |
| 380 | National Public Data | nationalpublicdata.com | no match | same site | breached and shut down in 2024; current owner unknown; policy not read: site refused the request |
| 384 | netunim llc dba datashark | countshark.net | TX | not found | Texas filing gives countshark.net, which did not load; country unclear (low); policy not read: did not load |
| 390 | Newfrontierdata | newfrontierdata.com | no match | same site | cannabis market data (high url); policy read: no sharing beyond service providers stated, but reports sale opt-out requests |
| 395 | North American Media LLC | namericanmedia.com | no match | same site | URL from your sheet; direct mail and print ad agency (medium); policy is a stub with no sharing terms |
| 422 | people trace uk ltd | peopletraceuk.com | listed, no registry | not found | list gives peopletraceuk.com, which did not load (low); policy not read: did not load |
| 432 | Polling | polling.net | no match | same site | URL from your sheet; market research and political polling (high); policy read: does not sell; your sheet records that it returned data (from L2) |
| 450 | Pure Insights | pureinsights.com | no match | same site | search consultancy; match doubtful (low); policy read: does not sell; mentions strategic partners |
| 457 | Rainstreet | rain-street.org | no match | same site | URL from your sheet; domain transferred by court order to Atlas Data Privacy (medium); no policy to read: domain shows only a seizure notice |
| 465 | Rehold | rehold.com | no match | same site | domain seized by court order; no policy to read: domain shows only a seizure notice |
| 475 | Rocadvertising | rocadvertising.com | no match | same site | print/ad shop; match doubtful (low); policy not read: site refused the request |
| 516 | Statlistics | statlistics.com | no match | same site | list broker (site did not load; medium); policy not read: did not load |
| 519 | Structure | structure.ac | no match | same site | URL from your sheet; did not load (low); policy not read: did not load |
| 530 | Telefi | telefi.app | no match | same site | URL from your sheet; deployment disabled (low); policy not read: site refused the request |
| 548 | Trustoria | trustoria.com | no match | same site | domain seized by court order; no policy to read: domain shows only a seizure notice |
| 550 | truthviewer | truthviewer.com | listed, no registry | not found | empty page (low); policy not read: no policy found on the site |
| 560 | Usaofficial | usa-official.com | no match | same site | URL from your sheet; did not load (low); policy not read: did not load |
| 571 | VerticalMailer (Time Travel Promotion) | verticalmailer.com | no match | not found | marketing newsletter brand; owner unverified (medium); policy not read: no policy found on the site |
| 593 | XpressDocs | xpressdocs.com | no match | same site | no sale for money; says website tracking may count as sale or share; policy read: website tracking may have sold or shared identifiers and rough location |

## 3. Not a US company (high confidence in URL) (175)

| Line | Name | URL | Validation | Your sheet | Note |
|---|---|---|---|---|---|
| 1 | 1819 miðlar | ja.is | listed, no registry | not found | Icelandic directory (1819.is is the literal "1819" service, so which one is meant is unclear) |
| 12 | addressvitt srl | addressvitt.it | listed, no registry | not found |  |
| 14 | adresskontor gmbh | adresskontor.de | listed, no registry | not found |  |
| 15 | adressleverantören | adressleverantoren.se | listed, no registry | not found |  |
| 16 | adressse | adress.se | listed, no registry | not found | non-US per the registry-based list |
| 20 | affilyads bv (uk freebies) | affilyads.com | listed, no registry | not found |  |
| 24 | aimon srl | aimon.it | listed, no registry | not found |  |
| 25 | AlikeAudience, Inc. | alikeaudience.com | CA, OR, TX | same site | HQ outside US |
| 31 | amazinghiring inc | amazinghiring.com | listed, no registry | not found | non-US recruiting data |
| 44 | arnold demmerer & partner gmbh | arnold-demmerer.de | listed, no registry | not found |  |
| 46 | assertiva tecnologia da informacao ltda | assertiva.com.br | listed, no registry | not found |  |
| 48 | assurland | assurland.com | listed, no registry | not found |  |
| 54 | Audiencerate | audiencerate.com | no match | same site | your sheet notes: processor only |
| 55 | aura media group limited (youroffers) | youroffers.co.uk | listed, no registry | not found |  |
| 59 | avanci | avanci.fr | listed, no registry | not found | non-US per the registry-based list |
| 61 | az direct ag | az-direct.ch | listed, no registry | not found |  |
| 62 | az direct Österreich gmbh | az-direct.at | listed, no registry | not found |  |
| 63 | B.I Science (2009) Ltd | biscience.com | CA | same site | Israeli web-data firm |
| 64 | b2b-datenbankde | b2b-datenbank.de | listed, no registry | not found |  |
| 74 | bedirect gmbh & co kg | bedirect-online.de | listed, no registry | not found |  |
| 76 | beleader | beleader.com | listed, no registry | not found |  |
| 77 | bigdatacorp | bigdatacorp.com.br | listed, no registry | not found |  |
| 79 | Bizprospex | bizprospex.com | no match | same site | B2B data, India |
| 82 | blue volt marketing ltd (uk best offers) | ukbestoffers.co.uk | listed, no registry | not found |  |
| 85 | bpost sa | bpost.be | listed, no registry | not found |  |
| 95 | byndle | byndle.no | listed, no registry | not found | non-US per the registry-based list |
| 96 | caci limited | caci.co.uk | listed, no registry | not found | UK entry ("caci limited"); US CACI is a separate defense firm |
| 97 | callapp software ltd | callapp.com | listed, no registry | not found |  |
| 99 | canada pages | canadapages.com | listed, no registry | not found | Canadian business and people directory; policy says listing information is not sold |
| 100 | capaneo gmbh | capaneo.de | listed, no registry | not found |  |
| 101 | capency (rekkolt dqe) | rekkolt.com | listed, no registry | not found | non-US per the registry-based list |
| 102 | Captify Technologies | captifytechnologies.com | CA | same site | UK adtech |
| 108 | choose leads limited | chooseleads.co.uk | listed, no registry | not found |  |
| 110 | clean energy consulting | offertegratis.com | listed, no registry | not found | non-US per the registry-based list |
| 111 | cleanlist (interact direct inc) | cleanlist.ca | listed, no registry | not found | Canada |
| 113 | clever big data | cleverbigdata.com | listed, no registry | not found |  |
| 115 | cloduraai | clodura.ai | listed, no registry | not found | non-US per the registry-based list |
| 118 | Cognism, Inc. | cognism.com | CA, OR, TX | same site |  |
| 122 | companydatacom consumer data bv | companydata.com | no match | not found |  |
| 123 | companyinfo | companyinfo.nl | listed, no registry | not found |  |
| 132 | contatus | contatus.net.br | listed, no registry | not found | non-US per the registry-based list |
| 133 | corpdata ltd | corpdata.co.uk | listed, no registry | not found |  |
| 136 | Credit Info | creditinfo.com | no match | same site | Iceland |
| 137 | creditsafe (uk trace) | creditsafe.com | listed, no registry | not found |  |
| 140 | Criteo? | criteo.com | CA, TX | listed, other URL | France |
| 145 | data bubble consultancy limited | databubble.co.uk | listed, no registry | not found |  |
| 146 | data hq limited | datahq.co.uk | listed, no registry | not found |  |
| 148 | data mailing (unidata serviços processamento de dados ltda) | datamailing.com.br | listed, no registry | not found | non-US per the registry-based list |
| 150 | data od ltd (data on demand) | dataondemand.co.uk | listed, no registry | not found |  |
| 152 | datacentric (accumin intelligence slu) | datacentric.es | listed, no registry | not found |  |
| 154 | datagma | datagma.com | listed, no registry | not found | French B2B contact data |
| 162 | dbs datamarketing ltd | dbsdata.co.uk | listed, no registry | not found |  |
| 165 | dealfront finland oy | leadfeeder.com | CA, TX | not found |  |
| 166 | dealfront group gmbh | leadfeeder.com | CA, TX | not found |  |
| 168 | deimos signals pte ltd | deimos-signals.com | TX | not found | non-US per the registry-based list |
| 170 | deutsche post direkt gmbh | postdirekt.de | listed, no registry | not found | non-US per the registry-based list |
| 172 | direct100 | direct100.mobi | listed, no registry | not found | Portuguese-language SMS and email databases and lead generation, Spain phone number (policy not found) |
| 173 | directline holdings | dlhsa.co.za | listed, no registry | not found | non-US per the registry-based list |
| 177 | dmsales | dmsales.com | listed, no registry | not found | Poland |
| 179 | dpit gmbh | dp-it.at | listed, no registry | not found | non-US per the registry-based list |
| 186 | edictalys (optinplay) | optinplay.com | listed, no registry | not found |  |
| 187 | ediscom spa | ediscom.it | listed, no registry | not found |  |
| 190 | egentic gmbh | egentic.com | listed, no registry | not found |  |
| 192 | electric marketing ltd | electricmarketing.co.uk | no match | not found |  |
| 193 | elenchi telefonici srl | indirizzi.it | no match | not found | non-US per the registry-based list |
| 195 | Emailmovers | emailmovers.com | listed, no registry | same site |  |
| 198 | empresaqui tecnologia da informacao ltda | empresaqui.com.br | no match | not found |  |
| 202 | Epieos | epieos.com | no match | light red | France; light red on your sheet |
| 205 | Equativ | equativ.com | no match | same site | France |
| 207 | esb connect limited (opt-me-in) | esbconnect.com | listed, no registry | not found |  |
| 212 | fabian wolf – data services | adressbar.de | listed, no registry | not found |  |
| 221 | Fifty Technology Limited | fifty.io | CA | same site |  |
| 223 | firmable inc | firmable.com | OR, TX | not found | Australia |
| 224 | firmen-radar ug (haftungsbeschränkt) | firmen-radar.de | listed, no registry | not found |  |
| 225 | first locate uk limited (tracegenie) | tracegenie.com | listed, no registry | not found |  |
| 227 | Fivecast | fivecast.com | no match | same site | Australia |
| 230 | fonecta | fonecta.fi | listed, no registry | not found |  |
| 233 | foryou srl | foryouweb.it | no match | not found | non-US per the registry-based list |
| 239 | fullenrich corp | fullenrich.com | OR, TX | not found | French |
| 242 | GB Group PLC | gbgplc.com | listed, no registry | listed, other URL |  |
| 243 | geno media circle gmbh | geno-media-circle.de | listed, no registry | not found |  |
| 244 | geomatic a/s | geomatic.dk | listed, no registry | not found |  |
| 248 | global group tda germany gmbh | global-group.de | listed, no registry | not found | non-US per the registry-based list |
| 259 | habitatpresto | habitatpresto.com | listed, no registry | not found |  |
| 271 | idaia (easyfichiers cartegie) | easyfichiers.com | listed, no registry | not found |  |
| 275 | illumin inc | illumin.com | CA | not found | Canada |
| 276 | Index Exchange | indexexchange.com | CA, TX | same site | Canada |
| 282 | informa d&b sau | informa.es | listed, no registry | not found |  |
| 284 | Inmobi | inmobi.com | no match | same site | India-founded ad network |
| 293 | iper direkte as | iper.no | listed, no registry | not found |  |
| 295 | isoskele | isoskele.fr | listed, no registry | not found | non-US per the registry-based list |
| 296 | itl | itl.fr | listed, no registry | not found | non-US per the registry-based list |
| 302 | justdial | justdial.com | listed, no registry | not found |  |
| 303 | já hf | ja.is | listed, no registry | not found |  |
| 305 | kaspr | kaspr.io | listed, no registry | not found | French |
| 315 | kompass international sasu | kompass.com | listed, no registry | not found |  |
| 318 | künzlerbachmann directmarketing ag | kbdirect.ch | listed, no registry | not found | non-US per the registry-based list |
| 319 | la poste | laposte.fr | listed, no registry | not found |  |
| 322 | lead lists (jbcc enterprises pty ltd) | leadlists.com.au | listed, no registry | not found |  |
| 324 | leadit online nordic ab | leadit.se | listed, no registry | not found |  |
| 326 | leadsblue (leadsbluecom) | leadsblue.com | listed, no registry | not found | non-US list seller (location medium confidence) |
| 328 | legendmarketing gmbh | legendmarketing.ch | listed, no registry | not found | non-US per the registry-based list |
| 329 | lempire sas | lemlist.com | CA, TX | not found |  |
| 335 | list factory pty ltd | listfactory.com.au | listed, no registry | not found |  |
| 336 | list sa | listsa.co.za | listed, no registry | not found | non-US per the registry-based list |
| 341 | lloyd james media ltd (resident) | lloydjames.com | listed, no registry | not found | non-US per the registry-based list |
| 342 | loblaw and pc optimum | loblaw.ca | listed, no registry | not found |  |
| 351 | market espace | marketespace.fr | listed, no registry | not found |  |
| 353 | marketing lists limited | marketinglists.co.uk | listed, no registry | not found |  |
| 354 | marketing punch ltd (offerx active you) | offerx.co.uk | listed, no registry | not found |  |
| 356 | marknadsinformation analys mia ab | marknadsinformation.se | listed, no registry | not found |  |
| 357 | mdeg limited | mdeg.co.uk | listed, no registry | not found |  |
| 358 | media gvp ltd | thetopwinners.eu | listed, no registry | not found | non-US per the registry-based list |
| 359 | media information systems deutschland gmbh | mediainformationsystems.de | listed, no registry | not found | non-US per the registry-based list |
| 361 | mediaposte | mediaposte.fr | listed, no registry | not found |  |
| 365 | mkd groupe | mkdgroupe.com | listed, no registry | not found | non-US per the registry-based list |
| 369 | ModFx Labs Pvt Ltd | modfxlabs.com | CA | same site | India (Pvt Ltd) |
| 371 | moneyhouse (neue zürcher zeitung ag) | moneyhouse.ch | listed, no registry | not found |  |
| 372 | monocl ab | monocl.com | CA | not found | Swedish AB |
| 375 | mv group (profilia) | mv-group.fr | listed, no registry | not found | non-US per the registry-based list |
| 377 | myoffers 2019 limited | myoffers.co.uk | listed, no registry | not found |  |
| 391 | nfo software development ltd (meapp) | me.app | listed, no registry | not found |  |
| 393 | nordic data resources as | nordicdataresources.com | CA | not found |  |
| 401 | ocean global inc | ocean.io | CA | not found | registered in CA; Ocean.io is Danish |
| 402 | ogury ltd | ogury.com | CA | not found |  |
| 405 | omnis data limited | omnisdata.co.uk | listed, no registry | not found |  |
| 406 | OnAudience LTD | onaudience.com | CA | same site | Poland |
| 407 | oneline ag (win4win) | win4win.ch | listed, no registry | not found |  |
| 408 | onfocus sas | adagio.io | CA | not found | French |
| 409 | Online Advertising Network sp. z o.o. | oan.pl | CA | same site |  |
| 414 | optable technologies us inc | optable.co | CA, OR, TX | not found | Canada |
| 415 | optimal kommunikation | optimalkommunikation.se | listed, no registry | not found | non-US per the registry-based list |
| 417 | panadress marketing intelligence gmbh | panadress.de | listed, no registry | not found |  |
| 418 | panorama firm (wenet) | panoramafirm.pl | listed, no registry | not found |  |
| 419 | peanuts saas studio sas | findymail.com | CA | not found | non-US per the registry-based list |
| 430 | pmdsc ltd | pmdsc.co.uk | listed, no registry | not found | non-US per the registry-based list |
| 434 | portalen gruppen as (markedsdata) | markedsdata.no | listed, no registry | not found |  |
| 437 | prisma media | prismamedia.com | listed, no registry | not found |  |
| 444 | prospectbase uk limited | prospectbase.com | CA | not found | UK entry (prospectbase.com is what loaded) |
| 451 | quadress gmbh | quadress.de | listed, no registry | not found |  |
| 458 | ramper desenvolvimento de software ltda | ramper.com.br | listed, no registry | not found |  |
| 459 | rb information services | rbinformationservices.de | listed, no registry | not found | non-US per the registry-based list |
| 470 | reverse australia | reverseaustralia.com | listed, no registry | not found |  |
| 471 | reverse canada | reversecanada.com | listed, no registry | not found |  |
| 472 | reworld media (unify group) | reworldmediaconnect.com | no match | not found |  |
| 480 | sagacity solutions limited (my data choices) | sagacitysolutions.co.uk | listed, no registry | not found |  |
| 482 | saz services ag | saz.com | listed, no registry | not found |  |
| 484 | Scileads | scileads.com | CA | same site | non-US per the registry-based list |
| 485 | scott's directories (macrae's) | scottsdirectories.com | listed, no registry | not found |  |
| 488 | seawave media ltd | seawavemedia.com | listed, no registry | not found | non-US (medium) |
| 489 | selectabase limited | selectabase.co.uk | listed, no registry | not found |  |
| 490 | selekt markedsdata as | selekt.no | listed, no registry | not found |  |
| 495 | serasa | serasa.com.br | listed, no registry | not found |  |
| 501 | Similarweb Ltd. | similarweb.com | CA, TX | same site | Israel |
| 502 | simunix limited (ukphonebookcom) | ukphonebook.com | listed, no registry | not found |  |
| 503 | smrtr | smrtr.com.au | listed, no registry | not found | non-US per the registry-based list |
| 506 | soluciones nodo norte sl | comprarbasesdedatos.com | no match | not found | non-US per the registry-based list |
| 525 | swisscom directories ag (localsearch) | localsearch.ch | listed, no registry | not found |  |
| 526 | tagadamedia | tagadamedia.com | listed, no registry | not found |  |
| 529 | teikoku databank (tdb) | tdb.co.jp | listed, no registry | not found |  |
| 533 | the linea 1 mkt sl | tl1mkt.com | CA | not found | non-US per the registry-based list |
| 535 | the wave | thewave.digital | listed, no registry | not found | Belgian database of 4.7M consumer profiles (policy not found) |
| 536 | Themediagrid | criteo.com | CA, TX | light red | The MediaGrid is Criteo's Commerce Grid; light red on your sheet |
| 545 | truecaller india | truecaller.com | listed, no registry | not found | India/Sweden |
| 546 | Trulioo | trulioo.com | no match | same site | Canada |
| 551 | trésor du patrimoine | tresordupatrimoine.fr | listed, no registry | not found | non-US per the registry-based list |
| 552 | twentyci data ltd | twentyci.co.uk | listed, no registry | not found |  |
| 554 | unleadmited srl | vinciadesso.com | no match | not found | non-US per the registry-based list |
| 564 | vainuio software oy | vainu.com | listed, no registry | not found |  |
| 583 | webrivage (bonjour data) | webrivage.com | listed, no registry | not found |  |
| 585 | weendeal | weendeal.com | listed, no registry | not found | non-US per the registry-based list |
| 594 | Yasni | yasni.com | listed, no registry | same site | German-origin people search |
| 596 | zecible (note bleue sas) | zecible.fr | listed, no registry | not found |  |
| 598 | zeil limited | zeil.com | TX | not found | New Zealand |
| 601 | Österreichische post ag | post.at | listed, no registry | not found |  |

## 4. Highly likely data broker (high confidence in URL and in being a broker) (332)

| Line | Name | URL | Validation | Your sheet | Note |
|---|---|---|---|---|---|
| 2 | 365datasolutions llc | 365datasolutions.com | TX | not found | self-registered as data broker (TX) |
| 3 | 4Eyes.ai, Inc. | delivr.ai | no match | listed, other URL | your sheet gives 4-eyes.ai, which redirects to Delivr.ai: person-level identity and intent data |
| 5 | Acquireup | acquireup.com | no match | same site | seminar marketing to targeted consumers |
| 6 | acremaps llc | acres.com | OR | not found | self-registered as data broker (OR) |
| 7 | Acronymix LLC | acronymix.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 8 | activimpact llc | activimpact.ai | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 9 | addapptation inc | propensity.com | CA | not found | self-registered as data broker (CA) |
| 11 | address scoop | addressscoop.com | listed, no registry | not found |  |
| 13 | adprime media llc | adprime.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 17 | adswapper inc | toptopleads.com | CA | not found | self-registered as data broker (CA) |
| 18 | adswizz inc | adswizz.com | CA | not found | self-registered as data broker (CA) |
| 19 | advertise4sales inc | 4legalleads.com | OR | not found | self-registered as data broker (OR) |
| 21 | aged solar leads | agedsolarleads.com | listed, no registry | not found | sells consumer leads |
| 22 | aggknowledge inc | aggknowledge.ai | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 23 | agile education marketing | agile-ed.com | CA, OR | not found | self-registered as data broker (CA, OR) |
| 26 | All Good Media, LLC | attribits.com | OR | same site | self-registered as data broker (OR) |
| 27 | alpine digital group inc | selectyourinsurance.com | CA | not found | self-registered as data broker (CA) |
| 29 | aluum llc d/b/a gateway data | gatewaydata.io | TX | not found | self-registered as data broker (TX) |
| 30 | Always On Data | alwaysondata.com | TX | same site | self-registered as data broker (TX) |
| 32 | Amazon Ads | advertising.amazon.com | no match | same site | Amazon privacy notice read: not in the business of selling, but shares advertising IDs with ad companies |
| 33 | american treasury tax solutions inc | americantreasurytaxsolutions.com | TX | not found | self-registered as data broker (TX) |
| 34 | Americaphonebook | americaphonebook.com | no match | same site | people directory; in scope (site blocked the fetch) |
| 35 | amerilist inc | amerilist.com | TX | not found | self-registered as data broker (TX) |
| 36 | analyze corporation | analyzecorp.com | TX | not found | self-registered as data broker (TX) |
| 37 | Ancestry | ancestry.com | no match | same site | ancestry and genealogy sites are in scope; policy: no sale for money, shares some data for targeted ads |
| 38 | aniline inc | salesassistiq.ai | CA | not found | self-registered as data broker (CA) |
| 39 | Anne Lewis Strategies, LLC | missionwired.com | CA | same site | self-registered as data broker (CA) |
| 40 | Anomalysix | anomalysix.com | no match | same site |  |
| 41 | Applovin | applovin.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 42 | Archetype Data | archetype-data.com | no match | same site | URL from your sheet; site sells data |
| 43 | Arity | arity.com | no match | same site | sells driving-behavior data |
| 45 | arrest | arre.st | listed, no registry | not found |  |
| 47 | asset international inc | issmarketintelligence.com | CA | not found | self-registered as data broker (CA) |
| 49 | atmospherik inc | atmospherik.ai | TX | not found | self-registered as data broker (TX) |
| 50 | Atriks | atriks.com | no match | same site | data card list company with a Do Not Sell link; its posted policy is unedited website boilerplate |
| 51 | Attomdata | attomdata.com | OR, TX | same site | self-registered as data broker (OR, TX) |
| 52 | attribits | attribits.com | CA | same site | self-registered as data broker (CA) |
| 53 | AudiencePoint Inc. | audiencepoint.com | no match | same site | pools engagement data on 700M+ email addresses (company claim seen in search; a CA registration mentioned there is unverified) |
| 58 | AutoWeb, Inc. | autoweb.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 65 | Backgroundchecks | backgroundchecks.com | no match | same site |  |
| 66 | Backgroundsonline | backgroundsonline.com | no match | same site |  |
| 67 | baron app inc | cameo.com | CA | not found | self-registered as data broker (CA) |
| 68 | batchdata (entree llc) | batchdata.io | listed, no registry | not found |  |
| 69 | bayparcelscom | bayparcels.com | listed, no registry | not found | Massachusetts property owner directory; publishes personal data |
| 70 | Bcint | bcint.com | no match | same site |  |
| 71 | BDEX, LLC | bdex.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 72 | beacon territory group llc | beaconterritory.com | TX | not found | self-registered as data broker (TX) |
| 73 | becausal inc | becausal.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 75 | Beeswax | beeswax.com | CA | same site | self-registered as data broker (CA) |
| 78 | Biointelli corporation | biointelli.com | CA | same site | self-registered as data broker (CA) |
| 80 | Blockshopper | blockshopper.com | no match | same site |  |
| 81 | blue data llc | bluedatalead.com | TX | not found | self-registered as data broker (TX) |
| 83 | blueprint audiences | blueprintaudiences.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 84 | bmg services llc | bulldogmediagroup.com | CA | not found | self-registered as data broker (CA) |
| 89 | brightquery inc | brightquery.com | CA | not found | self-registered as data broker (CA) |
| 90 | Buildertrend Solutions, Inc. | buildertrend.com | CA, OR | same site | self-registered as data broker (CA, OR) |
| 91 | bumble | bumble.com | listed, no registry | not found | policy says it sold or shared ad ID and estimated location in the past 12 months |
| 92 | businessentitysearchcom llc | businessregistry.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 93 | buyersroad inc | experience.com | CA | not found | self-registered as data broker (CA) |
| 94 | BV Insights LLC | big-village.com | CA | same site | self-registered as data broker (CA) |
| 98 | callersmart | callersmart.com | listed, no registry | not found |  |
| 103 | captiv8 inc | captiv8.io | CA | not found | self-registered as data broker (CA) |
| 104 | catchlight insights llc | catchlight.ai | TX | not found | self-registered as data broker (TX) |
| 105 | cb information services inc | cbinsights.com | CA | not found | self-registered as data broker (CA) |
| 109 | CITYDATA Inc. | citydata.ai | CA | same site | self-registered as data broker (CA) |
| 114 | Clientconnect | clientconnect.ai | no match | same site | sells arrestee leads to law firms |
| 116 | Clustrmaps | clustrmaps.com | no match | light red | light red on your sheet |
| 117 | coast technology llc | coasttechnology.com | CA | not found | self-registered as data broker (CA) |
| 119 | colorado resident directory | coloradoresidentdirectory.com | listed, no registry | not found |  |
| 120 | commerce signals inc | commercesignals.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 121 | common room inc | commonroom.io | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 125 | connatix native exchange inc | jwx.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 127 | connection holdings | connectionholdings.com | CA | not found | self-registered as data broker (CA) |
| 129 | consumer canvas llc | consumercanvas.net | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 130 | Consumerbase, LLC | exactdata.com | CA | same site | self-registered as data broker (CA) |
| 131 | ContactOut | contactout.com | CA | same site | self-registered as data broker (CA) |
| 134 | courtreccom | courtrec.com | listed, no registry | not found |  |
| 135 | cox automotive inc | coxautoinc.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 138 | criminalregistryorg | criminalregistry.org | listed, no registry | not found |  |
| 139 | Criminalwatchdog | criminalwatchdog.com | no match | same site |  |
| 141 | customer asset consulting group inc | trustsuperset.com | OR | not found | self-registered as data broker (OR); only a privacy portal is listed, company site unknown |
| 144 | dallas computer services inc | dcsinfosys.com | TX | not found | self-registered as data broker (TX) |
| 149 | data mixx limited (dml connect) | dmlconnect.com | listed, no registry | not found |  |
| 151 | data to win llc | datatowin.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 153 | datadesk inc | datadesk.io | CA | not found | self-registered as data broker (CA) |
| 156 | dataman group inc | datamangroup.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 157 | datarate llc | datarate.ai | OR, TX | not found | self-registered as data broker (OR, TX) |
| 158 | Dataskip | dataskip.io | no match | same site |  |
| 160 | Date Detective Inc | date-detective.app | CA, OR | same site | self-registered as data broker (CA, OR); filed URL did not load |
| 161 | db sub llc | partech.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 164 | DealerDirect LLC | forddirect.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 167 | dealmachine operations inc | dealmachine.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 169 | Demandbase, Inc. | demandbase.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 171 | Digital Media Solutions, LLC | digitalmediasolutions.com | CA, OR | same site | self-registered as data broker (CA, OR) |
| 174 | displaylogix llc | display-logix.com | TX | not found | self-registered as data broker (TX) |
| 175 | Dmdatabases | dmdatabases.com | no match | same site |  |
| 176 | dms purchaser llc | digitalmediasolutions.com | TX | same site | self-registered as data broker (TX) |
| 178 | donorbureau llc | donorbureau.com | CA | not found | self-registered as data broker (CA) |
| 181 | draup inc | draup.com | CA | not found | self-registered as data broker (CA) |
| 182 | Dresden Direct, Inc. | dresdendirect.com | CA | same site | self-registered as data broker (CA) |
| 183 | drivers history information sales llc | drivershistory.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 184 | drunk drivers (drunkdriversorg) | drunkdrivers.org | listed, no registry | not found |  |
| 185 | eContext.ai LLC | complementics.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 188 | Edvisors Network, Inc. | edvisors.com | CA, OR | same site | self-registered as data broker (CA, OR) |
| 189 | Effyis, Inc. | socialgist.ai | CA, OR | listed, other URL | self-registered as data broker (CA, OR) |
| 191 | Ekata, Inc. | ekata.com | no match | same site | identity data on names, phones, emails and addresses; owned by Mastercard (page blocked) |
| 194 | elocal usa llc | elocal.com | CA | not found | self-registered as data broker (CA) |
| 197 | emergescom incorporated | emerges.com | OR | not found | self-registered as data broker (OR) |
| 200 | Enigma Technologies, Inc. | enigma.com | CA | same site | self-registered as data broker (CA) |
| 201 | enlyft inc | enlyft.com | CA | not found | self-registered as data broker (CA) |
| 203 | EproDirect LLC | eprodirect.com | TX | same site | self-registered as data broker (TX) |
| 206 | equimine inc | batchleads.io | CA | not found | self-registered as data broker (CA) |
| 208 | evolve commercial development group inc | reqev.com | TX | not found | self-registered as data broker (TX) |
| 209 | exa labs inc | exa.ai | CA, OR | not found | self-registered as data broker (CA, OR) |
| 210 | exact match marketing inc | exactmatch.io | CA | not found | self-registered as data broker (CA) |
| 213 | facteus inc | facteus.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 214 | Familysearch | familysearch.org | no match | same site | genealogy records on people, in scope like Ancestry; nonprofit that says it never sells your data |
| 215 | Famous Birthdays LLC | famousbirthdays.com | CA | same site | self-registered as data broker (CA) |
| 216 | fastbase | fastbase.com | listed, no registry | not found | business contact data; location unverified |
| 217 | feedzai inc | feedzai.com | CA | not found | self-registered as data broker (CA) |
| 218 | Ferret | ferret.ai | no match | same site | background intelligence app |
| 219 | fetch rewards llc | fetch.com | CA | not found | self-registered as data broker (CA) |
| 220 | fi navigator corporation | fi-navigator.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 222 | findmugshots | findmugshots.com | listed, no registry | not found |  |
| 228 | FlashIntel | flashlabs.ai | no match | listed, other URL | FlashIntel contact data (medium-high) |
| 229 | floridaparcelscom | floridaparcels.com | listed, no registry | not found | Florida property owner directory; publishes personal data |
| 231 | FOREWARN, LLC | forewarn.com | TX | same site | self-registered as data broker (TX) |
| 232 | forian holdings llc | forian.com | TX | not found | self-registered as data broker (TX) |
| 234 | four corner media corp | fourcornerhome.com | CA | not found | self-registered as data broker (CA) |
| 235 | FourLeaf LLC | fourleafdata.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 236 | Foursquare Labs, Inc. | foursquare.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 237 | FreePeopleSearch.com, LLC | freepeoplesearch.com | CA | same site | self-registered as data broker (CA) |
| 238 | FreeWheel Media Inc | freewheel.com | CA, TX | same site | self-registered as data broker (CA, TX) |
| 240 | Fusedleads | fusedleads.com | no match | same site | registered broker |
| 241 | gather analytics llc | gatheranalytics.co | OR, TX | not found | self-registered as data broker (OR, TX) |
| 246 | GetEmails LLC | retention.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 247 | gigabite inc | boam.ai | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 250 | Goodboystudios | goodboystudios.com | no match | same site | pet-owner identity graph |
| 253 | graph8 | graph8.com | OR, TX | same site | self-registered as data broker (OR, TX) |
| 254 | GrayHair Software LLC | grayhairsoftware.com | CA, TX | same site | self-registered as data broker (CA, TX) |
| 255 | greenstein property tax llc | atxteaparty.com | TX | not found | self-registered as data broker (TX) |
| 256 | Growbots Inc. | growbots.com | CA | same site | self-registered as data broker (CA) |
| 257 | growthcode llc | growthcode.io | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 261 | health union llc | health-union.com | CA | not found | self-registered as data broker (CA) |
| 262 | Heartbeat.AI Inc | heartbeat.ai | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 263 | hgonline llc | tripwiredata.com | TX | not found | self-registered as data broker (TX) |
| 265 | Home Contractors Review, LLC | fivestarrated.com | CA | same site | self-registered as data broker (CA) |
| 267 | https://quorum.us/ | quorum.us | CA | same site | self-registered as data broker (CA) |
| 269 | huge legal technology company inc | trustandwill.com | CA | not found | self-registered as data broker (CA) |
| 270 | Hunter Web Services, Inc. | hunter.io | CA | same site | self-registered as data broker (CA) |
| 273 | IDG Communications Inc. | foundryco.com | no match | same site | IDG Communications is now Foundry: sells buyer intent data; site has a Do Not Sell link. IDC, red on your sheet, is a different site |
| 274 | idmap inc | idmap.ai | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 277 | Infinian | infinian.com | no match | same site | credit data |
| 279 | Inflection | inflection.com | no match | same site | identity and background data |
| 280 | Infocore | infocore.com | no match | same site |  |
| 281 | Infofree | infofree.com | no match | same site |  |
| 283 | Infortal | infortal.com | no match | same site | policy read: opt-out of sharing with unaffiliated third parties for promotions; says it does not currently sell |
| 286 | innovative data services inc | specialistsmarketingsolutions.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 287 | Innovative Database Solutions, Inc. | idatabasesolutions.com | CA | same site | self-registered as data broker (CA); your sheet notes: processor, no data |
| 288 | insight data solutions llc | idatabasesolutions.com | TX | same site | self-registered as data broker (TX) |
| 290 | institute for police conduct | policeconduct.org | TX | not found | self-registered as data broker (TX) |
| 291 | intermedia ventures llc | californiacourtrecords.us | CA | not found | self-registered as data broker (CA) |
| 299 | jg media inc | communityimpact.com | TX | not found | self-registered as data broker (TX) |
| 300 | jjgarrett holdings llc dba community impact printing | ciprinting.com | TX | not found | self-registered as data broker (TX) |
| 301 | judyrecords | judyrecords.com | listed, no registry | not found |  |
| 304 | Kargo Global LLC | kargo.com | CA | same site | self-registered as data broker (CA) |
| 306 | KB Synergy Inc | kbsynergy.com | CA | same site | self-registered as data broker (CA) |
| 308 | Kind Skiptracing, Inc. | kindskiptracing.com | CA | same site | self-registered as data broker (CA) |
| 310 | Kingmarketinggroup | kingmarketinggroup.com | no match | same site |  |
| 311 | Kiwisearches | kiwisearches.com | no match | same site |  |
| 312 | Knower Tech USA, LLC | knowertech.com | CA, TX | same site | self-registered as data broker (CA, TX) |
| 313 | knowledge works inc | paynetonline.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 314 | Komodo Health, Inc. | komodohealth.com | CA, OR | same site | self-registered as data broker (CA, OR) |
| 316 | kroger | kroger.com | listed, no registry | not found | policy read: shares data across Kroger companies and for interest-based ads |
| 317 | Kycdata | kycdata.com | no match | same site |  |
| 320 | lara agency inc | farmers.com | TX | not found | self-registered as data broker (TX); filing points to farmers.com; filed URL did not load |
| 321 | lead enhance llc | lead-enhance.com | CA | not found | self-registered as data broker (CA) |
| 323 | Leadershipconnect | leadershipconnect.io | no match | same site | government-contact data |
| 327 | Legalleads | thelegalleads.com | no match | listed, other URL | policy says it may sell your personal information to law firms |
| 331 | Life360 | life360.com | no match | same site | press and search results say it licenses precise location to partners; policy text not read (site blocked) |
| 333 | Link2tek | link2tek.com | no match | same site |  |
| 334 | linkedin | linkedin.com | listed, no registry | not found | policy shares hashed IDs and device identifiers with ad providers |
| 337 | Listsinc | lists-inc.com | no match | same site | URL from your sheet; sells healthcare and consumer marketing data |
| 338 | listsonlinecom inc | everleads.com | CA | not found | self-registered as data broker (CA) |
| 339 | Littlebrookmedia | littlebrookmedia.com | no match | same site |  |
| 340 | livewire us inc | livewire.com | OR | not found | self-registered as data broker (OR) |
| 343 | local crime news (united reporting) | localcrimenews.com | listed, no registry | not found |  |
| 344 | Locatefamily | locatefamily.com | no match | same site |  |
| 345 | Locateplus | locateplus.com | no match | same site |  |
| 346 | logictree inc | data247.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 347 | lp brokering llc | lpbrokering.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 348 | Lscmarketinggroup | lscmarketinggroup.com | no match | same site |  |
| 350 | Magnite | magnite.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 352 | marketing architects inc | marketingarchitects.com | CA | not found | self-registered as data broker (CA) |
| 362 | mediazod llc dba leadzod | leadzod.com | TX | same site | self-registered as data broker (TX); your sheet notes: just a processor |
| 364 | Mira | revealmobile.com | no match | listed, other URL | your sheet gives mira.co, which redirects to Reveal Mobile: location-based measurement |
| 366 | mms inc | mmslists.com | CA | not found | self-registered as data broker (CA) |
| 367 | Mobile Technology Corporation | onspotdata.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 368 | mobilefuse llc | mobilefuse.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 373 | mugshotsorg | mugshots.org | listed, no registry | not found |  |
| 374 | mv digital group llc | cinqdi.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 376 | my lead hawk llc | meadleybrothers.com | TX | not found | self-registered as data broker (TX) |
| 378 | nachal inc | getliminal.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 379 | national cellular directory | nationalcellulardirectory.com | listed, no registry | not found |  |
| 381 | NC Vnetures, LLC | ncsolutions.com | no match | same site | URL from your sheet (redirects to Circana); California-registered as NC Ventures d/b/a NCS |
| 382 | Neilsonmarketing | neilsonmarketing.com | no match | same site | (page behind redirect) |
| 383 | neptune ops llc | neptuneops.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 386 | networx systems inc | networx.com | CA | not found | self-registered as data broker (CA) |
| 388 | New Gold Ventures LLC | thinkdatagroup.com | no match | same site | URL from your sheet: Think Data Group, same site as line 537 |
| 389 | new mexico data insights | newmexicodatainsights.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 392 | nkreegercom | nkreeger.com | listed, no registry | not found |  |
| 394 | north american direct marketing inc | northamericandirectmarketing.com | listed, no registry | not found |  |
| 396 | NumLookup LLC. | numlookup.com | CA, OR | same site | self-registered as data broker (CA, OR) |
| 397 | Nuwber Inc | nuwber.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 398 | nyneai corp | nyne.ai | TX | not found | self-registered as data broker (TX) |
| 399 | obra inc | obra.co | CA | not found | self-registered as data broker (CA) |
| 400 | occulytics inc | occulytics.com | TX | not found | self-registered as data broker (TX) |
| 403 | ohio resident database | ohioresidentdatabase.com | listed, no registry | not found |  |
| 404 | Okcaller | okcaller.com | no match | same site |  |
| 410 | ONLINE MEDIA GROUP INC. | omginc.xyz | CA | same site | self-registered as data broker (CA); URL agrees with your sheet |
| 411 | openpeoplesearch | openpeoplesearch.com | listed, no registry | not found |  |
| 412 | Openpublicrecords | open-public-records.com | no match | same site | URL from your sheet; public records search |
| 413 | Opensend Inc | opensend.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 416 | outkeep llc | outkeep.com | TX | not found | self-registered as data broker (TX) |
| 420 | pebblepost inc | verastance.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 421 | peekyou llc | peekyou.com | OR | not found | self-registered as data broker (OR); peekyou.com shows a court-order notice |
| 423 | Peoplebyname | peoplebyname.com | no match | same site |  |
| 424 | Peoplesearchpro | peoplesearchpro.com | no match | same site |  |
| 425 | phantom data llc | phantomdata.io | OR, TX | not found | self-registered as data broker (OR, TX) |
| 426 | phonelookup | phonelookup.com | listed, no registry | not found |  |
| 427 | Placer | placer.ai | no match | same site | location data |
| 428 | Plexuss | plexuss.com | no match | same site | policy provides student information for fees; has a sale opt-out |
| 431 | podible inc | podscribe.com | CA | not found | self-registered as data broker (CA) |
| 435 | postalytics inc | postalytics.com | TX | not found | self-registered as data broker (TX) |
| 436 | Predactiv | predactiv.com | CA | same site | self-registered as data broker (CA) |
| 438 | PrivCo Media LLC | privco.com | TX | same site | self-registered as data broker (TX) |
| 439 | ProdPro Inc | prodpro.com | no match | same site | policy says it collects, sells and exchanges information, including about users |
| 440 | propbot llc | propbotusa.com | TX | not found | self-registered as data broker (TX) |
| 441 | propertyiq | propertyiq.com | listed, no registry | not found |  |
| 442 | propertyrec | propertyrec.com | listed, no registry | not found |  |
| 443 | propertyrecord | propertyrecord.com | listed, no registry | not found |  |
| 446 | Public Records Now | publicrecordsnow.com | no match | same site |  |
| 447 | publicrecordcom llc | publicrecord.com | CA | not found | self-registered as data broker (CA) |
| 448 | publicrecordsinfo | publicrecords.info | listed, no registry | not found | policy says report subjects' personal data may be sold to report buyers |
| 449 | publicrecordsus | publicrecords.us | listed, no registry | not found |  |
| 452 | Quintessa Marketing | quintessamarketing.com | no match | same site | injury lead generation; policy has a Do Not Sell or Share opt-out, no sale for money |
| 453 | quorum analytics llc | quorum.us | CA | same site | self-registered as data broker (CA) |
| 454 | quorum data inc | app.quorum.live | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 456 | rainbarrel usa llc | knowertech.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 460 | Reachmarketing | reachmarketing.com | no match | same site |  |
| 461 | Real Intent Inc. | realintent.co | CA | same site | self-registered as data broker (CA) |
| 462 | recentlybookedcom | recentlybooked.com | listed, no registry | not found |  |
| 463 | RecruitBot, Inc. | recruitbot.com | CA, TX | same site | self-registered as data broker (CA, TX) |
| 464 | Redmob LLC | redmob.io | CA, OR | same site | self-registered as data broker (CA, OR) |
| 466 | response america inc | responseamerica.net | CA | not found | self-registered as data broker (CA) |
| 467 | RevContent | revcontent.com | CA | same site | self-registered as data broker (CA) |
| 468 | reveal phone owner | revealphoneowner.com | listed, no registry | not found |  |
| 469 | Revelio Labs, Inc. | reveliolabs.com | CA, TX | same site | self-registered as data broker (CA, TX) |
| 473 | ripple effect strategies | ripple-roi.com | CA | not found | self-registered as data broker (CA) |
| 474 | rmt labs | rmtlabs.ai | TX | not found | self-registered as data broker (TX) |
| 476 | RocketReach LLC | rocketreach.co | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 477 | Round Sky, Inc. | roundsky.com | CA | same site | self-registered as data broker (CA) |
| 478 | rushmore labs llc | rushmorelabs.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 486 | scout data inc | scoutdata.com | TX | not found | self-registered as data broker (TX) |
| 487 | SearchSystems SR LLC, Inc. | searchsystems.net | no match | same site |  |
| 491 | semantiq inc | semantiqhealth.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 493 | Semcasting, Inc. | semcasting.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 494 | senioroi llc | senioroi.com | CA | not found | self-registered as data broker (CA) |
| 496 | Sharethis | sharethis.com | no match | same site | behavioral data from share widgets |
| 497 | Sharethrough Inc. | sharethrough.com | CA | same site | self-registered as data broker (CA) |
| 498 | SheerID, Inc. | sheerid.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 499 | shein | us.shein.com | listed, no registry | not found | third-party summary says it has a Do Not Sell or Share control; official text not read |
| 500 | shop (shopify) | shop.app | listed, no registry | not found | policy: shares personal data for targeted advertising |
| 504 | So Low Source | freebackgroundcheck.org | no match | same site | URL from your sheet; background check search |
| 505 | solar connect llc | bluefireleads.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 507 | Sourcescrub | sourcescrub.com | no match | same site | company sourcing data; site has a Do Not Sell link |
| 508 | sovra ai inc | sovrainsight.com | TX | not found | self-registered as data broker (TX) |
| 509 | Sovrn, Inc. | sovrn.com | CA | same site | self-registered as data broker (CA) |
| 510 | Spanglobalservices | spanglobalservices.com | no match | same site |  |
| 511 | Specialists Marketing Services, Inc. | sms-inc.com | CA | same site | self-registered as data broker (CA) |
| 512 | sports innovation lab inc | sportsilab.com | CA | not found | self-registered as data broker (CA) |
| 513 | sprout social inc | sproutsocial.com | CA, TX | not found | self-registered as data broker (CA, TX) |
| 514 | sproutsai | sprouts.ai | listed, no registry | not found | policy read: B2B profiles, with removal serving as opt-out of sale and sharing |
| 517 | Strategicdataintelligence | strategicdataintelligence.com | CA | same site | self-registered as data broker (CA) |
| 518 | stripe and link | stripe.com | listed, no registry | not found | policy refers to personal information sold or shared, with an advertising opt-out |
| 521 | subgraph inc | subgraph.tech | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 522 | susea inc | you.com | TX | not found | self-registered as data broker (TX) |
| 523 | Swarm Holdings, Inc. | theswarm.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 524 | swipejobs llc | swipejobs.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 528 | tauxbe data inc | tauxbe.com | CA | not found | self-registered as data broker (CA) |
| 532 | The Data Group | thedatagroup.com | CA, TX | same site | self-registered as data broker (CA, TX) |
| 534 | the segerdahl llc | sg360.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 537 | think data group inc | thinkdatagroup.com | CA | same site | self-registered as data broker (CA) |
| 538 | titan locators | secondchanceapartments.com | TX | not found | self-registered as data broker (TX) |
| 539 | torus voter systems inc | torusvotersystems.com | TX | not found | self-registered as data broker (TX) |
| 540 | tracerfy llc | tracerfy.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 541 | trelize llc | trelize.com | TX | not found | self-registered as data broker (TX) |
| 542 | trending family inc | creatorwizard.com | OR | not found | self-registered as data broker (OR) |
| 549 | truthed inc | truthed.com | CA | not found | self-registered as data broker (CA) |
| 553 | unify ai business corporation | unifygtm.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 555 | UPS Capital Corporation | capital.ups.com | CA, OR | listed, other URL | self-registered as data broker (CA, OR) |
| 556 | upwork inc | upwork.com | CA | not found | self-registered as data broker (CA) |
| 557 | urban cyber security inc | urban-vpn.com | CA | not found | self-registered as data broker (CA) |
| 558 | urban science applications inc | urbanscience.com | CA, OR, TX | not found | self-registered as data broker (CA, OR, TX) |
| 559 | Usabackground | usabackground.com | no match | same site |  |
| 561 | Usinfosearch | usinfosearch.com | no match | same site |  |
| 562 | USPEOPLESEARCH.COM, LLC | uspeoplesearch.com | CA | same site | self-registered as data broker (CA) |
| 566 | Vdx | vdx.tv | no match | same site | ad platform; policy says cross-context behavioral advertising, no sale to clients |
| 567 | Veraset | veraset.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 568 | Veripages | veripages.com | no match | same site |  |
| 570 | vertical int inc | enrichlayer.com | CA | not found | self-registered as data broker (CA) |
| 572 | Vertify | vertify.com | no match | same site | California-registered broker |
| 573 | vi technologies inc | vi.co | CA, TX | not found | self-registered as data broker (CA, TX) |
| 574 | victory waves co | victorywaves.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 575 | vintory llc | vintory.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 576 | vistaview realty services llc | vistaview.ai | TX | not found | self-registered as data broker (TX) |
| 578 | Voter Gravity | votergravity.com | no match | same site | voter data |
| 579 | voxtur data services | benutech.com | CA | not found | self-registered as data broker (CA); filed URL did not load |
| 580 | walla media llc | wallamedia.com | OR, TX | not found | self-registered as data broker (OR, TX) |
| 581 | waypoint metrics llc | waypointmetrics.com | OR | not found | self-registered as data broker (OR) |
| 582 | WealthFeed, Inc. | wealthfeed.com | CA, OR, TX | same site | self-registered as data broker (CA, OR, TX) |
| 584 | wednesday llc | wednes.day | TX | not found | self-registered as data broker (TX) |
| 587 | Wisdommediagroupllc | wisdommediagroupllc.com | no match | same site | California-registered broker |
| 588 | Wiza, Inc. | wiza.co | CA, OR | listed, other URL | self-registered as data broker (CA, OR) |
| 589 | worldwide information llc | worldwideinformation.com | TX | not found | self-registered as data broker (TX) |
| 590 | Wunderkind Corporation | wunderkind.co | CA | same site | self-registered as data broker (CA) |
| 591 | wurl llc | wurl.com | CA | not found | self-registered as data broker (CA) |
| 592 | Xome | xome.com | no match | same site | policy has a Do Not Sell or Share link and shares with non-affiliates |
| 595 | yieldmo inc | yieldmo.com | CA | not found | self-registered as data broker (CA) |
| 597 | zeetogroup llc | zeeto.io | OR, TX | not found | self-registered as data broker (OR, TX) |
| 599 | zerotooneai inc | zerotoone.ai | CA | not found | self-registered as data broker (CA) |
| 600 | zlookup | zlookup.com | listed, no registry | not found |  |

## 5. Not yet tested (0)

None: every line was checked at least once.

## 6. Already in broker poker (web form or email, high confidence in URL) (35)

| Line | Name | URL | Validation | Your sheet | Note |
|---|---|---|---|---|---|
| 4 | accudata integrated marketing inc | deepsync.com | CA, TX | same site | Accudata merged into Deep Sync |
| 10 | address clearing house llc | achcoop.com | TX | same site | Address Clearing House |
| 56 | austin consolidated holdings inc | equifax.com | CA, OR, TX | same site | filing points to equifax.com, already in broker poker |
| 57 | autodata solutions inc | jdpa.com | CA | not found | Autodata Solutions is part of J.D. Power |
| 87 | bright policy llc | quotefinders.com | TX | same site | Bright Policy LLC |
| 107 | chartboost llc | loopme.ai | CA | not found | Chartboost is part of LoopMe |
| 124 | Confichek | enformion.com | CA, OR, TX | listed, other URL | Confi-Chek is Enformion |
| 155 | datalink services inc | imvrs.transunion.com | CA, TX | same site | TransUnion subsidiary (DataLink Services) |
| 180 | dr decision resources llc | clarivate.com | CA, OR | same site | filing points to clarivate.com, which has a broker poker scraper |
| 204 | equation consulting llc | finthrive.com | TX | same site | filing points to finthrive.com, which has a broker poker scraper |
| 211 | exelate inc | nielsen.com | CA, OR, TX | same site | eXelate is Nielsen Marketing Cloud |
| 226 | first movers advantage llc | fmadata.com | OR | same site | filing points to fmadata.com, already in broker poker |
| 249 | globicom inc | recordsfinder.com | CA | same site | filing points to recordsfinder.com, already in broker poker |
| 264 | Hivestack Inc. | perion.com | CA | listed, other URL | Hivestack is Perion |
| 292 | iovation inc | transunion.com | CA, TX | same site | iovation is TransUnion TruValidate |
| 297 | ixi corporation | equifax.com | CA, OR, TX | same site | IXI is part of Equifax |
| 298 | j2 martech corp | fullcontact.com | CA, OR, TX | same site | filing points to fullcontact.com, already in broker poker |
| 309 | kinesso (uk services) | acxiom.com | CA, OR, TX | same site | Kinesso redirects to Acxiom |
| 355 | marketshare partners llc | transunion.com | CA, TX | same site | MarketShare went to Neustar, now TransUnion |
| 360 | media resource group llc | mrginc.com | OR, TX | same site |  |
| 370 | Monevo, Inc. | transunion.com | OR, TX | listed, other URL | filing points to transunion.com, already in broker poker |
| 385 | netwise data llc | dnb.com | CA | same site | NetWise is now D&B |
| 387 | neustar inc | transunion.com | OR | same site | Neustar is TransUnion |
| 429 | plug chargers llc | plug-industries.com | CA, TX | same site | Plug Chargers LLC is Plug Industries |
| 433 | populi llc | definitivehc.com | CA | same site | Populi is a Definitive Healthcare subsidiary |
| 455 | r l polk co | spglobal.com | CA, OR, TX | same site | Polk is now S&P Global Mobility |
| 492 | Semasio GmbH | samba.com | CA, OR, TX | listed, other URL | Semasio is part of Samba |
| 515 | spy labs adco llc | spydialer.com | CA, OR, TX | same site | filing points to spydialer.com, already in broker poker |
| 520 | subdirect llc | 360mediadirect.com | CA | same site | Subdirect LLC d/b/a 360 Media Direct |
| 527 | task genie inc | datalane.com | CA, OR, TX | same site | filing points to datalane.com, already in broker poker |
| 531 | Terminus Software, Inc. | demandscience.com | CA, OR | listed, other URL | Terminus is now DemandScience; Demand Science is red on your sheet |
| 547 | trustid inc | transunion.com | CA, TX | same site | TRUSTID is Neustar/TransUnion |
| 563 | v p data llc | valpakintelligence.com | OR | not found | V P Data is Valpak (privacy@valpak.com is on the email list) |
| 569 | versar data solutions inc | versium.com | CA, TX | same site | Versar Data Solutions is Versium |
| 586 | winr alchemist pty ltd | winrdata.com | OR, TX | same site | filing points to winrdata.com, already in broker poker |
