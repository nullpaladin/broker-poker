# Data broker request routes (2026-12-17)

**Correction:** the request-form group was checked while writing scrapers, and some entries have no usable form (for example, dmdatabases is a sales enquiry form and vistaview only drafts an email). `SITES.md` has the current status for those companies.

The 332 companies in list 4 of `potential_new_brokers_categorized.md`. Companies already in broker poker (list 6) are not repeated.

| Group | Count |
|---|---|
| Has a request form or opt-out page (DSAR) | 187 |
| Email only (no request link found in the policy) | 73 |
| Privacy policy could not be viewed | 69 |
| No request link or email found | 3 |

## How to read this

- Gathered with plain page requests. Nothing was submitted, and no form was filled in or tested.
- A link counts if it looks like a request, opt-out or removal route. Some only handle opt-out or removal, not access or deletion, so check what the form offers before building a scraper.
- Links that were ad-industry opt-out pages, metrics reports or jumps to a section of the same policy were not counted.
- "No request link" means none was found. A form opened by a script button can be missed.
- Sites that refused the request were not retried by other means.

## Has a request form or opt-out page (DSAR) (187)

| Line | Name | Site | Request link | Email | Privacy policy | Note |
|---|---|---|---|---|---|---|
| 3 | 4Eyes.ai, Inc. | delivr.ai | https://www.delivr.ai/privacy | privacy@delivr.ai | https://www.delivr.ai/privacy | button on the policy page opens the form |
| 5 | Acquireup | acquireup.com | https://www.acquireup.com/ccpa | info@acquireup.com |  | privacy policy not read; link found on the site; email from the site, not the policy |
| 6 | acremaps llc | acres.com | https://share.hsforms.com/1805ShC3MSxKnZjQ45UCTswd85s1 | support@acres.com | https://www.acres.com/privacy-policy |  |
| 7 | Acronymix LLC | acronymix.com | https://acronymix.com/privacy-request | privacy@acronymix.com | https://thehub-api.mastermind.com/preview/ExK1tby5cLDJf7vT9sb9?notrack=true |  |
| 8 | activimpact llc | activimpact.ai | https://activimpact.ai/dsar?hsLang=en | privacy@activimpact.ai | https://activimpact.ai/privacy-policy |  |
| 9 | addapptation inc | propensity.com | https://www.propensity.com/your-privacy-choices | privacy@propensity.com | https://www.propensity.com/propensity-privacy-policy |  |
| 11 | address scoop | addressscoop.com | https://www.addressscoop.com/compliance/ccpa/data-request/ | support@addressscoop.com | https://www.addressscoop.com/privacy-policy/california/ |  |
| 13 | adprime media llc | adprime.com | https://www.adprime.com/data-privacy-request-1 | privacy@adprime.com | https://www.adprime.com/privacy-policy |  |
| 18 | adswizz inc | adswizz.com | https://privacyportal.onetrust.com/webform/613d75ce-3c5b-4623-bcef-a0d3694b4214/5d4c0df7-4981-40cd-b9b0-00fa325d444f | privacy@www.adswizz.com | https://www.adswizz.com/privacy-policy/ |  |
| 19 | advertise4sales inc | 4legalleads.com | https://4legalleads.com/removal/ | ccpa@4legalleads.com | https://4legalleads.com/lawyer-faq/ |  |
| 21 | aged solar leads | agedsolarleads.com | https://agedsolarleads.com/do-not-sell-or-share-my-information/ | info@agedsolarleads.com | https://agedsolarleads.com/privacy-policy/ |  |
| 22 | aggknowledge inc | aggknowledge.ai | https://aggknowledge.ai/ca-opt-out | privacy@aggknowledge.ai | https://aggknowledge.ai/privacypolicy |  |
| 23 | agile education marketing | agile-ed.com | https://agile-ed.com/privacy-choices | info@agile-ed.com | https://agile-ed.com/privacy-policy/ | email from the site, not the policy |
| 26 | All Good Media, LLC | attribits.com | https://www.attribits.com/do-not-sell | compliance@allgoodmediagroup.com | https://www.attribits.com/privacy-policy |  |
| 27 | alpine digital group inc | selectyourinsurance.com | https://selectyourinsurance.com/ccpa | privacy@alpinedigitalgroup.com | https://selectyourinsurance.com/privacypolicy |  |
| 29 | aluum llc d/b/a gateway data | gatewaydata.io | https://www.gatewaydata.io/opt-out | hello@gatewaydata.io | https://www.gatewaydata.io/privacy-policy-terms-conditions |  |
| 30 | Always On Data | alwaysondata.com | https://www.trustsuperset.com/dsrs?orgId=d71eb2bc-1db2-4026-ad0b-43c75b12a7f9 | privacy@alwaysondata.com | https://alwaysondata.com/privacypolicy |  |
| 32 | Amazon Ads | advertising.amazon.com | https://www.amazon.com/hz/contact-us/request-data |  | https://www.amazon.com/gp/help/customer/display.html?nodeId=GX7NJQ4ZB8MHFRNJ | Amazon-wide request page |
| 35 | amerilist inc | amerilist.com | https://www.amerilist.com/data-privacy-rights-request/ | privacy.compliance@amerilist.com | https://www.amerilist.com/privacypolicy/ |  |
| 38 | aniline inc | salesassistiq.ai | https://salesassistiq.ai/data-trust-center | legal@salesassistiq.ai | https://salesassistiq.ai/privacy-policy/ |  |
| 40 | Anomalysix | anomalysix.com | https://www.anomalysix.com/opt-out | privacy@anomalysix.com | https://www.anomalysix.com/privacy |  |
| 43 | Arity | arity.com | https://arity.com/yourprivacychoices/ | privacy@arity.com | https://arity.com/privacy/ |  |
| 50 | Atriks | atriks.com | https://atriks.com/california-rights-do-not-sell/ | contact@atriksdata.com | https://atriks.com/privacy-policy/ | email from the site, not the policy |
| 51 | Attomdata | attomdata.com | https://ccpa.attomdata.com/ | privacy@attomdata.com | https://www.attomdata.com/privacy/ |  |
| 52 | attribits | attribits.com | https://www.attribits.com/do-not-sell | compliance@allgoodmediagroup.com | https://www.attribits.com/privacy-policy |  |
| 58 | AutoWeb, Inc. | autoweb.com | https://privacyportal.onetrust.com/webform/27aa5d67-8136-4a08-ae4b-9860992e2375/f84362ef-6901-4a8c-9a52-e7b06dbb4e6b |  |  | privacy policy not read; link found on the site |
| 67 | baron app inc | cameo.com | https://docs.google.com/forms/u/0/d/e/1FAIpQLSfXFv7PWXMweYnKDXctaOXeaXt4PRFyaOKbSiN70YgLrGXBEw/viewform | dataprotection@cameo.com | https://legal.cameo.com/privacypolicy |  |
| 68 | batchdata (entree llc) | batchdata.io | https://batchdata.io/your-privacy-choices |  | https://batchdata.io/privacy-policy |  |
| 71 | BDEX, LLC | bdex.com | https://www.bdex.com/privacy-policy/data-sharing-opt-out/ |  |  | privacy policy not read; link found on the site |
| 72 | beacon territory group llc | beaconterritory.com | https://www.beaconterritory.com/privacy-request/ | privacy@beaconterritory.com | https://www.beaconterritory.com/privacy/ |  |
| 73 | becausal inc | becausal.com | https://www.becausal.com/data-subject-requests | privacy@becausal.com | https://www.becausal.com/consumer-privacy-policy |  |
| 75 | Beeswax | beeswax.com | http://optout.prod.bidr.io/optout | privacy@beeswax.com | https://beeswax.com/privacy/ |  |
| 80 | Blockshopper | blockshopper.com | https://blockshopper.com/donotsell | contact@blockshopper.com | https://blockshopper.com/privacy-policy |  |
| 83 | blueprint audiences | blueprintaudiences.com | https://privacyportal.privacypillar.com/dsar/form?formid=33f8dff1-312d-4c66-b12b-64b16b7d47d9&orgid=04a4ea97-ff37-4031-9719-c1963511d70f&propid=72c016a3-81ac-4b8e-b078-2e70940eb18f | privacy@blueprintaudiences.com | https://blueprintaudiences.com/privacy |  |
| 84 | bmg services llc | bulldogmediagroup.com | https://my.datasubject.com/AzykfeTlFAmOa2u7R/77548 |  | https://www.bulldogmediagroup.com/privacy-policy.aspx |  |
| 90 | Buildertrend Solutions, Inc. | buildertrend.com | https://buildertrend.com/do-not-sell-info/ | privacy@buildertrend.com | https://buildertrend.com/privacy-notice/ |  |
| 92 | businessentitysearchcom llc | businessregistry.com | https://businessregistry.com/opt-out/ | optout@businessregistry.com | https://businessregistry.com/privacy/ |  |
| 93 | buyersroad inc | experience.com | https://app.sixfifty.com/request-easy/6385-4387 | privacy@experience.com | https://www.experience.com:443/privacy-notice |  |
| 94 | BV Insights LLC | big-village.com | https://privacyportal.onetrust.com/webform/c932354f-213d-43fb-8919-af488348bf01/22b7780c-19e7-4fa6-913a-ecac20c097f0 | dpo_us@big-village.com | https://big-village.com/privacy-policy/ |  |
| 98 | callersmart | callersmart.com | https://www.callersmart.com/opt-out |  | https://www.callersmart.com/privacy |  |
| 103 | captiv8 inc | captiv8.io | https://legal.captiv8.io/dsr | info@influential.co |  | privacy policy not read; link found on the site; email from the site, not the policy |
| 104 | catchlight insights llc | catchlight.ai | https://privacyportal.onetrust.com/webform/0eed0401-3fa0-4eac-af40-ebc20bde018d/af289f8b-8d6e-44c1-ae80-89224100613d | privacy@catchlight.ai | https://catchlight.ai/privacy |  |
| 105 | cb information services inc | cbinsights.com | https://preferences.cbinsights.com/ | privacy@cbinsights.com | https://www.cbinsights.com/privacy-policy/ |  |
| 114 | Clientconnect | clientconnect.ai | https://clientconnect.ai/notice-to-california-residents/ | support@clientconnect.ai | https://clientconnect.ai/privacy-policy/ |  |
| 119 | colorado resident directory | coloradoresidentdirectory.com | https://www.coloradoresidentdirectory.com/opt-out |  | https://www.coloradoresidentdirectory.com/privacy-policy |  |
| 121 | common room inc | commonroom.io | https://app.commonroom.io/remove-my-info | support@commonroom.io | https://www.commonroom.io/privacy-policy/ |  |
| 125 | connatix native exchange inc | jwx.com | https://connatix.com/optout | privacy@jwx.com | https://jwx.com/legal/privacy/ |  |
| 129 | consumer canvas llc | consumercanvas.net | https://privacyportal-eu.onetrust.com/webform/07a2e8c2-346a-4f58-865f-0d56c9baaff5/e6013ecc-3719-4f58-adb1-5121ea4797f8 | info@consumercanvas.net | https://www.consumercanvas.net/privacy/ | email from the site, not the policy |
| 130 | Consumerbase, LLC | exactdata.com | https://www.data-axle.com/privacy-rights-request/ | privacyteam@data-axle.com | https://www.exactdata.com/info/privacy-policy/ |  |
| 134 | courtreccom | courtrec.com | https://dashboard.courtrec.com/opt-out?_tk=eyJoIjowLCJoMiI6MCwidiI6IkMiLCJ2biI6ImZlYXR1cmUifQ | support@courtrec.com | https://www.courtrec.com/privacy |  |
| 135 | cox automotive inc | coxautoinc.com | https://www.coxautoinc.com/consumerprivacyrights/ |  |  | privacy policy not read; link found on the site |
| 138 | criminalregistryorg | criminalregistry.org | https://criminalregistry.org/remove.php?fn=&ln= |  | https://criminalregistry.org/privacy.php |  |
| 141 | customer asset consulting group inc | trustsuperset.com | https://www.trustsuperset.com/dsar-processor | privacy@trustsuperset.com | https://www.trustsuperset.com/privacy |  |
| 144 | dallas computer services inc | dcsinfosys.com | https://privacy.dcsinfosys.com/Request | privacy@dcsinfosys.com | https://privacy.dcsinfosys.com/ |  |
| 151 | data to win llc | datatowin.com | https://datatowin.com/privacy-requests | info@datatowin.com | https://www.datatowin.com/privacy-policy |  |
| 157 | datarate llc | datarate.ai | https://privacy.datarate.ai/request | privacy@datarate.ai | https://datarate.ai/privacy |  |
| 164 | DealerDirect LLC | forddirect.com | https://privacyportal.onetrust.com/webform/1d20b685-0942-4b4d-a0af-b799c97f5cf6/draft/52a4dd6d-fc92-4fef-b93a-7e39af05594e | dprivacy@forddirect.com | https://www.forddirect.com/privacy |  |
| 167 | dealmachine operations inc | dealmachine.com | https://privacyrequest.dealmachine.com/remove | privacy@dealmachine.com | https://dealmachine.com/privacy-policy |  |
| 169 | Demandbase, Inc. | demandbase.com | https://www.demandbase.com/privacy-center.html?ketch_preferences_tab=rightsTab | dpo@demandbase.com | https://www.demandbase.com/privacy/ |  |
| 175 | Dmdatabases | dmdatabases.com | https://dmdatabases.com/about-us/info-request-form/ |  | https://dmdatabases.com/about-us/privacy-policy/ |  |
| 178 | donorbureau llc | donorbureau.com | https://donorbureau.com/opt-out | ccpa@donorbureau.com | https://donorbureau.com/privacy-policy |  |
| 181 | draup inc | draup.com | https://draup.com/do-not-sell-my-personal-information | privacy@draup.com | https://draup.com/privacy-policy |  |
| 184 | drunk drivers (drunkdriversorg) | drunkdrivers.org | https://drunkdrivers.org/remove-my-info/ |  | https://drunkdrivers.org/privacy-policy/ |  |
| 185 | eContext.ai LLC | complementics.com | https://complementics.com/opt-out | privacy@complementics.com | https://complementics.com/privacy |  |
| 188 | Edvisors Network, Inc. | edvisors.com | https://www.edvisors.com/your-privacy-choices/ | privacy@edvisors.com | https://www.edvisors.com/privacy-policy/ |  |
| 200 | Enigma Technologies, Inc. | enigma.com | https://www.enigma.com/legal/do-not-sell | privacy@enigma.com | https://www.enigma.com/legal/privacy-policy |  |
| 201 | enlyft inc | enlyft.com | https://enlyft.com/do-not-sell-my-info | privacy@enlyft.com | https://enlyft.com/privacy-policy |  |
| 203 | EproDirect LLC | eprodirect.com | https://www.eprodirect.com/do-not-sell-my-personal-information/ | team@eprodirect.com | https://www.eprodirect.com/privacy-policy/ |  |
| 206 | equimine inc | batchleads.io | https://privacyportal.onetrust.com/webform/23dbbccc-a76c-4410-a68e-f247d70e566c/37b7cf37-7f45-4cac-9ee1-ef6d0ae4f9f2 | privacyinquiry@propstream.com | https://getbatch.co/privacy-policy |  |
| 208 | evolve commercial development group inc | reqev.com | https://www.reqev.com/privacy-choices | support@reqev.com | https://www.reqev.com/privacy |  |
| 210 | exact match marketing inc | exactmatch.io | https://exactmatch.io/legal/opt-out | support@exactmatch.io | https://exactmatch.io/legal/privacy |  |
| 213 | facteus inc | facteus.com | https://facteus.com/data-opt-out-form | privacy@facteus.com | https://facteus.com/privacy-policy |  |
| 217 | feedzai inc | feedzai.com | https://dsr-form.feedzai.cloud/#/dsar | privacy@feedzai.com | https://www.feedzai.com/legal/privacy-policy/ |  |
| 219 | fetch rewards llc | fetch.com | https://preferences.fetch.com/ | privacy@fetch.com | https://fetch.com/privacy-policy |  |
| 220 | fi navigator corporation | fi-navigator.com | https://www.fi-navigator.com:443/remove/ | info@fi-navigator.com | https://www.fi-navigator.com:443/privacy-policy/ |  |
| 222 | findmugshots | findmugshots.com | https://www.findmugshots.com/optout |  | https://www.findmugshots.com/privacy |  |
| 228 | FlashIntel | flashlabs.ai | https://www.flashlabs.ai/opt-out-preferences |  | https://www.flashlabs.ai/privacy-statement-us |  |
| 231 | FOREWARN, LLC | forewarn.com | https://www.forewarn.com/opt-out-policy/ | statebasedprivacy@forewarn.com | https://www.forewarn.com/privacy-policy/ |  |
| 236 | Foursquare Labs, Inc. | foursquare.com | https://foursquare.com/data-requests |  | https://foursquare.com/legal/privacy-center/ |  |
| 238 | FreeWheel Media Inc | freewheel.com | https://www.freewheel.com/do-not-sell-my-information | dpo@freewheel.com | https://www.freewheel.com/privacy-policy |  |
| 246 | GetEmails LLC | retention.com | https://app.retention.com/optout | support@retention.com | https://retention.com/privacy-policy/ | link refused an automated check |
| 247 | gigabite inc | boam.ai | https://boam.ai/your-privacy-choices | privacy@boam.ai | https://boam.ai/privacy-policy |  |
| 253 | graph8 | graph8.com | https://graph8.com/privacy-request/ | privacy@graph8.com | https://graph8.com/terms/ |  |
| 255 | greenstein property tax llc | atxteaparty.com | https://atxteaparty.com/privacy-request | privacy@atxteaparty.com | https://atxteaparty.com/privacy |  |
| 256 | Growbots Inc. | growbots.com | https://www.growbots.com/do-not-sell-my-info/ | privacy@growbots.com | https://www.growbots.com/privacy/ |  |
| 257 | growthcode llc | growthcode.io | https://www.growthcode.io/do-not-sell | privacy@growthcode.io | https://www.growthcode.io/platform-privacy |  |
| 261 | health union llc | health-union.com | https://privacyportal.onetrust.com/webform/c402d2db-7536-4212-a23d-ed4a33c1b3b2/e3aec736-7c0a-4313-a3e7-132ff601397a | privacy@health-union.com | https://health-union.com/privacy-notice/ |  |
| 262 | Heartbeat.AI Inc | heartbeat.ai | https://www.heartbeat.ai/optout | legal@heartbeat.ai | https://heartbeat.ai/policy |  |
| 265 | Home Contractors Review, LLC | fivestarrated.com | https://www.fivestarrated.com/do-not-sell | privacy@fivestarrated.com | https://www.fivestarrated.com/privacy-policy |  |
| 270 | Hunter Web Services, Inc. | hunter.io | https://hunter.io/claim?ref=donotsell | privacy@hunter.io | https://hunter.io/privacy-policy |  |
| 274 | idmap inc | idmap.ai | https://idmap.ai/do-not-sell.html | michael.belsky@idmap.ai | https://idmap.ai/privacy-policy.html |  |
| 281 | Infofree | infofree.com | https://privacycompliance.biz/ | info@infofree.com | https://privacycompliance.biz/other-dbusa/ | email from the site, not the policy |
| 286 | innovative data services inc | specialistsmarketingsolutions.com | https://specialistsmarketingsolutions.com/do-not-sell-or-share-my-personal-information/ | privacy@specialistsdata.com | https://specialistsmarketingsolutions.com/privacy-notice/ |  |
| 287 | Innovative Database Solutions, Inc. | idatabasesolutions.com | https://idatabasesolutions.com/do-not-sell-my-personal-info/ | compliance@idatabasesolutions.com | https://idatabasesolutions.com/privacy/ |  |
| 288 | insight data solutions llc | idatabasesolutions.com | https://idatabasesolutions.com/do-not-sell-my-personal-info/ | compliance@idatabasesolutions.com | https://idatabasesolutions.com/privacy/ |  |
| 290 | institute for police conduct | policeconduct.org | https://www.policeconduct.org/legal-notice/data-subject-access-request/ | privacy@policeconduct.org | https://www.policeconduct.org/legal-notice/privacy |  |
| 291 | intermedia ventures llc | californiacourtrecords.us | https://courtrecords.us/do-not-sell-share-my-personal-information/ | privacy@courtrecords.us | https://californiacourtrecords.us/privacy/ |  |
| 299 | jg media inc | communityimpact.com | https://communityimpact.com/dsr | privacy@communityimpact.com | https://communityimpact.com/privacy-policy/ |  |
| 300 | jjgarrett holdings llc dba community impact printing | ciprinting.com | https://ciprinting.com/privacy-request/ | privacy@communityimpact.com | https://ciprinting.com/privacy/ |  |
| 304 | Kargo Global LLC | kargo.com | https://www.kargo.com/privacy-portal#opt-out | privacyinfo@kargo.com | https://www.kargo.com/privacy |  |
| 314 | Komodo Health, Inc. | komodohealth.com | https://komodohealth-privacy.my.onetrust.com/webform/5c3cf8b1-3cf1-422d-84d5-618844b7316f/580adaab-6481-479f-9643-50464eea9863 |  |  | privacy policy not read; link found on the site |
| 316 | kroger | kroger.com | https://www.kroger.com/i/privacy-center | krogerprivacyoffice@kroger.com | https://www.kroger.com/i/privacy-policy |  |
| 317 | Kycdata | kycdata.com | https://www.kycdata.com/consumer-privacy/ | kyc@kycdata.com | https://www.kycdata.com/privacy-policy/ |  |
| 323 | Leadershipconnect | leadershipconnect.io | https://leadershipconnect.io/privacy-portal |  | https://leadershipconnect.io/privacy-portal/ |  |
| 334 | linkedin | linkedin.com | https://www.linkedin.com/help/linkedin/ask/TSO-DPO |  | https://www.linkedin.com/legal/privacy-policy | contact form for the Data Protection Officer |
| 338 | listsonlinecom inc | everleads.com | https://everleads.com/do-not-sell | privacy@everleads.com | https://everleads.com/privacy |  |
| 344 | Locatefamily | locatefamily.com | https://locatefamily.com/removal2.html |  |  | privacy policy not read; link found on the site |
| 347 | lp brokering llc | lpbrokering.com | https://lpbrokering.com/opt-out |  |  | privacy policy not read; link found on the site |
| 348 | Lscmarketinggroup | lscmarketinggroup.com | https://lscmarketinggroup.com/ccpa-form/ | privacy@listservices.com | https://lscmarketinggroup.com/privacy-policy/ |  |
| 350 | Magnite | magnite.com | https://www.magnite.com/legal/user-choice-portal/ | privacy@magnite.com | https://www.magnite.com/legal/advertising-platform-privacy-policy/ |  |
| 352 | marketing architects inc | marketingarchitects.com | https://www.marketingarchitects.com/privacy-policy-choices | info@markarch.com | https://www.marketingarchitects.com/privacy-policy-choices |  |
| 362 | mediazod llc dba leadzod | leadzod.com | https://www.leadzod.com/your-privacy-choices | privacy@leadzod.com | https://www.leadzod.com/privacy-policy |  |
| 364 | Mira | revealmobile.com | https://revealmobile.com/privacy-form | privacy@revealmobile.com | https://revealmobile.com/privacy |  |
| 379 | national cellular directory | nationalcellulardirectory.com | https://www.nationalcellulardirectory.com/compliance/data-request/ | privacy@nationalcellulardirectory.com | https://www.nationalcellulardirectory.com/privacy-policy-for-california-residents.aspx |  |
| 381 | NC Vnetures, LLC | ncsolutions.com | https://privacyportal.onetrust.com/webform/95580356-b46a-4234-8f47-d824de4dbbc6/3aabe289-acb0-490c-98ff-401c081d5000 | privacy@circana.com | https://www.circana.com/the-circana-group-global-privacy-policy-and-notice |  |
| 383 | neptune ops llc | neptuneops.com | https://form.jotform.com/261136642310042 | privacy@neptuneops.com | https://neptuneops.com/privacy-policy |  |
| 388 | New Gold Ventures LLC | thinkdatagroup.com | https://www.thinkdatagroup.com/opt-out-option | info@thinkdatagroup.com | https://www.thinkdatagroup.com/privacy-policy |  |
| 389 | new mexico data insights | newmexicodatainsights.com | https://dashboard.newmexicodatainsights.com/opt-out | support@newmexicodatainsights.com | https://www.newmexicodatainsights.com/privacy-policy |  |
| 392 | nkreegercom | nkreeger.com | https://www.nkreeger.com/ | support@nkreeger.com | https://nkreeger.com/page/privacy | removal starts from the Information Control link on a record page |
| 398 | nyneai corp | nyne.ai | https://nyne.ai/privacy-request-form/ | privacy@nyne.ai | https://nyne.ai/privacy-policy/ |  |
| 400 | occulytics inc | occulytics.com | https://www.occulytics.com/dnspd | legal@occulytics.com | https://www.occulytics.com/privacy-policy |  |
| 403 | ohio resident database | ohioresidentdatabase.com | https://www.ohioresidentdatabase.com/opt-out |  |  | privacy policy not read; link found on the site |
| 411 | openpeoplesearch | openpeoplesearch.com | https://openpeoplesearch.com/Consumer | info@openpeoplesearch.com | https://openpeoplesearch.com/Privacy |  |
| 412 | Openpublicrecords | open-public-records.com | https://www.open-public-records.com/records_removal.php |  | https://www.open-public-records.com/privacy | record removal page; other rights go through the contact page |
| 416 | outkeep llc | outkeep.com | https://app.outkeep.com/dont-sell-my-info | privacy@outkeep.com | https://outkeep.com/privacy-policy/ |  |
| 420 | pebblepost inc | verastance.com | https://privacyportal.onetrust.com/webform/f3224586-fa40-4b58-822e-e86fec4761ed/39d1f47c-b268-42dc-8009-25d1fd37d305 | privacy@verastance.com | https://www.verastance.com/privacy-policy/ |  |
| 423 | Peoplebyname | peoplebyname.com | http://www.peoplebyname.com/remove.php | support@peoplebyname.com | https://www.peoplebyname.com/privacy.php | removal page; phone listings use /remove_number.php |
| 424 | Peoplesearchpro | peoplesearchpro.com | https://peoplesearchpro.com/about/contact/do-not-sell | privacy@peoplesearchpro.com | https://peoplesearchpro.com/privacy-policy |  |
| 425 | phantom data llc | phantomdata.io | https://app.phantomdata.io/do-not-sell | support@phantomdata.io | https://app.phantomdata.io/privacy |  |
| 426 | phonelookup | phonelookup.com | https://www.phonelookup.com/opt |  | https://www.phonelookup.com/privacy |  |
| 428 | Plexuss | plexuss.com | https://plexuss.com/ccpa-opt-out | compliance@plexuss.com | https://plexuss.com/california-policy |  |
| 436 | Predactiv | predactiv.com | https://predactiv.com/do-not-sell-or-share-my-data/ | privacy@predactiv.com | https://predactiv.com/privacy-policy/ |  |
| 438 | PrivCo Media LLC | privco.com | https://www.privco.com/privacy-policy/remove | legal@privco.com | https://www.privco.com/privacy-policy |  |
| 439 | ProdPro Inc | prodpro.com | https://app.prodpro.com/privacy-policy-opt-out-form | privacy@prodpro.com | https://prodpro.com/privacy-policy |  |
| 441 | propertyiq | propertyiq.com | https://www.propertyiq.com/opt-out/address-search | privacy@propertyiq.com | https://www.propertyiq.com/privacy |  |
| 442 | propertyrec | propertyrec.com | https://dashboard.propertyrec.com/opt-out?_tk=eyJoIjoxLCJoMiI6MCwidiI6IkEiLCJ2biI6ImZlYXR1cmUifQ | support@propertyrec.com | https://www.propertyrec.com/privacy |  |
| 443 | propertyrecord | propertyrecord.com | https://dashboard.propertyrecord.com/opt-out?_tk=eyJoIjoxLCJoMiI6MSwidiI6IkMiLCJ2biI6ImZlYXR1cmUifQ | support@propertyrecord.com | https://www.propertyrecord.com/privacy-policy |  |
| 448 | publicrecordsinfo | publicrecords.info | https://dashboard.publicrecords.info/opt-out?_tk=eyJoIjowLCJoMiI6MSwidiI6IkMiLCJ2biI6ImZlYXR1cmUifQ | support@publicrecords.info | https://www.publicrecords.info/privacy-policy |  |
| 449 | publicrecordsus | publicrecords.us | https://dashboard.mypublicrecords.us/opt-out?_tk=eyJoIjowLCJoMiI6MCwidiI6IkIiLCJ2biI6ImZlYXR1cmUifQ | support@publicrecords.us | https://www.publicrecords.us/privacy |  |
| 454 | quorum data inc | app.quorum.live | https://app.quorum.live/privacy-request?type=opt_out | privacy@quorum.inc | https://app.quorum.live/privacy |  |
| 461 | Real Intent Inc. | realintent.co | https://realintent.fillout.com/t/mkg26nYjCdus | contact@realintent.co | https://www.realintent.co/privacy-policy |  |
| 466 | response america inc | responseamerica.net | http://responseamerica.net/donotshare.html | ncoa@responseamerica.net | https://responseamerica.net/privacy-policy.html |  |
| 467 | RevContent | revcontent.com | https://www.revcontent.com/legal/optout/?utm_referrer=https%3A%2F%2Fwww.revcontent.com%2F | privacy@revcontent.com | https://www.revcontent.com/policy/privacy-policy |  |
| 468 | reveal phone owner | revealphoneowner.com | https://www.revealphoneowner.com/do-not-sell-my-personal-information |  |  | privacy policy not read; link found on the site |
| 469 | Revelio Labs, Inc. | reveliolabs.com | https://www.reveliolabs.com/do-not-sell-my-personal-information | privacy@reveliolabs.com | https://www.reveliolabs.com/privacy |  |
| 473 | ripple effect strategies | ripple-roi.com | https://www.ripple-roi.com/personal-rights-and-request-form | roi@ripple-fx.com | https://www.ripple-roi.com/privacy-policy |  |
| 476 | RocketReach LLC | rocketreach.co | https://rocketreach.co/remove-profile/ | privacy@rocketreach.co | https://rocketreach.co/privacy |  |
| 477 | Round Sky, Inc. | roundsky.com | https://www.roundsky.com/privacy-information-request/ |  | https://www.roundsky.com/privacypolicy.php |  |
| 478 | rushmore labs llc | rushmorelabs.com | https://privacyportal.onetrust.com/webform/94afa614-d9cb-419b-99f1-20c87afaca7f/15a2d192-b093-4c31-9c0d-359cf4394128 | info@rushmorelabs.com | https://rushmorelabs.com/privacy-policy/ | email from the site, not the policy |
| 493 | Semcasting, Inc. | semcasting.com | https://www.semcasting.com/privacy_choice?hsLang=en | privacychoice@semcasting.com | https://www.semcasting.com/privacy_policy_v1 |  |
| 494 | senioroi llc | senioroi.com | https://senioroi.com/privacy-request/ | privacy@senioroi.com | https://senioroi.com/privacy-policy/ |  |
| 496 | Sharethis | sharethis.com | https://sharethis.com/data-subject-privacy-request/ | privacy@sharethis.com | https://sharethis.com/privacy/ |  |
| 497 | Sharethrough Inc. | sharethrough.com | https://privacy-center.sharethrough.com/do-not-sell-my-personal-information/ | dataprotection@sharethrough.com | https://privacy-center.sharethrough.com/en/do-not-sell-my-personal-information/ |  |
| 500 | shop (shopify) | shop.app | https://privacy.shopify.com/en |  | https://www.shopify.com/legal/privacy/consumers?utm_medium=website&utm_source=shop-website |  |
| 505 | solar connect llc | bluefireleads.com | https://datarights.bluefireleads.com/ | donotsell@homeupgradepros.us | https://www.bluefireleads.com/privacy-policy.php |  |
| 507 | Sourcescrub | sourcescrub.com | https://www.sourcescrub.com/legal/do-not-sell-my-personal-information | privacy@sourcescrub.com | https://www.sourcescrub.com/legal/privacy-policy |  |
| 508 | sovra ai inc | sovrainsight.com | https://app.sovra.ai/opt-out | privacy@sovra.ai | https://sovrainsight.com/privacy.html |  |
| 509 | Sovrn, Inc. | sovrn.com | https://privacy.sovrn.com/opt-out | privacy@sovrn.com | https://www.sovrn.com/privacy-policy/privacy-policy/ | link refused an automated check |
| 510 | Spanglobalservices | spanglobalservices.com | https://www.spanglobalservices.com/do-not-sell-my-data | info@spanglobalservices.com | https://www.spanglobalservices.com/privacy |  |
| 512 | sports innovation lab inc | sportsilab.com | https://www.sportsilab.com/privacy-choices | privacy@sportsilab.com | https://www.sportsilab.com/privacy-policy |  |
| 513 | sprout social inc | sproutsocial.com | https://sproutsocial.com/do-not-sell/ | privacy@sproutsocial.com | https://sproutsocial.com/legal/privacy-policy/ |  |
| 514 | sproutsai | sprouts.ai | https://sprouts.ai/privacy-request | privacy@sprouts.ai | https://sprouts.ai/privacy-policy |  |
| 518 | stripe and link | stripe.com | https://stripe.com/legal/privacy-center#:~:text=How%20do%20I%20access%20my%20data%3F | dpo@stripe.com | https://stripe.com/privacy |  |
| 521 | subgraph inc | subgraph.tech | https://subgraph.tech/privacy-choices | privacy@subgraph.tech | https://subgraph.tech/privacy-policy |  |
| 522 | susea inc | you.com | https://you.com/privacy-requests | privacy@you.com | https://you.com/privacy |  |
| 523 | Swarm Holdings, Inc. | theswarm.com | https://dsr.trustsuperset.com/?orgId=0ed646d6-b843-4222-b209-cd97ff3f8b73 | privacy@theswarm.com | https://www.theswarm.com/privacy |  |
| 524 | swipejobs llc | swipejobs.com | https://www.swipejobs.com/privacy-center | privacy@swipejobs.com | https://www.swipejobs.com/privacy |  |
| 532 | The Data Group | thedatagroup.com | https://thedatagroup.com/privacy/consumer-optout-request-form/ | compliance@thedatagroup.com | https://thedatagroup.com/privacy/ |  |
| 534 | the segerdahl llc | sg360.com | https://submit-irm.trustarc.com/services/validation/7fd92316-e710-4faa-9a3f-12a2f33b0e13 | dataprivacy@sg360.com | https://sg360.com/privacy-policy/ |  |
| 537 | think data group inc | thinkdatagroup.com | https://www.thinkdatagroup.com/opt-out-option | info@thinkdatagroup.com | https://www.thinkdatagroup.com/privacy-policy |  |
| 539 | torus voter systems inc | torusvotersystems.com | https://optout.torusvotersystems.com/ | info@torusvotersystems.com | https://torusvotersystems.com/privacy-policy |  |
| 540 | tracerfy llc | tracerfy.com | https://www.tracerfy.com/privacy-requests | compliance@tracerfy.com | https://www.tracerfy.com/privacy-policy |  |
| 549 | truthed inc | truthed.com | https://truthed.com/privacy-center | privacy@truthed.com | https://truthed.com/privacy |  |
| 553 | unify ai business corporation | unifygtm.com | https://www.unifygtm.com/do-not-sell-my-info | privacy@unifygtm.com | https://www.unifygtm.com/legal/privacy-policy |  |
| 558 | urban science applications inc | urbanscience.com | https://www.urbanscience.com/privacy-rights-request/ | privacy@urbanscience.com | https://www.urbanscience.com/privacy/ |  |
| 567 | Veraset | veraset.com | https://www.veraset.com/legal/do-not-sell-request | privacy@veraset.com | https://www.veraset.com/legal/privacy-policy |  |
| 568 | Veripages | veripages.com | https://veripages.com/inner/removal-service?s=footer | removal@veripages.com | https://veripages.com/page/privacy | link refused an automated check |
| 573 | vi technologies inc | vi.co | https://vi.co/do-not-sell-or-share-my-personal-information/ | privacy@vi.co | https://vi.co/privacy-policy/ |  |
| 574 | victory waves co | victorywaves.com | https://www.victorywaves.com/legal/privacy-choices | info@victorywaves.com | https://www.victorywaves.com/legal/privacy-policy |  |
| 576 | vistaview realty services llc | vistaview.ai | https://vistaview.ai/v3/do-not-sell | privacy@vistaview.ai | https://vistaview.ai/privacy |  |
| 581 | waypoint metrics llc | waypointmetrics.com | https://www.waypointmetrics.com/opt-out | privacy@waypointmetrics.com | https://www.waypointmetrics.com/privacy-notice |  |
| 582 | WealthFeed, Inc. | wealthfeed.com | https://www.wealthfeed.com/do-not-sell-my-data/ | privacy@wealthfeed.com | https://www.wealthfeed.com/privacy-policy/ |  |
| 584 | wednesday llc | wednes.day | https://wednes.day/privacy/texas | privacy@wednes.day | https://wednes.day/privacy |  |
| 588 | Wiza, Inc. | wiza.co | https://wiza.co/optout-contact-info | optout@wiza.com | https://wiza.co/privacy |  |
| 590 | Wunderkind Corporation | wunderkind.co | https://www.wunderkind.co/privacy/opt-out-of-data-processing/ | privacy@wunderkind.co | https://www.wunderkind.co/privacy |  |
| 597 | zeetogroup llc | zeeto.io | https://privacyportal.onetrust.com/webform/06e3ef68-7a5d-49e9-8d24-7d52841ec504/6ba3bd2d-d4eb-41d5-b97e-554ff093fe0d | legal@zeeto.io | https://www.zeeto.io/consumer-privacy-policy |  |
| 599 | zerotooneai inc | zerotoone.ai | https://www.zerotoone.ai/do-not-sell-my-personal-information | privacy@zerotoone.ai | https://www.zerotoone.ai/privacy-policy |  |

