# Configuring the HubSpot–Salesforce integration to replace the Pardot connector

Facts checked against HubSpot's knowledge base in October 2026; the inclusion segment, Salesforce import, first-sync and activity sync facts were rechecked in December 2026. The integration changes often — re-check any setting name before writing it into a runbook.

## Contents
1. Prerequisites and the integration user
2. Install order and sandboxes
3. How and when records sync
4. Contacts: direction, creation, inclusion segment, selective sync
5. Field mappings and sync rules
6. Owners
7. Companies and deals
8. Email opt-out sync
9. Timeline sync, activity sync and tasks
10. Salesforce campaigns and campaign members
11. Duplicates
12. API usage and sync health
13. Running alongside the Pardot connector
14. Recommended starting configuration for the client

---

## 1. Prerequisites and the integration user

- HubSpot: a Professional or Enterprise hub (Marketing Hub Professional or above for this use). (Certain) One HubSpot portal connects to **one** Salesforce instance. (Certain)
- Salesforce: an edition with API access. (Certain)
- Create a **dedicated Salesforce integration user** (not a person's login), so changes are attributable and flows can identify it. It needs API access, read and edit on every synced object and field (field-level security included), visibility of all records that should sync (sharing rules — if it cannot see leads, they will not sync), and the HubSpot integration permission set installed with the package. (Certain)
- Validation rules, required fields and duplicate rules apply to the integration user's writes. Either make HubSpot supply valid values or exempt the integration user deliberately. (Certain)
- Login IP restrictions on the integration user, or "Enforce login IP ranges on every request", can stop the connection. (Certain)

## 2. Install order and sandboxes

1. Install and test against a **Salesforce sandbox** first: on install, tick "Yes, this will connect to a sandbox". (Certain) Use a HubSpot sandbox or a separate test portal so production HubSpot is not polluted. (Depends: HubSpot Enterprise for standard sandboxes; Verify sandbox support for the integration)
2. The installer puts the HubSpot integration package into Salesforce and walks through default mappings. (Certain)
3. **Installing syncs nothing by itself.** Records sync when a sync trigger fires or when you run a Salesforce import in HubSpot. (Certain) This lets you configure everything before a single record moves.
4. Later switching from sandbox to production uses "Connect a different production user" / "Connect a new sandbox" actions; changing the integration user needs equal or higher permissions. (Certain)

## 3. How and when records sync

- Sync triggers include record creation in either system (subject to settings), changes to mapped fields, form submissions, marketing and sales email events (if timeline or activity sync is on for them, §9), lifecycle transitions (if that setting is on), adding a contact to a Salesforce campaign through a HubSpot form, and manual resyncs. (Certain)
- HubSpot also checks for changes about **every 15 minutes**. (Certain) Changes to **formula fields** in Salesforce do not trigger a sync. (Certain)
- Contacts without an email address do not sync to Salesforce. (Certain)

## 4. Contacts: direction, creation, inclusion segment, selective sync

- Salesforce leads and contacts both sync to **HubSpot contacts**. (Certain)
- **HubSpot → Salesforce creation**: new HubSpot contacts create Salesforce **leads** by default; the alternative is contacts. Choose one — it is not conditional. Creating contacts without accounts produces private contacts visible only to the integration user and admins, so leads are the safer default for the client unless sales works contact-first. (Certain)
- If HubSpot creates **leads**, turn off HubSpot's "automatically create and associate companies with contacts" setting, or you will get duplicate companies and accounts; HubSpot recommends syncing as contacts if you keep that setting on. (Certain)
- **Salesforce → HubSpot creation**: settings decide whether new Salesforce leads and/or contacts create HubSpot contacts. When on, they are created **even if the contact would not be in the inclusion segment**. (Certain)
- **Inclusion segment** (formerly inclusion list): an **active** segment that decides which contacts sync between HubSpot and Salesforce. With no inclusion segment selected, every HubSpot contact syncs. Records outside the segment do not sync, and a contact created from Salesforce outside it receives no further updates from either side until it meets the criteria. Selecting a segment, or changing its definition, does not sync its members: each member syncs at its next sync trigger or when the segment is resynced (§5). (Certain; HubSpot knowledge base, updated 5 October 2026)
- **A Salesforce import fills fields only for segment members.** The import first brings across nothing but the email address. HubSpot then runs a sync that fills the other mapped fields, but only for records in the inclusion segment, or for every record when no segment is selected. Records imported outside the segment stay as email-only contacts. The import review screen has a Salesforce Sync switch that adds the imported records to the inclusion segment. So never keep the segment empty or narrow during the initial load as a way of keeping HubSpot quiet: turn that switch on, or define the segment so the imported records already qualify, and keep HubSpot quiet through sync rules instead (§13). (Certain for the behaviour; Verify in the sandbox how the switch changes the segment, and that Pardot-only prospects still fall outside it)
- **Segment membership is not a write guard.** HubSpot warns that on a record's first sync, mapped fields can update the Salesforce record even before the record joins the inclusion segment. Only sync rules reliably stop HubSpot writing to a field. (Certain)
- **Selective sync** filters which Salesforce records sync into HubSpot, set in the integration settings. Use it to keep, for example, customer-support contacts or particular record types out of HubSpot. (Certain; Verify filter options available in the client's portal)
- **Marketing contacts**: records created by integrations are non-marketing by default, and the Salesforce integration has its own setting for whether synced contacts become marketing contacts (Settings → Integrations → Marketing contacts). Leave it off and promote with a workflow, or the HubSpot bill jumps. (Verify: setting location and default in the portal)
- **Deletion**: the integration settings decide whether deleting a Salesforce lead or contact deletes the HubSpot contact. Turn this on only if Salesforce deletions are deliberate (for example erasure requests); merges in Salesforce delete the losing records' HubSpot contacts when it is on. (Certain)

## 5. Field mappings and sync rules

- Sync rules for contact mappings: **Prefer Salesforce unless blank** (HubSpot sends a value only into a blank Salesforce field), **Always use Salesforce** (Salesforce's value overwrites HubSpot's, and HubSpot never sends a value, even into a blank), **Two-way** (most recent change wins), **Don't sync** (nothing passes either way). The updated deal sync and custom object sync add **Always use HubSpot** and **Use HubSpot unless blank**. (Certain) HubSpot's mapping article (updated 16 September 2026) still lists only the first 4, so check whether the HubSpot-led rules are offered for contact mappings in the client's portal. (Verify)
- Owner mapping is always two-way, whatever the screen shows. (Certain)
- Standard mappings cannot be deleted, only set to Don't sync — except "Unsubscribed from all email", which cannot be set to Don't sync. (Certain)
- Limit: 500 mappings per object. Field types must be compatible; picklist values must match exactly. Reference (lookup) fields arrive as 18-character IDs. A lead field and contact field with the same API name both receive the value. (Certain)
- **A new mapping does not backfill, and its first sync starts from Salesforce.** Values already present when a mapping is created are not copied across. For a contact with no sync history for that field (the mapping is newer than the contact's last sync, or the field was empty then), the next sync takes Salesforce's current value as the baseline, and depending on the sync rule that can overwrite a newer HubSpot value. (Certain) In a migration this bites when Pardot values have been loaded into HubSpot properties before their mappings exist. Create every mapping before the Salesforce import and before any Pardot values are loaded. If a mapping has to be added later, export that HubSpot property first, add the mapping, resync a sample, compare, and re-import any value that was overwritten. (Certain as practice)
- HubSpot does not say whether changing an existing mapping's sync rule (for example from *Don't sync* to *Two-way* at cutover) sets the same Salesforce baseline. Test it in the sandbox with records holding different values on each side before relying on it. (Verify)
- To push existing values after adding a mapping, resync records one at a time (Salesforce sync card → Actions → Resync), resync a whole segment (Actions → Resync segment with Salesforce; Marketing Hub Professional or Enterprise), or run a Salesforce import. Records must meet the inclusion segment criteria to resync. (Certain)
- Mappings can be exported to CSV from the property mappings tab — export after every change and keep it with the field-mapping workbook. (Certain)
- **Salesforce state and country picklists**, if enabled, reject free-text values that do not match; build HubSpot dropdown properties with Salesforce's exact values. (Certain as Salesforce behaviour; Verify which value form the integration sends)

## 6. Owners

See `automation-rebuild.md` §7 for assignment. Integration facts: owners are matched on **name and email** between HubSpot users and active Salesforce users; unmatched owners do not sync; new Salesforce leads with no matching owner get Salesforce lead assignment rules; records that end up with no owner belong to the integration user. (Certain) Provision HubSpot users for everyone who owns records in Salesforce, with the same email address.

## 7. Companies and deals

- **Company sync** (accounts ↔ companies) is optional. HubSpot matches companies to accounts through **associated syncing contacts**, not domain. Leads have no accounts. Company sync now supports its own inclusion segment and selective sync. Bulk resyncs of company mappings are capped at 200,000 companies at a time. (Certain)
- **Deal sync** (opportunities ↔ deals): turn company sync on and import Salesforce accounts **before** deal sync, or account associations on opportunities are lost. Map pipelines and stages. HubSpot **does not deduplicate deals** — a HubSpot-created deal always creates a new opportunity. The updated deal sync adds pipeline mappings, association sync, selective sync and inclusion segments. (Certain; Depends: Sales Hub tier for number of syncing pipelines)
- For a marketing-led migration, sync opportunities **from** Salesforce to HubSpot for reporting and keep opportunity creation in Salesforce.

## 8. Email opt-out sync

- When a contact unsubscribes from all email in HubSpot, or **Email Opt Out** is ticked on the Salesforce lead or contact, the other system is updated. (Certain)
- Clearing Email Opt Out in Salesforce **does not** resubscribe a HubSpot contact; the person must opt back in themselves. (Certain)
- Opt-out status does not sync for a contact until that contact's **first sync** — people outside the inclusion segment are not covered. (Certain)
- The sync touches only the **one** Salesforce lead or contact the HubSpot contact is linked to; same-email duplicates in Salesforce keep their own Email Opt Out value. (Certain) This is why the opt-out import into HubSpot (`data-migration-and-compliance.md` §3) is required, not optional.
- Subscription-type preferences (individual newsletters) do not map to Salesforce by default; if sales needs them, add custom checkbox fields fed by workflows. (Verify current options)

## 9. Timeline sync, activity sync and tasks

HubSpot now has 2 separate mechanisms for activities (HubSpot knowledge base, updated 29 July 2026). "Activity sync" is the name of the newer one, so name the mechanism exactly in every runbook and setting decision. (Certain)

- **Timeline sync** (one-way, HubSpot → Salesforce; Data sync → Activities → Timeline) creates Salesforce **tasks** from HubSpot timeline events: form submissions, marketing email sends, opens and clicks, sales email events, meetings, calls, notes, tasks, sales content views and events from installed integrations. This is the mechanism that replaces the email and form tasks Pardot wrote to Salesforce. (Certain)
- **Activity sync** (two-way; turned on from the Feature Discovery tab) syncs tasks, sales emails, calls and meetings as their own records, with field mappings, selective sync, association rules and deduplication by field mapping. It does not cover form submissions or marketing emails. Where both are on for the same event type, activity sync takes over from timeline sync. Turning it on does not bring existing Salesforce activities into HubSpot; they sync when created or updated, and older ones need an import. (Certain)
- Marketing email opens and clicks sent by timeline sync are **not deduplicated**: repeated opens and forwarded emails create multiple tasks. (Certain)
- **Look-back limits:** only marketing email events within 30 days of the contact being synced, and form submissions within 1 year of it, are sent; sales emails, meetings, notes and tasks from before the contact's first sync are not sent at all. Salesforce task history from HubSpot therefore starts close to each contact's first sync, and the Pardot export remains the record of earlier engagement (`data-migration-and-compliance.md` §8). (Certain)
- Salesforce's Task **Type** field must be visible to all profiles and on the task page layout, and the integration user needs read access to it; otherwise syncs fail with a "Problem getting task info from Salesforce" error. (Certain)
- Recommendation: timeline sync for form submissions and email clicks only; no opens or sends. Turn on activity sync only if salespeople log calls, meetings or sales emails in HubSpot and need them in Salesforce, and test its deduplication in the sandbox first. Give sales the full engagement view through HubSpot Embed (below) rather than through task volume. (Certain as practice)

**HubSpot Embed: the replacement for Engagement History** (HubSpot knowledge base, checked November 2026)

- HubSpot Embed is a window inside Salesforce records that shows the record's HubSpot timeline, property history and workflow enrolments, and lets users enrol the record in a workflow or sequence and book meetings. It is the closest equivalent to Pardot's Engagement History components. HubSpot is deprecating its legacy managed package and the Visualforce module inside it; use HubSpot Embed instead. (Certain)
- **Install:** in HubSpot, Settings → Integrations → Connected Apps → Salesforce → Feature Discovery → Install HubSpot Embed. Then, in Salesforce, add the `HubSpot_Embed_[object]_V2` Visualforce page to every lead, contact, account and opportunity page layout that needs it — one layout at a time — or make those pages available for Lightning Experience and add them to Lightning record pages as Visualforce components. Installing it, and receiving its automatic updates, needs the Customize Application permission in Salesforce. (Certain)
- **Each viewer needs a HubSpot login.** A Salesforce user sees the window only if they are also a HubSpot user, logged in to HubSpot, with permission to view the record. List everyone in sales who reads Engagement History today and plan a HubSpot user for each. (Certain for the login requirement; Verify with the HubSpot account team which seat each user needs and what it costs)
- **Not on mobile.** HubSpot Embed does not work in mobile apps or their in-app browsers, so anyone who reads engagement on the Salesforce mobile app loses that view. (Certain)
- Accounts and opportunities show HubSpot data only when they sync to a HubSpot company or deal that is associated with a syncing contact. (Certain)

## 10. Salesforce campaigns and campaign members

- **HubSpot campaigns and Salesforce campaigns are separate objects and do not sync** (HubSpot knowledge base, August 2026). (Certain as of that date) A HubSpot product manager stated in 2026 that two-way campaign and campaign-member sync was in development. (Verify status before designing around it)
- Native ways to write membership (Certain):
  - Workflow action **Set Salesforce campaign**, choosing campaign and member status. Status values must exist on that campaign.
  - Associating a HubSpot form with a Salesforce campaign — member status is fixed at "Responded", cannot be edited, the association cannot be removed, and share-link submissions are excluded. With the updated form editor HubSpot recommends workflows instead.
  - Only campaigns marked **Active** in Salesforce are available. 
- Reading membership in HubSpot: the **Salesforce Campaign ID** contact property holds the campaigns a contact belongs to and can be used in segments; member status is not available natively. (Certain)
- Full campaign and member data in HubSpot: sync Campaign and Campaign Member as **custom objects** (Enterprise). Limits: a custom object syncs to contacts **or** leads, not both; removing someone from a campaign does not trigger a sync. (Certain)
- Pattern for continuity with Pardot's connected campaigns: keep creating campaigns in Salesforce, keep the same member-status vocabulary, and have each HubSpot asset's workflow set membership exactly as Pardot's completion actions did (`attribution-and-reporting.md`).

## 11. Duplicates

- Matching key is **email**. When Salesforce has several leads or contacts with the same email, HubSpot links to the first record returned on first sync, then follows whichever was updated most recently. Merge in Salesforce keeping the record HubSpot is linked to. (Certain)
- A HubSpot contact re-paired with a different Salesforce record is treated as a new pairing — an initial sync — so field values may be pushed back to Salesforce. (Certain)
- Several HubSpot contacts with different emails pointing to one Salesforce record: merge in HubSpot keeping the syncing contact. (Certain)
- Turn on Salesforce duplicate rules for leads and contacts on email (alert or block for the integration user, per the client's tolerance) so new duplicates do not appear after the clean-up.

## 12. API usage and sync health

- Allocate a share of Salesforce's daily API calls to HubSpot in the integration settings; the **Sync health** tab shows calls used in the last 24 hours and every sync error. (Certain)
- HubSpot's own figures: a single contact sync can use up to 4 Salesforce API calls, and resyncing a segment needs at least 3 calls per member available. Large Salesforce imports can take several hours because HubSpot spreads the calls out. Budget the initial import and any cutover resync against the client's daily limit, and split large resyncs into batches. (Certain for HubSpot's figures; Verify actual usage during the sandbox load)
- Check sync errors daily during migration; the commonest are picklist mismatches, validation rules, required fields, field-level security and records the integration user cannot see.

## 13. Running alongside the Pardot connector

Both connectors writing the same Salesforce fields at the same time is the main technical risk of the migration.

- Until cutover, keep HubSpot from writing to Salesforce through **sync rules**, not segment membership: *Always use Salesforce* on fields Salesforce owns or Pardot keeps writing (HubSpot never sends a value), and *Don't sync* on fields HubSpot will own after cutover (nothing passes, so the values loaded from Pardot are left alone). Do not leave the inclusion segment empty to achieve this: imported contacts would arrive with only their email address, and first syncs can still write mapped fields (§4). (Certain as approach)
- 2 paths stay open whatever the rules say: owner mapping is always two-way, and the unsubscribe mapping cannot be set to *Don't sync*. Keep owner-changing workflows (rotation, owner assignment) switched off in HubSpot until cutover; the opt-out path is wanted (below). (Certain)
- Never map HubSpot properties to `pi__` fields.
- Email Opt Out is the exception that helps: during parallel running both Pardot (via the Opted Out sync behaviour) and HubSpot sync opt-outs with Salesforce's Email Opt Out, so Salesforce can carry an unsubscribe from one system to the other. Set Pardot's Opted Out sync behaviour to *Use the most recently updated record* (or *Use Salesforce's value*) for the parallel period, and test it with a dummy record both ways. It only covers people who exist in Salesforce and, on the HubSpot side, have synced at least once. (Certain mechanism; Verify end-to-end in sandbox)
- Update Salesforce automation that recognises the B2BMA Integration User so it also recognises the HubSpot integration user.
- At cutover, pause the Pardot connector **before** turning on HubSpot's write paths (`cutover-checklist.md`).

## 14. Recommended starting configuration for the client

Adjust once the discovery facts are known.

| Setting | Starting recommendation | Why |
|---|---|---|
| HubSpot-created Salesforce records | Leads | Avoid account-less private contacts |
| Auto-create and associate companies by domain | Off | Prevent duplicate companies with lead sync |
| Inclusion segment | Active segment: has email, not a known test or competitor domain, and (lifecycle stage ≥ marketing qualified lead **or** already linked to a Salesforce record **or** submitted a sales-intent form) | Stops the integration creating a Salesforce lead for every newsletter subscriber; records imported from Salesforce must be members, or they arrive with only the email address |
| Sync rules during parallel running | *Always use Salesforce* for Salesforce-owned fields; *Don't sync* for fields HubSpot will own | Keeps HubSpot from writing to Salesforce without emptying the inclusion segment |
| New Salesforce leads/contacts create HubSpot contacts | On, with selective sync excluding records sales does not want marketed to | Keeps marketing's view of Salesforce complete |
| Marketing contact status for synced records | Non-marketing; promote via workflow | Controls cost |
| Contact deletion follows Salesforce | Off until erasure process is defined | Merges would delete HubSpot contacts |
| Company sync | On, after Salesforce de-duplication | Needed for deal associations and account-level reporting |
| Deal sync | On, Salesforce → HubSpot reporting focus | Attribution reporting in HubSpot |
| Timeline sync to tasks | Form submissions and email clicks only | Task volume; opens and clicks are not deduplicated |
| Activity sync (two-way) | Off, unless sales logs calls, meetings or sales emails in HubSpot | Takes over from timeline sync for any event type both handle |
| HubSpot Embed | On lead and contact layouts (accounts and opportunities if they sync); HubSpot users for the salespeople who need it | Replaces Engagement History; each viewer needs a HubSpot login |
| Lifecycle automatic transitions | On | Moves stages forward from Salesforce events |
| Owner | Salesforce assignment rules on first sync | Reuse existing routing |
