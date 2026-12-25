# Adopting Go on a live project

NAVER D2 Tech Talk · 도경태 and 김기훈, Samsung SDS · May 2017 How did a Java team learn Go while shipping on a deadline? Seven moments from the talk trace changes to code review, deployment and the way the team evaluated its learning curve. Timestamps open the original Korean recording.

- [00:25:42](#c4) Follow a commit through Jenkins tests and a binary swap on AWS.
- [00:49:01](#c7) Two days was the ACT average. This project took about three days per story.

## [00:00:00](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=0s) · Learning a language on a deadline

![A triangle connects the product manager, designer and developers on an ACT team.](assets/0018.webp)

00:06:46 · A triangle connects the product manager, designer and developers on an ACT team.

- The Agile Core Team \(ACT\) at Samsung SDS worked in pairs and shipped in short cycles.
- Learning a language together raised a practical question. How would the team keep delivering while it learned?

## [00:08:28](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=508s) · What changed in one module

![The proposed stack lists Go, React and MariaDB.](assets/0028.webp)

00:08:41 · The proposed stack lists Go, React and MariaDB.

- For one module of an AI platform, the team replaced Spring 3 and Angular 2 with Go and React. It kept MariaDB.
- The PM first had to identify the pain point and explain why the proposed architecture would address it.

## [00:17:04](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1024s) · One reviewer for every merge

![The slide lists merge requests and reviews, then notes the growing burden on the person merging changes.](assets/0053.webp)

00:17:28 · The slide lists merge requests and reviews, then notes the growing burden on the person merging changes.

- At first only one person could merge into the development branch. Every change went through review.
- That became harder as the codebase grew. The speaker also described a technique from an earlier project for getting unstuck.
- The team shared one screen and rotated the keyboard every ten minutes. This helped with hard problems but reduced overall throughput.

<a id="c4"></a>

## [00:25:42](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1542s) · From commit to AWS

![The diagram connects Git and Jenkins to the test, build and deployment steps on AWS.](assets/0081.webp)

00:25:51 · The diagram connects Git and Jenkins to the test, build and deployment steps on AWS.

- In 2017 the team used Glide for dependencies and GoMock and MockGen for testing.
- A commit triggered dependency updates and tests in Jenkins. The team could see coverage on a shared display.
- After the build, the pipeline stopped the service on AWS, copied the binary and restarted it.

## [00:27:16](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=1636s) · Let the formatter settle the argument

![The same loop appears before and after go fmt.](assets/0107.webp)

00:36:46 · The same loop appears before and after go fmt.

- The developers knew Java and its Spring ecosystem. Moving to Go meant revisiting syntax and team conventions.
- The speaker shows a one-line loop reformatted across multiple lines. Reviewers could spend less time debating spaces and line breaks.

## [00:38:33](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2313s) · What makes a Duck in Go?

![The example shows a Duck interface, a DonaldDuck struct and a Quack method.](assets/0113.webp)

00:39:29 · The example shows a Duck interface, a DonaldDuck struct and a Quack method.

- In the Java version the class explicitly declares the interface it implements.
- In Go, DonaldDuck has the Quack method required by Duck. It can be assigned to a Duck variable without an implements declaration.

<a id="c7"></a>

## [00:49:01](https://www.youtube.com/watch?v=B5WKKyPkJxc&t=2941s) · Why the slide says two days and the speaker says three

![The chart title gives the ACT average as two days.](assets/0136.webp)

00:49:08 · The chart title gives the ACT average as two days.

- Lead time ran from picking up a user story to releasing it. A major UI change was one reason for a spike.
- The speaker considered roughly three days reasonable given the learning curve. These figures do not establish a speedup from adopting Go.
- The PM also wrote more detailed stories so developers learning the stack would have less guesswork about requirements.