## Email only (no request link found in the policy) (73)

| Line | Name | Site | Request link | Email | Privacy policy | Note |
|---|---|---|---|---|---|---|
| 2 | 365datasolutions llc | 365datasolutions.com |  | support@365datasolutions.com | https://365datasolutions.com/privacy |  |
| 17 | adswapper inc | toptopleads.com |  | info@toptopleads.com | https://www.toptopleads.com/privacy-policy |  |
| 36 | analyze corporation | analyzecorp.com |  | info@analyzecorp.com | https://www.analyzecorp.com/privacy-policy/ |  |
| 39 | Anne Lewis Strategies, LLC | missionwired.com |  | info@missionwired.com | https://missionwired.com/privacy-policy/ |  |
| 42 | Archetype Data | archetype-data.com |  | optout@archetype-data.com | https://archetype-data.com/privacy-policy/ |  |
| 47 | asset international inc | issmarketintelligence.com |  | dataprotectionofficer@issgovernance.com | https://www.iss-stoxx.com/legal/iss-inc-privacy-notice/ |  |
| 49 | atmospherik inc | atmospherik.ai |  | privacy@atmospherik.ai | https://atmospherik.ai/privacy |  |
| 65 | Backgroundchecks | backgroundchecks.com |  | support@backgroundchecks.com | https://www.backgroundchecks.com/privacy-policy |  |
| 66 | Backgroundsonline | backgroundsonline.com |  | support@backgroundsonline.com | https://clients.backgroundsonline.com/policies/privacy |  |
| 78 | Biointelli corporation | biointelli.com |  | sales@biointelli.com | https://biointelli.com/privacy-policy/ | email from the site, not the policy |
| 81 | blue data llc | bluedatalead.com |  | unsubscribe@bluedatalead.com | https://bluedatalead.com/privacy-policy |  |
| 91 | bumble | bumble.com |  | dpo@bumble.com | https://bumble.com/privacy-policy/en |  |
| 109 | CITYDATA Inc. | citydata.ai |  | privacy@citydata.ai | https://www.citydata.ai/privacy/ |  |
| 117 | coast technology llc | coasttechnology.com |  | privacy@coasttech.ai | https://www.coasttechnology.com/privacy |  |
| 131 | ContactOut | contactout.com |  | support@contactout.com | https://contactout.com/privacy |  |
| 139 | Criminalwatchdog | criminalwatchdog.com |  | support@criminalwatchdog.com | https://www.criminalwatchdog.com/privacy-policy |  |
| 149 | data mixx limited (dml connect) | dmlconnect.com |  | compliance@datamixx.co.uk | https://dmlconnect.com/privacy-policy |  |
| 158 | Dataskip | dataskip.io |  | support@dataskip.io | https://dataskip.io/privacy |  |
| 161 | db sub llc | partech.com |  | privacy@partech.com | https://partech.com/privacy-policy/ |  |
| 182 | Dresden Direct, Inc. | dresdendirect.com |  | info@nsightful.com | https://dresdendirect.com/ |  |
| 189 | Effyis, Inc. | socialgist.ai |  | privacy@socialgist.com | https://socialgist.ai/privacy-and-terms |  |
| 194 | elocal usa llc | elocal.com |  | privacy@elocal.com | https://elocal.com/privacy/ |  |
| 209 | exa labs inc | exa.ai |  | privacy@exa.ai | https://exa.ai/privacy-policy |  |
| 235 | FourLeaf LLC | fourleafdata.com |  | privacy@fourleafdata.com | https://fourleafdata.com/privacy-policy |  |
| 254 | GrayHair Software LLC | grayhairsoftware.com |  | privacy@grayhairsoftware.com | https://grayhairsoftware.com/privacy-policy/ |  |
| 267 | https://quorum.us/ | quorum.us |  | privacy@quorum.us | https://www.quorum.us:443/privacy-policy/ |  |
| 269 | huge legal technology company inc | trustandwill.com |  | optout@trustandwill.com | https://trustandwill.com/security/privacy-policy |  |
| 273 | IDG Communications Inc. | foundryco.com |  | dataprotection@foundryco.com | https://foundryco.com/privacy-policy/ |  |
| 279 | Inflection | inflection.com |  | privacy@inflection.com | https://www.inflection.com/privacy-policy |  |
| 280 | Infocore | infocore.com |  | dpo@infocore.com | https://infocore.com/about-us/ca-privacy-notice/ |  |
| 283 | Infortal | infortal.com |  | support@infortal.com | https://infortal.com/privacy-policy/ |  |
| 306 | KB Synergy Inc | kbsynergy.com |  | compliance@kbsynergy.com | https://kbsynergy.com/privacy-policy-ccpa-do-not-sell-my-information/ |  |
| 312 | Knower Tech USA, LLC | knowertech.com |  | privacy@knowcompany.com | https://knowertech.com/privacy-policy/ |  |
| 327 | Legalleads | thelegalleads.com |  | info.privacypolicy@thelegalleads.com | https://thelegalleads.com/privacy |  |
| 339 | Littlebrookmedia | littlebrookmedia.com |  | legal@littlebrookmedia.com | https://littlebrookmedia.com/privacy-policy/ |  |
| 340 | livewire us inc | livewire.com |  | dataprivacy@livewire.com | https://www.livewire.com/documents/privacy-policy |  |
| 343 | local crime news (united reporting) | localcrimenews.com |  | info@unitedreporting.com | https://www.localcrimenews.com/welcome/privacy |  |
| 345 | Locateplus | locateplus.com |  | customerservice@locateplus.com | https://locateplus.com/privacy-policy/ |  |
| 346 | logictree inc | data247.com |  | support@data247.com | https://www.data247.com/privacy |  |
| 366 | mms inc | mmslists.com |  | privacy@mmslists.com | https://www.mmslists.com/privacy-policy |  |
| 367 | Mobile Technology Corporation | onspotdata.com |  | privacy@onspotdata.com | https://www.onspotdata.com/privacy-policy |  |
| 374 | mv digital group llc | cinqdi.com |  | support@cinqdi.com | https://www.cinqdi.com/privacy-policy/ |  |
| 376 | my lead hawk llc | meadleybrothers.com |  | privacy@meadleybrothers.com | https://meadleybrothers.com/privacy |  |
| 394 | north american direct marketing inc | northamericandirectmarketing.com |  | jacqueline.collymore@nadminc.com | https://northamericandirectmarketing.com/privacy |  |
| 404 | Okcaller | okcaller.com |  | info@okcaller.com | https://www.okcaller.com/privacy.php |  |
| 410 | ONLINE MEDIA GROUP INC. | omginc.xyz |  | privacy@omginc.xyz | https://omginc.xyz/privacy | address is obfuscated on the page; this is the likely reading |
| 431 | podible inc | podscribe.com |  | privacy@podscribe.com | https://podscribe.com/privacy |  |
| 435 | postalytics inc | postalytics.com |  | privacy@postalytics.com | https://www.postalytics.com/legal/privacy-policy/ |  |
| 452 | Quintessa Marketing | quintessamarketing.com |  | info@quintessamarketing.com | https://quintessamarketing.com/privacy-policy |  |
| 453 | quorum analytics llc | quorum.us |  | privacy@quorum.us | https://www.quorum.us:443/privacy-policy/ |  |
| 456 | rainbarrel usa llc | knowertech.com |  | privacy@knowcompany.com | https://knowertech.com/privacy-policy/ |  |
| 460 | Reachmarketing | reachmarketing.com |  | info@reachmarketing.com | https://reachmarketing.com/privacy-policy/ |  |
| 462 | recentlybookedcom | recentlybooked.com |  | info@recentlybooked.com | https://recentlybooked.com/privacy-policy |  |
| 464 | Redmob LLC | redmob.io |  | privacy@redmob.io | https://redmob.io/privacy-policy |  |
| 486 | scout data inc | scoutdata.com |  | support@scoutdata.com | https://scoutdata.com/privacy |  |
| 487 | SearchSystems SR LLC, Inc. | searchsystems.net |  | info@searchsystems.net | https://www.searchsystems.net/privacy | email from the site, not the policy |
| 491 | semantiq inc | semantiqhealth.com |  | privacy@semantiqhealth.com | https://www.semantiqhealth.com/privacy-policy |  |
| 498 | SheerID, Inc. | sheerid.com |  | privacy@sheerid.com | https://www.sheerid.com/global-privacy-policy/ |  |
| 504 | So Low Source | freebackgroundcheck.org |  | privacy@freebackgroundcheck.org | https://freebackgroundcheck.org/privacy-policy.html?tab=privacy |  |
| 517 | Strategicdataintelligence | strategicdataintelligence.com |  | privacy@sdintelligence.com | https://strategicdataintelligence.com/privacy/ |  |
| 528 | tauxbe data inc | tauxbe.com |  | privacy@tauxbe.com | https://www.tauxbe.com/privacy-policy |  |
| 538 | titan locators | secondchanceapartments.com |  | info@secondchanceapartments.com | https://secondchanceapartments.com/privacy-policy/ | email from the site, not the policy |
| 541 | trelize llc | trelize.com |  | support@trelize.com | https://trelize.com/privacy |  |
| 542 | trending family inc | creatorwizard.com |  | support@creatorwizard.com | https://www.creatorwizard.com/privacy-policy |  |
| 557 | urban cyber security inc | urban-vpn.com |  | privacy@urban-vpn.com | https://www.urban-vpn.com/about-us/privacy/ |  |
| 559 | Usabackground | usabackground.com |  | support@usabackground.com | https://usabackground.com/privacy/ |  |
| 566 | Vdx | vdx.tv |  | privacy@vdx.tv | https://vdx.tv/policies/privacy |  |
| 570 | vertical int inc | enrichlayer.com |  | privacy@enrichlayer.com | https://enrichlayer.com/privacy-policy |  |
| 572 | Vertify | vertify.com |  | privacy@vertify.com | https://vertify.com/privacy-policy/ |  |
| 575 | vintory llc | vintory.com |  | info@vintory.com | https://vintory.com/privacy-policy |  |
| 587 | Wisdommediagroupllc | wisdommediagroupllc.com |  | contact@wisdommediagroupllc.com | https://wisdommediagroupllc.com/privacy.php |  |
| 591 | wurl llc | wurl.com |  | legal@wurl.com | https://www.wurl.com/wurl-advertising-and-media-services-privacy-notice/ |  |
| 592 | Xome | xome.com |  | privacy@xome.com | https://www.xome.com/privacy-policy |  |

