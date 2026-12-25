# Adopting Go on a live project

NAVER D2 Tech Talk · 도경태 and 김기훈, Samsung SDS · May 2017 To meet a deadline while learning Go, the team limited the switch to one module. Early reviews shared knowledge but made one person responsible for every merge. Stories took about three days to ship against an ACT average of two. The PM accepted that learning cost. The comparison does not show that Go was faster.

**Limits** Two days is the ACT average, not this team's pre-Go baseline. The clock also excludes the PM’s work clarifying stories before developers pick them up.

**Note author’s suggested check** Compare similar stories from initial planning to release. Separate time spent clarifying requirements from time waiting for review to see where work moved.

Evidence · [00:17:04](#c11) · [00:49:01](#c31) · [00:50:43](#c33)

- [00:25:42](#c16) Follow a commit through Jenkins tests and a binary swap on AWS.
- [00:49:01](#c31) Two days was the ACT average. This project took about three days per story.

## Team practices

## [00:00:00](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=0s) · One migration, two perspectives

![The agenda pairs stack selection with a developer’s comparison.](assets/0008.webp)

00:01:50 · The agenda pairs stack selection with a developer’s comparison.

- The speakers revisit one project from two roles.
- The PM had to win support and meet a deadline. Developers had to leave familiar Java tools behind.

## [00:02:55](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=175s) · How ACT shortened the feedback loop

![The slide pairs user research with short development cycles.](assets/0014.webp)

00:03:50 · The slide pairs user research with short development cycles.

- The team observed users and broke requirements into small stories.
- Frequent demonstrations fed user feedback into the next round of work.

## [00:04:41](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=281s) · Why put two people on one task?

![The diagram contrasts pair work with whole-team collaboration.](assets/0017.webp)

00:04:44 · The diagram contrasts pair work with whole-team collaboration.

- Pairing can appear to halve capacity on a task.
- Working together lets both people learn the code and its context. Product and design decisions also stayed within the team.

## [00:05:53](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=353s) · Validate the happy path first

![A diagram shows the ACT development cycle.](assets/0019.webp)

00:05:54 · A diagram shows the ACT development cycle.

- The team first built the main path a user would take through the product.
- Feedback from that demonstration shaped the details of the next iteration.

## [00:06:44](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=404s) · How three roles shared one team

![A triangle connects the PM, designer and developers.](assets/0022.webp)

00:06:46 · A triangle connects the PM, designer and developers.

- The designer discussed interactions and user reactions with the PM. Developers turned the story and screen design into working software.
- The speaker describes a role closer to deciding what to build than managing the schedule.

## Migration decision

## [00:08:28](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=508s) · What changed in one module

![The proposed stack lists Go, React and MariaDB.](assets/0036.webp)

00:09:15 · The proposed stack lists Go, React and MariaDB.

- For one module of an AI platform, the team replaced Spring 3 and Angular 2 with Go and React. It kept MariaDB.

> **Note author’s interpretation**
>
> One module limits the scope of the rollout, but it still changes two things. The UI moved to React at the same time. Track API latency separately from time spent building the UI before deciding which changes to carry over to the next module.

## [00:09:31](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=571s) · Which problem would Go solve?

![The PM lists questions about architecture, delivery speed and quality.](assets/0042.webp)

00:10:22 · The PM lists questions about architecture, delivery speed and quality.

- The first person to convince was the PM. Why change languages for something Java could already do?
- The decision had to account for delivery during the learning period as well as performance and quality.

## [00:12:49](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=769s) · Evidence from a previous API

![The speaker summarizes the perceived difficulty and performance of an earlier project.](assets/0048.webp)

00:13:08 · The speaker summarizes the perceived difficulty and performance of an earlier project.

- An earlier map API gave the PM some first-hand experience with Go.
- That experience made Go worth considering. It was not a benchmark for the new service.

## [00:14:14](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=854s) · Would speed convince the team?

![The slide describes the confidence the PM drew from the team.](assets/0054.webp)

00:14:14 · The slide describes the confidence the PM drew from the team.

- Knowing who would work on the project helped the PM decide to try Go.
- A generic speed claim was less persuasive to colleagues who could point to similar results in Java.

## [00:16:15](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=975s) · Making room for a new service

![The slide introduces the strangler pattern.](assets/0064.webp)

00:16:52 · The slide introduces the strangler pattern.

- Other stakeholders needed to understand how the new module could coexist with the existing system.
- The speaker describes gradually replacing pieces of functionality rather than switching everything over at once.

## Collaboration

<a id="c11"></a>

## [00:17:04](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1024s) · One reviewer for every merge

![The slide lists merge requests and reviews, then notes the growing burden on the person merging changes.](assets/0069.webp)

00:17:28 · The slide lists merge requests and reviews, then notes the growing burden on the person merging changes.

- At first only one person could merge into the development branch. Every change went through review.
- As the codebase grew, the single reviewer became a bottleneck.

> **Note author’s interpretation**
>
> A ten-minute review can hold up a morning change until evening if the reviewer checks once a day. Measure request to first response separately from first response to merge. If most of the delay comes before the first response, faster coding will do little for delivery.

## [00:19:09](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1149s) · When to bring everyone to one screen

![The slide reflects on having someone with prior experience in the team.](assets/0097.webp)

00:20:12 · The slide reflects on having someone with prior experience in the team.

- On a previous project the whole team shared one screen and rotated the keyboard every ten minutes.
- It helped resolve hard problems, but other work stopped. The speaker reserved it for short bursts.

> **Note author’s interpretation**
>
> A queue of finished changes and a design nobody knows how to implement both look like stalled work. Try adding a reviewer for the queue. For an unresolved design, a short group session may justify interrupting everyone else.

## Tooling and deployment

## [00:20:51](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1251s) · Routing and test doubles

![The testing slide names GoMock and MockGen.](assets/0101.webp)

00:21:56 · The testing slide names GoMock and MockGen.

- The team considered how much a framework should handle and what to assemble separately.
- Since tests were part of every change, the team also needed a way to generate test doubles for dependencies.

## [00:22:40](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1360s) · Did the team need an ORM?

![The speaker opens the GORM documentation.](assets/0103.webp)

00:22:41 · The speaker opens the GORM documentation.

- The developers debated how much database code to write themselves.
- For this project they wanted to work with objects and chose GORM.

## [00:23:34](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1414s) · Keeping dependencies consistent

![The slide shows the Glide package manager.](assets/0107.webp)

00:24:04 · The slide shows the Glide package manager.

- Differences between developer environments mattered more once several people shared the project.
- Glide was the team’s package manager at the time of this 2017 talk.

<a id="c16"></a>

## [00:25:42](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1542s) · From commit to AWS

![The diagram connects Git and Jenkins to the test, build and deployment steps on AWS.](assets/0111.webp)

00:25:50 · The diagram connects Git and Jenkins to the test, build and deployment steps on AWS.

- A commit triggered dependency updates and tests in Jenkins. The team could see coverage on a shared display.
- After the build, the pipeline stopped the service on AWS, copied the binary and restarted it.

## Java vs Go

## [00:27:16](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1636s) · Why Java was the default

![Spring Boot, Spring Cloud and Spring Data JPA appear together.](assets/0121.webp)

00:28:08 · Spring Boot, Spring Cloud and Spring Data JPA appear together.

- The developers and neighboring teams already knew Java and its ecosystem.
- Adopting Go meant relearning conventions and framework choices along with syntax.

## [00:30:42](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1842s) · Functions and structs

![A function returns two values alongside a method on a struct.](assets/0132.webp)

00:33:13 · A function returns two values alongside a method on a struct.

- The walkthrough moves from declarations and loops to returning several values from a function.
- A receiver identifies the type a method belongs to.

## [00:34:11](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2051s) · Which fields can another package see?

![Java access modifiers appear beside Go field names.](assets/0134.webp)

00:34:12 · Java access modifiers appear beside Go field names.

- Go uses an initial capital to export a name from a package.
- The example puts exported and unexported fields on the same struct.

## [00:35:35](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2135s) · Let the formatter settle the argument

![The same loop appears before and after go fmt.](assets/0147.webp)

00:36:44 · The same loop appears before and after go fmt.

- The speaker shows a one-line loop reformatted across multiple lines. Reviewers could spend less time debating spaces and line breaks.

## [00:37:00](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2220s) · Building for another target

![The build command sets GOOS and GOARCH.](assets/0149.webp)

00:37:01 · The build command sets GOOS and GOARCH.

- The example selects an operating system and CPU architecture for the resulting binary.
- The speaker then explains how imports worked in the GOPATH setup used at the time.

## [00:38:33](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2313s) · Declaring the relationship in Java

![The class declaration includes implements Duck.](assets/0153.webp)

00:38:34 · The class declaration includes implements Duck.

- The interface defines the behavior and the class declares that it implements Duck.
- This explicit relationship sets up the comparison with Go.

## [00:39:27](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2367s) · What makes a Duck in Go?

![The example shows a Duck interface, a DonaldDuck struct and a Quack method.](assets/0155.webp)

00:39:28 · The example shows a Duck interface, a DonaldDuck struct and a Quack method.

- In the Java version the class explicitly declares the interface it implements.
- In Go, DonaldDuck has the Quack method required by Duck. It can be assigned to a Duck variable without an implements declaration.

> **Note author’s interpretation**
>
> If a caller only reads from a store, it can define a one-method interface for that read. The test double then needs no write or delete methods. In the API test later in the talk, count how many methods the caller actually needs to replace.

## Testing and APIs

## [00:40:46](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2446s) · Starting concurrent work

![A Java thread appears above a Go call.](assets/0162.webp)

00:40:46 · A Java thread appears above a Go call.

- Two snippets run the same print operation concurrently.
- The Go version prefixes a function call with go to start a goroutine.

## [00:41:06](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2466s) · Writing a small unit test

![The slide pairs an addition function with its test.](assets/0164.webp)

00:41:06 · The slide pairs an addition function with its test.

- The test calls the function and compares the result with the expected sum.
- A mismatch is reported as a test error.

## [00:41:29](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2489s) · Reading the test output

![The terminal shows a test name and PASS.](assets/0166.webp)

00:41:30 · The terminal shows a test name and PASS.

- Verbose output shows which test ran.
- The coverage option also reports how much of the code the tests exercised.

## [00:41:47](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2507s) · One REST endpoint in two languages

![A Spring controller appears above a Go handler.](assets/0169.webp)

00:41:51 · A Spring controller appears above a Go handler.

- Spring maps a request on the controller and injects its dependencies.
- The Go example registers the route with Gorilla Mux and connects it to a handler function.

## [00:42:40](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2560s) · How much of a service needs mocking?

![The slide compares API tests in Spring and Go.](assets/0171.webp)

00:42:41 · The slide compares API tests in Spring and Go.

- The Spring test configures the test environment and stubs dependency responses.
- The Go test double only needs to satisfy the interface the caller uses.

> **Note author’s interpretation**
>
> A fake returning an empty result can test how the handler responds. It cannot tell you whether the real query selected the right rows. Decide which failure you need to catch before removing an integration test.

## [00:43:47](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2627s) · Where Go was already in use

![Docker, Kubernetes, etcd and InfluxDB appear on the slide.](assets/0176.webp)

00:44:18 · Docker, Kubernetes, etcd and InfluxDB appear on the slide.

- The speaker looks beyond the language rankings of the time to projects already using Go.
- Several examples come from container tooling and infrastructure.

## Results and limits

## [00:46:10](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2770s) · How learning changed team dynamics

![The slide lists changes that were hard to measure.](assets/0181.webp)

00:46:40 · The slide lists changes that were hard to measure.

- The PM recalls people sharing what they learned and motivating one another.
- Keeping up with an unfamiliar stack also created pressure to keep studying.

<a id="c31"></a>

## [00:49:01](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2941s) · Why the slide says two days and the speaker says three

![The chart title gives the ACT average as two days.](assets/0185.webp)

00:49:08 · The chart title gives the ACT average as two days.

- Lead time ran from picking up a user story to releasing it. A major UI change was one reason for a spike.
- The speaker considered roughly three days reasonable given the learning curve. These figures do not establish a speedup from adopting Go.

> **Note author’s interpretation**
>
> Reading this as a rise from two days to three changes the comparison. Two days was never established as this team’s Java baseline. To estimate switching costs, compare similar stories from the same team and flag the ones that also involved a UI redesign.

## [00:49:45](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2985s) · Throughput and test coverage

![The slide gives an ACT average coverage of 88%.](assets/0191.webp)

00:50:01 · The slide gives an ACT average coverage of 88%.

- The speaker tracked test coverage alongside a rise in throughput.
- Reported coverage at the time was 93% for React and 100% for Go. Executing a line does not guarantee that it behaves correctly.

<a id="c33"></a>

## [00:50:43](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=3043s) · Why the stories got more detailed

![A work board illustrates the discussion of user stories.](assets/0197.webp)

00:50:44 · A work board illustrates the discussion of user stories.

- The PM wrote more precise stories so developers would not have to decipher requirements while learning a new stack.
- The closing recommendation is to decide as a team whether a technology should replace or complement an existing one.

> **Note author’s interpretation**
>
> The clock starts when a developer picks up a story. Time the PM spent clarifying it beforehand falls outside that window. At the next retrospective, compare preparation time with the number of questions that interrupted implementation. A shorter development cycle may have moved work upstream.

## Q&amp;A

## [00:52:14](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=3134s) · Q&amp;A · Would they choose Go again?

![The presentation switches to questions from the audience.](assets/0205.webp)

00:52:27 · The presentation switches to questions from the audience.

- The speakers recall testing difficulties when React and jQuery followed different lifecycles.
- Asked whether they would pick Go again, they considered the architecture and the team’s experience.
- One answer favored familiar Java for a critical monolith while leaving room for other languages in separate services.
