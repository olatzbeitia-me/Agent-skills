# 2026-12-03: hubspot-salesforce-architect

**Date:** 3 December 2026
**Agent:** [hubspot-salesforce-architect](../hubspot-salesforce-architect/)
**Why this agent:** every agent has been reviewed at least once. `gtm-automation-architect` has an open `improve/` pull request, so it counts as reviewed today; of the rest, this agent's last review (20 November 2026) is the oldest.

## What changed

1. **Activity sync documented properly (missing method step, new guardrails).** The skill said only that HubSpot engagements can sync to Salesforce tasks and that reps should pick a narrow set. HubSpot now offers 2 activity syncs: Timeline sync (one-way, HubSpot events become Salesforce tasks) and Activity sync (two-way for tasks, sales emails, calls and meetings, with create, update and delete rules, a de-duplication field, a conflict rule, selective sync filters and association sync). `references/integration-sync.md` now compares the 2 in a table and lists what to know before switching either on: nothing backfills, and Timeline sync reaches back only 30 days for marketing email events and 1 year for form submissions; every marketing email open or click becomes its own Salesforce task, including opens by someone the email was forwarded to; emails logged by Einstein Activity Capture never reach HubSpot; activities owned by inactive users fail; tasks count against Salesforce data storage, archived ones included. The recommendation for the reference client is Timeline sync for form submissions and meetings only, a distinct Salesforce task type per synced event, Activity sync only where reps log activity in HubSpot, and a 20 to 50-contact sandbox pilot. The error catalogue gains the Task Type visibility error, and `SKILL.md` routes activity questions to the right file, adds the switch to its blast-radius list and gains a dated fact.
2. **Speed-to-lead protected from synced tasks (sharper definition).** `references/reporting.md` now excludes tasks created by the HubSpot sync from the "first logged sales activity" in the speed-to-lead definition and its report. Without this, a synced form submission task can make a representative's response look instant.
3. **Moving Salesforce to a new production org (new scenario and guardrail).** HubSpot documents that reconnecting to a new production org turns the integration off for about 1 hour and keeps only contact links: company-to-account and deal-to-opportunity links are lost, and custom mappings survive only where the API names match. `references/migration-playbook.md` adds this as scenario D with HubSpot's sequence and a plan on top of it (identical API names, timing the outage outside sending windows, deciding how companies and deals re-link before cutover, protecting attribution with a reporting epoch, re-running test scripts). `references/integration-sync.md` points to it, and also gains HubSpot's route for replacing the connected user (equal or greater permissions, same production org), including in the "everything stops at once" runbook.

`SKILL.md` grows from 92 to 94 lines; the detail sits in `references/`.

## Why

- HubSpot's activity sync article (updated 29 July 2026) describes 2 syncs with different directions, coverage and controls, and several traps an architect needs before advising: email events are not de-duplicated in Salesforce, there is no backfill, and Einstein Activity Capture emails do not sync. The previous review deferred this topic until the article itself had been read; it now has been.
- Salesforce Help confirms that tasks and archived activities count against data storage, which makes the volume of synced email events a cost question as well as a noise question.
- The skill's own speed-to-lead definition counted the first logged activity on a lead. Once Timeline sync creates tasks, that definition breaks unless synced tasks are excluded; the task type setting HubSpot provides is the natural filter.
- HubSpot's connection article (updated 5 November 2026) documents the production org move and what it loses. A data-as-a-service business that is acquired or re-implements Salesforce would otherwise lose its deal links and attribution history without warning.
- Anthropic's skill authoring guidance says the description should carry the key terms that decide when a skill is used, and that `SKILL.md` should route to reference files one level down; hence "activity sync" and "moving to a new Salesforce org" in the description, and the detail kept in `references/`.

## Considered and rejected

- **Saying Activity sync cannot be switched off.** HubSpot's article does not say either way. The skill now says it is undocumented and treats it like the updated company and deal syncs: decide in the sandbox.
- **Quoting a storage size per Salesforce task.** Search results pointed to a per-record figure, but the Salesforce Help pages read in this run do not state one; the skill cites only the storage allocation and that tasks count against it.
- **Recording that HubSpot-Salesforce campaign sync has launched.** The HubSpot product manager's May 2026 post is still the latest word on the HubSpot Community ideas thread, with users asking for a beta as late as September 2026. No knowledge base article describes it, so the existing "check its status" line stays.
- **Recommending the cheaper Salesforce integration user licence.** HubSpot's November 2026 requirements still ask for a system administrator; no HubSpot documentation addresses the integration licence. The existing "check before budgeting" line stays.
- **How Einstein Activity Capture stores emails in recent Salesforce releases.** Only partner blogs covered it; the skill states HubSpot's documented effect (those emails do not sync) without describing Salesforce's storage options.
- **Third-party implementation guides and community answers found in search.** Skipped in favour of HubSpot's and Salesforce's own documentation.

## Sources

- HubSpot Knowledge Base, *Sync activities and tasks between HubSpot and Salesforce* (updated 29 July 2026): https://knowledge.hubspot.com/salesforce/sync-activities-and-tasks-between-hubspot-and-salesforce
- HubSpot Knowledge Base, *Manage your Salesforce integration settings* (updated 12 August 2026): https://knowledge.hubspot.com/salesforce/manage-your-salesforce-integration-settings
- HubSpot Knowledge Base, *Connect HubSpot and Salesforce* (updated 5 November 2026), sections on connecting a new Salesforce production organization and changing the connected user: https://knowledge.hubspot.com/salesforce/install-the-hubspot-salesforce-integration
- Salesforce Help, *Data and Storage Resources* (undated, read December 2026): https://help.salesforce.com/s/articleView?id=xcloud.admin_monitorresources.htm&type=5
- HubSpot Community ideas thread, *Two-Way Sync Salesforce Campaign data* (read only to check the campaign sync status, not used for any change): https://community.hubspot.com/t/two-way-sync-salesforce-campaign-data/103310
- Anthropic, *Skill authoring best practices*: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
