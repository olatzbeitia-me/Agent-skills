# 2026-12-09: pardot-to-hubspot-migration

**Date:** 9 December 2026
**Agent:** [pardot-to-hubspot-migration](../pardot-to-hubspot-migration/)
**Why this agent:** 1 `improve/` pull request was open (paid-media-strategist), so that agent counts as reviewed today. Every other agent has been reviewed before, and this one's last review (27 November 2026) is the oldest.

## What changed

All 3 changes concern the initial data load and the first sync between HubSpot and Salesforce, which is where the 27 November review left its open questions.

1. **The initial load no longer leaves imported contacts empty (a method error fixed).** The cutover checklist told the reader to import Salesforce leads and contacts into HubSpot while keeping the inclusion segment "empty or restricted", so that HubSpot would write nothing to Salesforce. HubSpot's own articles say a Salesforce import brings across only the email address for records outside the inclusion segment, and those records get no further updates until they meet its criteria. Followed literally, the old step would have produced thousands of email-only contacts, filled in only when each one later qualified and happened to sync. The agent now:
   - keeps HubSpot quiet during parallel running through sync rules (*Always use Salesforce* for fields Salesforce owns or Pardot still writes, *Don't sync* for fields HubSpot will own), not through an empty segment;
   - uses the Salesforce Sync switch in the import review, which adds imported records to the inclusion segment, and adds a sandbox test and a 20-record spot check that every mapped field arrived;
   - notes that owner mapping is always two-way, so owner-changing workflows stay off until cutover;
   - corrects the claim that membership changes trigger a sync. Selecting or redefining a segment syncs nothing by itself, so the cutover step now resyncs only the newly qualifying members, allowing at least 3 Salesforce API calls each;
   - fixes the rollback row, which said "clear inclusion segment". Deselecting the segment would make every contact sync, the opposite of a rollback;
   - replaces a third-party API usage estimate with HubSpot's own figures.
2. **Map first, load second (new guardrail).** HubSpot's mapping article says a new mapping does not backfill. For a contact with no sync history for that field, the next sync takes Salesforce's value as the baseline and can overwrite a newer HubSpot value. In this migration, Pardot values are loaded into HubSpot properties, so a mapping added afterwards can silently overwrite them. The agent now says to create every mapping before any contact data is loaded. If a mapping has to be added later, export the property first and compare after a sample resync. HubSpot does not say whether changing a sync rule (for example *Don't sync* to *Two-way* at cutover) behaves the same way, so Phase 2 adds a sandbox test and cutover step 5 uses its result.
3. **Timeline sync and activity sync are now told apart (outdated name corrected).** The agent spoke of "activity sync" for what HubSpot now calls timeline sync, the one-way feature that turns form submissions and email events into Salesforce tasks. "Activity sync" is now the name of a separate two-way feature for tasks, sales emails, calls and meetings. It does not cover forms or marketing emails, and it takes over from timeline sync for any event type both handle. A runbook that said "turn on activity sync" could switch on the wrong one. The integration reference now describes both. It adds the look-back limits: marketing email events within 30 days and form submissions within 1 year of a contact's sync, and no earlier sales activity. It also adds the Task Type field requirement. The recommended configuration, cutover step 5, 2 pitfalls, the mapping gap table and the automation table use the right name.

`SKILL.md` stays at 98 lines. Principle 3 (one writer per field) gains 1 sentence on mapping before loading and keeping HubSpot quiet with sync rules. The routing table and the date of the last fact check are updated. The description is unchanged at 903 characters. 2 pitfalls are added (now 10 and 11), and the rest are renumbered; nothing in the repository refers to pitfalls by number. There are no scripts or tests in this agent.

## Why

- HubSpot's inclusion segment article (updated 5 October 2026) says contacts outside the segment get only their email address from a Salesforce import, that out-of-segment records do not sync between the 2 systems, and that selecting a segment does not sync its members. It also warns that mapped fields can update the Salesforce record on a first sync before the record is in the segment, so segment membership was never a reliable write guard.
- HubSpot's import and sync article (updated 31 August 2026) repeats the email-only behaviour. It also documents the Salesforce Sync switch that adds imported records to the inclusion segment, the segment resync (Marketing Hub Professional or Enterprise, at least 3 API calls per member), and that large imports can take several hours.
- HubSpot's mapping article (updated 16 September 2026) defines each sync rule, including that *Always use Salesforce* never sends a HubSpot value, even into a blank. It documents the Salesforce baseline on the first sync of a new mapping and says owner mapping is always two-way.
- HubSpot's activities article (updated 29 July 2026) describes the 2 mechanisms, the override rule, the look-back limits and the Task Type field requirement.
- HubSpot's article on connecting the integration gives the figure of up to 4 API calls per contact sync, which replaces the agent's third-party estimate.
- The sister agent `hubspot-salesforce-architect` already describes timeline and activity sync and the first-sync baseline in the same terms, so the 2 agents now agree.

## Considered and rejected

- **Naming a segment rule that catches imported records automatically**, such as "Salesforce Lead ID is known". None of the sources says which properties a Salesforce import sets, so the agent recommends the documented switch and a sandbox test instead of a rule that may not work at the moment of import.
- **Resyncing the whole inclusion segment at cutover.** At 3 or more API calls per member, a full resync of a large database could use up the client's daily Salesforce limit on cutover day, which would also delay opt-out syncs. The agent recommends resyncing only the newly qualifying members.
- **Treating the HubSpot-led sync rules as available for contacts.** The mapping article still lists only 4 rules, so the agent keeps its "Verify" label.
- **Selective sync for leads and contacts.** The sister agent, reviewed on 3 December, says HubSpot offers no field filter for leads and contacts and that its selective sync guide relies on Salesforce sharing rules. This agent's integration reference, pitfall 3 and recommended configuration describe selective sync as a filter in the integration settings. This looks like a real inaccuracy, but the source was not read in this run, so it is left as the first item for the next review rather than changed on second-hand evidence.
- **HubSpot's Smart Transfer tool.** The integration article warns that using Smart Transfer and the Salesforce integration at the same time creates duplicates, because they match records differently. It matters only if a team considers Smart Transfer for the initial load; left for a future review.
- **Campaign sync.** Checked on 27 November; not rechecked this run.

## Noticed outside this agent

- `hubspot-salesforce-architect/references/integration-sync.md` says inclusion segments "only control what HubSpot sends to Salesforce". HubSpot's inclusion segment article says records outside the segment do not sync between the systems, and imports leave them with only an email address. Worth correcting at that agent's next review.

## Sources

- HubSpot Knowledge Base, Salesforce inclusion segment article (updated 5 October 2026): https://knowledge.hubspot.com/salesforce/create-a-salesforce-inclusion-list
- HubSpot Knowledge Base, *Import and sync Salesforce records* (updated 31 August 2026): https://knowledge.hubspot.com/salesforce/import-salesforce-records
- HubSpot Knowledge Base, *Map HubSpot properties to Salesforce fields* (updated 16 September 2026): https://knowledge.hubspot.com/salesforce/map-hubspot-properties-to-salesforce-fields
- HubSpot Knowledge Base, *Sync activities and tasks between HubSpot and Salesforce* (updated 29 July 2026): https://knowledge.hubspot.com/salesforce/sync-activities-and-tasks-between-hubspot-and-salesforce
- HubSpot Knowledge Base, *Connect HubSpot and Salesforce*: https://knowledge.hubspot.com/salesforce/install-the-hubspot-salesforce-integration