## Privacy policy could not be viewed (69)

| Line | Name | Site | Request link | Email | Privacy policy | Note |
|---|---|---|---|---|---|---|
| 33 | american treasury tax solutions inc | americantreasurytaxsolutions.com |  | contact@americantreasurytaxsolutions.com |  | no policy text found; registry list (unchecked): https://www.americantreasurytaxsolutions.com/ americantresurytaxsolutions@gmail.com; email from the site, not the policy |
| 34 | Americaphonebook | americaphonebook.com |  |  |  | site refused the request (403) |
| 37 | Ancestry | ancestry.com |  |  |  | site refused the request (403) |
| 41 | Applovin | applovin.com |  |  |  | no policy text found; registry list (unchecked): https://legal.applovin.com/privacy/; datarequests@applovin.com |
| 45 | arrest | arre.st |  |  |  | no policy text found; registry list (unchecked): https://arre.st/Contact/ |
| 53 | AudiencePoint Inc. | audiencepoint.com |  |  |  | site refused the request (403) |
| 69 | bayparcelscom | bayparcels.com |  |  |  | no policy text found; registry list (unchecked): https://bayparcels.com/redact |
| 70 | Bcint | bcint.com |  |  |  | no policy text found |
| 89 | brightquery inc | brightquery.com |  |  |  | no policy text found; registry list (unchecked): https://brightquery.com/pages/privacy dnguyen@brightquery.com |
| 116 | Clustrmaps | clustrmaps.com |  |  |  | site did not load |
| 120 | commerce signals inc | commercesignals.com |  |  |  | site refused the request (403); registry list (unchecked): www.commercesignals.com info@commercesignals.com |
| 153 | datadesk inc | datadesk.io |  |  |  | no policy text found; registry list (unchecked): https://datadesk.io/help/do-not-sell-my-personal-info privacy@datadesk.io |
| 156 | dataman group inc | datamangroup.com |  |  |  | site refused the request (403); registry list (unchecked): https://www.datamangroup.com/privacy/; dale@datamangroup.com |
| 160 | Date Detective Inc | date-detective.app |  |  |  | site did not load; registry list (unchecked): https://www.date-detective.app/agreements/privacy-policy info@date-detective.app |
| 171 | Digital Media Solutions, LLC | digitalmediasolutions.com |  | connect@dmsgroup.com |  | no policy text found; registry list (unchecked): dmsunsub.io compliancedept@dmsgroup.com; email from the site, not the policy |
| 174 | displaylogix llc | display-logix.com |  | support@display-logix.com |  | no policy text found; registry list (unchecked): https://app.termly.io/policy-viewer/policy.html?policyUUID=e1b589c9-c7f6-47c3-a7b4-e57e3c79f883 brandon@display-logix.com; email from the site, not the policy |
| 176 | dms purchaser llc | digitalmediasolutions.com |  | connect@dmsgroup.com |  | no policy text found; registry list (unchecked): dmsunsub.io legal@dmsgroup.com; email from the site, not the policy |
| 183 | drivers history information sales llc | drivershistory.com |  |  |  | site refused the request (403); registry list (unchecked): www.transunion.com privacy@transunion.com |
| 191 | Ekata, Inc. | ekata.com |  |  |  | site refused the request (403) |
| 197 | emergescom incorporated | emerges.com |  |  |  | site refused the request (403); registry list (unchecked): https://www.emerges.com/Government-Record-Opt-Out_ep_51-1.html |
| 214 | Familysearch | familysearch.org |  |  |  | site refused the request (403) |
| 216 | fastbase | fastbase.com |  |  |  | no policy text found; registry list (unchecked): compliance@fastbase.com |
| 218 | Ferret | ferret.ai |  |  |  | site did not load |
| 229 | floridaparcelscom | floridaparcels.com |  |  |  | no policy text found; registry list (unchecked): https://floridaparcels.com/redaction |
| 232 | forian holdings llc | forian.com |  |  |  | site refused the request (403); registry list (unchecked): https://forian.com/privacy-notice/ dan.pagliarello@forian.com |
| 234 | four corner media corp | fourcornerhome.com |  |  |  | site refused the request (403); registry list (unchecked): https://fourcornerhome.com/data-privacy-form/; john@fourcornerhome.com |
| 237 | FreePeopleSearch.com, LLC | freepeoplesearch.com |  |  |  | site refused the request (403); registry list (unchecked): https://freepeoplesearch.com/privacy-rights/ compliance@freepeoplesearch.com |
| 240 | Fusedleads | fusedleads.com |  |  |  | site did not load |
| 241 | gather analytics llc | gatheranalytics.co |  |  |  | site refused the request (429); registry list (unchecked): https://dsr.trustsuperset.com/?orgId=ddc3f557-7e66-4af0-96f3-b581b4249285 privacy@gatheranalytics.co |
| 250 | Goodboystudios | goodboystudios.com |  |  |  | site refused the policy request |
| 263 | hgonline llc | tripwiredata.com |  |  |  | no policy text found; registry list (unchecked): https://www.tripwiredata.com/texas-data-broker-notice shane@tripwiredata.com |
| 277 | Infinian | infinian.com |  |  |  | no policy text found |
| 301 | judyrecords | judyrecords.com |  |  |  | no policy text found; registry list (unchecked): removal@judyrecords.com |
| 308 | Kind Skiptracing, Inc. | kindskiptracing.com |  |  |  | no policy text found; registry list (unchecked): https://kindskiptracing.com compliance@kindskiptracing.com |
| 310 | Kingmarketinggroup | kingmarketinggroup.com |  | info@kingmarketinggroup.com |  | no policy text found; email from the site, not the policy |
| 311 | Kiwisearches | kiwisearches.com |  |  |  | site refused the request (403) |
| 313 | knowledge works inc | paynetonline.com |  |  |  | site did not load; registry list (unchecked): https://www.equifax.com/personal/my-privacy/ usprivacy@equifax.com |
| 320 | lara agency inc | farmers.com |  |  |  | no policy text found; registry list (unchecked): https://agents.farmers.com/tx/houston/jose-lara/?SourceID=AMPALFGMAG&utm_medium=Local&utm_source=GMB larafinancial@gmail.com |
| 321 | lead enhance llc | lead-enhance.com |  | admin@lead-enhance.com |  | no policy text found; registry list (unchecked): https://bathroom-remodel-today.com/privacy/ info@lead-enhance.com; email from the site, not the policy |
| 331 | Life360 | life360.com |  |  |  | site refused the policy request |
| 333 | Link2tek | link2tek.com |  |  |  | no policy text found |
| 337 | Listsinc | lists-inc.com |  |  |  | site refused the request (403) |
| 368 | mobilefuse llc | mobilefuse.com |  |  |  | no policy text found; registry list (unchecked): https://mobilefuse.com privacy@mobilefuse.com |
| 378 | nachal inc | getliminal.com |  |  |  | no policy text found; registry list (unchecked): https://getliminal.com/privacypolicy; privacy@getliminal.com |
| 382 | Neilsonmarketing | neilsonmarketing.com |  |  |  | no policy text found |
| 386 | networx systems inc | networx.com |  |  |  | site refused the request (403); registry list (unchecked): https://www.networx.com/privacy privacy@networx.com |
| 396 | NumLookup LLC. | numlookup.com |  |  |  | site refused the request (403); registry list (unchecked): https://www.numlookup.com/privacy-policy hello@numlookup.com |
| 397 | Nuwber Inc | nuwber.com |  |  |  | site refused the request (403); registry list (unchecked): https://nuwber.com/policy support@nuwber.com |
| 399 | obra inc | obra.co |  |  |  | no policy text found; registry list (unchecked): www.obra.co hello@obrajobs.com |
| 413 | Opensend Inc | opensend.com |  |  |  | no policy text found; registry list (unchecked): opensend.com/privacy-polic privacy@opensend.com |
| 421 | peekyou llc | peekyou.com |  |  |  | domain redirects to a news article saying it was lost in a court case; nothing to send; registry list (unchecked): https://www.peekyou.com/about/contact/ccpa_optout/do_not_sell/ info@peekyou.com |
| 427 | Placer | placer.ai |  | info@placer.ai |  | no policy text found; email from the site, not the policy |
| 440 | propbot llc | propbotusa.com |  |  |  | no policy text found; registry list (unchecked): https://propbotusa.com/consumer-rights support@propbotusa.com |
| 446 | Public Records Now | publicrecordsnow.com |  |  |  | no policy text found |
| 447 | publicrecordcom llc | publicrecord.com |  |  |  | no policy text found; registry list (unchecked): https://publicrecord.com/privacy-rights/ compliance@publicrecord.com |
| 463 | RecruitBot, Inc. | recruitbot.com |  |  |  | site did not load; registry list (unchecked): https://recruitbot.com/ccpa/ privacy@salesbot.io |
| 474 | rmt labs | rmtlabs.ai |  |  |  | no policy text found; registry list (unchecked): https://rmtlabs.ai/privacy stefan.maris@rmtlabs.ai |
| 499 | shein | us.shein.com |  |  |  | no policy text found; registry list (unchecked): https://us.shein.com/Privacy-Center-a-1045.html privacy@sheingroup.com |
| 511 | Specialists Marketing Services, Inc. | sms-inc.com |  |  |  | site refused the request (403); registry list (unchecked): https://sms-inc.com/privacy-notice/; dataprivacyteam@sms-inc.com |
| 555 | UPS Capital Corporation | capital.ups.com |  |  |  | site did not load; registry list (unchecked): upscapital.com; upscprivacyinfosec@ups.com |
| 556 | upwork inc | upwork.com |  |  |  | site refused the request (403); registry list (unchecked): https://www.upwork.com/legal#privacy marketingtechnology@upwork.com |
| 561 | Usinfosearch | usinfosearch.com |  |  |  | site refused the request (403) |
| 562 | USPEOPLESEARCH.COM, LLC | uspeoplesearch.com |  |  |  | site refused the request (403); registry list (unchecked): https://uspeoplesearch.com/privacy-rights/ compliance@uspeoplesearch.com |
| 578 | Voter Gravity | votergravity.com |  | support@votergravity.com |  | no policy text found; email from the site, not the policy |
| 579 | voxtur data services | benutech.com |  |  |  | no policy text found; registry list (unchecked): www.benutech.com chad.brown@benutech.com |
| 580 | walla media llc | wallamedia.com |  |  |  | no policy text found; registry list (unchecked): consumerdataprotect.com privacyofficer@consumerdataprotect.com |
| 589 | worldwide information llc | worldwideinformation.com |  |  |  | no policy text found; registry list (unchecked): https://worldwideinformation.com/privacy-rights/ srusso@worldwideinformation.com |
| 595 | yieldmo inc | yieldmo.com |  |  |  | site refused the request (403); registry list (unchecked): https://yieldmo.com privacy@yieldmo.com |
| 600 | zlookup | zlookup.com |  |  |  | no policy text found; registry list (unchecked): https://www.zlookup.com/opt_out |

## No request link or email found (3)

| Line | Name | Site | Request link | Email | Privacy policy | Note |
|---|---|---|---|---|---|---|
| 127 | connection holdings | connectionholdings.com |  |  | https://connectionholdings.com/privacy-policy/ | registry list (unchecked): Connectionholdings.com amanda@connectionholdings.com |
| 215 | Famous Birthdays LLC | famousbirthdays.com |  |  | https://www.famousbirthdays.com/privacy/ | contact form only: https://www.famousbirthdays.com/contact; registry list (unchecked): https://www.famousbirthdays.com/privacy/ privacy@famousbirthdays.com |
| 373 | mugshotsorg | mugshots.org |  |  | https://www.mugshots.org/ | contact form only; registry list (unchecked): https://www.mugshots.org/remove |
