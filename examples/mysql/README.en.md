# What Booking.com tested before switching to MySQL 8.4

FOSDEM 2025 · Simon Mudd · CC BY 2.0 BE As long as the old source is available, a broken replica can be rebuilt. Once the primary takes writes on the new version, that recovery path gets harder. Booking.com had to check administrator logins, replication monitoring and failover tools alongside application queries.

**Limits** The 8.4 rollout was still in progress. The weeks-long timeline came from previous upgrades. Switching to a separate replication group was still under discussion.

**Note author’s suggested check** On a test replica, reconnect as both an application and an administrator. Compare the monitor’s replication status with the server’s own view. Mark the last point at which rebuilding from the old source remains possible.

Evidence · [00:11:30](#c8) · [00:15:38](#c11) · [00:23:04](#c17) · [00:28:05](#c21)

## [00:00:00](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=0) · What this talk covers

![The title slide introduces Booking.com’s MySQL 8.4 upgrade.](assets/0001.webp)

00:00:00 · The title slide introduces Booking.com’s MySQL 8.4 upgrade.

- Simon Mudd walks through the team’s plans and the problems it had already encountered.

## [00:02:10](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=130) · Why downtime was off the table

![The slide describes the company’s early MySQL setup.](assets/0010.webp)

00:02:15 · The slide describes the company’s early MySQL setup.

- The original database survived years of growth and partitioning. At one point, a single cluster reached a thousand servers.
- The scale changed, but the service still had to stay online.

## [00:03:30](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=210) · The reach of a shared management system

![A single framework manages thousands of production instances across hundreds of clusters.](assets/0013.webp)

00:03:32 · A single framework manages thousands of production instances across hundreds of clusters.

- Centralizing backups and account management freed developers to work on the product. A compatibility problem in that shared tooling could also affect many clusters at once.

## [00:04:40](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=280) · How late is too late?

![The slide lists reasons to move to 8.4.](assets/0016.webp)

00:05:48 · The slide lists reasons to move to 8.4.

- With the end of 8.0 support approaching, the team was preparing for its next long-term support release. Waiting for a feature to force the move would leave less time to address incompatibilities.

## [00:06:38](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=398) · Choosing a rollout window

![The slide discusses when to move between releases.](assets/0017.webp)

00:06:38 · The slide discusses when to move between releases.

- A new LTS release need not go straight into production. The schedule also needs room to stop and investigate problems.

## [00:08:05](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=485) · What development tests can reveal

![The checklist focuses on changes developers might see.](assets/0024.webp)

00:08:08 · The checklist focuses on changes developers might see.

- Configuration and SQL compatibility are only part of the test. A query that still succeeds may use a different plan and take longer.

## [00:09:30](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=570) · Operations tools are database clients too

![The slide lists operational workflows to validate.](assets/0025.webp)

00:09:35 · The slide lists operational workflows to validate.

- Changes to authentication or replication terminology can affect both server settings and the automation that reads them.

<a id="c8"></a>

## [00:11:30](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=690) · A running server can lock out its administrators

![The speaker lists upgrade recommendations for replicated systems.](assets/0029.webp)

00:11:32 · The speaker lists upgrade recommendations for replicated systems.

- An administrator may depend on an authentication method disabled by default in the new environment. The server can start while new logins fail.
- Mudd describes having to change configuration and restart the server to regain access.

> **Note author’s interpretation**
>
> Record startup and administrative access as separate checks. An existing session can hide a failure that only appears on reconnect.

## [00:12:40](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=760) · Where to run the first test

![Lines fan out from a source to several replicas.](assets/0030.webp)

00:12:40 · Lines fan out from a source to several replicas.

- Adding a replica lets the team test the new version without changing the servers currently serving the application.

## [00:14:48](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=888) · Read the topology by role

![The replication diagram shows several tiers of servers.](assets/0031.webp)

00:14:48 · The replication diagram shows several tiers of servers.

- A write primary, an intermediate source and a leaf replica affect different parts of the system when replaced.

<a id="c11"></a>

## [00:15:38](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=938) · Move the easiest machines to replace first

![A warning sign appears beside the risks of the rollout.](assets/0033.webp)

00:16:23 · A warning sign appears beside the risks of the rollout.

- Test a few replicas, then move the leaves, intermediate servers and finally the primary. Earlier rollouts sometimes took weeks to allow problems to surface.
- An existing 8.0 source can rebuild a replica. Once the primary changes, that fallback is no longer a given.

## [00:17:30](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1050) · Which clients actually connect?

![A table breaks down client libraries and versions.](assets/0035.webp)

00:18:05 · A table breaks down client libraries and versions.

- A single server saw several library versions. Mudd used connection attributes in Performance Schema to inventory real clients.

## [00:18:40](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1120) · A second password won’t change the authentication method

![The slide lists grant and authentication considerations.](assets/0036.webp)

00:18:41 · The slide lists grant and authentication considerations.

- Adding a password leaves the account’s authentication method unchanged. Check whether each client supports the intended method.

## [00:19:28](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1168) · When the failover tool lags behind

![The Orchestrator logo appears next to the changes needed.](assets/0037.webp)

00:19:29 · The Orchestrator logo appears next to the changes needed.

- Their existing Orchestrator needed 8.4 support. The team was testing a version adapted with help from Percona.
- Mudd also valued its topology view independently of its failover features.

## [00:20:50](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1250) · The cost of custom plugins

![The slide lists MySQL plugins.](assets/0039.webp)

00:20:53 · The slide lists MySQL plugins.

- Authentication, disk usage warnings and audit logging relied on plugins. Rebuilding and testing them belonged on the migration schedule.

## [00:22:20](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1340) · Two options for Group Replication

![A separate slide covers testing a replication group.](assets/0042.webp)

00:22:26 · A separate slide covers testing a replication group.

- Losing a replica is different from losing the group that accepts writes.
- The team was considering upgrading group members last or testing a separate 8.4 group fed by 8.0 before switching over.

<a id="c17"></a>

## [00:23:04](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1384) · What had actually shipped?

![The progress slide describes the remaining work.](assets/0044.webp)

00:23:07 · The progress slide describes the remaining work.

- Mudd had expected to finish by the conference. Work was still underway, so the talk could offer neither a final timeline nor post-migration results.

## [00:23:37](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1417) · Old names resurfaced during cloning

![The slide collects issues the team had seen.](assets/0045.webp)

00:23:37 · The slide collects issues the team had seen.

- Cloning mixed old and new naming conventions for semisynchronous replication plugins. The team reported the problem and adjusted its tools.

## [00:24:30](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1470) · A feature request, not a completed migration path

![The speaker lists features he would like to see.](assets/0046.webp)

00:24:30 · The speaker lists features he would like to see.

- Native cloning across major releases could reduce migration work. Mudd described this as a wish, not a procedure his team had used to complete the upgrade.

## [00:26:09](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1569) · Q&amp;A on mixed versions

![The reference slide remains on screen.](assets/0048.webp)

00:26:09 · The reference slide remains on screen.

- The audience asked about replication across versions and which names tooling should use. Mudd was supporting both names while weighing version-specific handling.

<a id="c21"></a>

## [00:28:05](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1685) · What automation hides

- Business priorities delayed the start. Once the version changed, routine monitoring queries exposed dependencies on old terminology.

> **Note author’s interpretation**
>
> Include scheduled jobs and monitoring queries in the inventory. A short trial can miss jobs that run less frequently.

## [00:30:15](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4#t=1815) · Questions still open at the end

- The final discussion established no immediate rollback path after the last cutover. An attendee also raised a grant replication issue.
- Mudd said it was too early to report problems the team had yet to encounter.

[Video frames · FOSDEM 2025](https://video.fosdem.org/2025/h1301/fosdem-2025-4711-upgrading-to-mysql-8-4-at-booking-com.mp4) · [CC BY 2.0 BE](https://creativecommons.org/licenses/by/2.0/be/)
