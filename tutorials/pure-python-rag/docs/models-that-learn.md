# Models That Learn: A Second Look at the General Methods Lesson

This essay was written by Priya Nandakumar, a research engineer at the fictional Harbor Labs, in November 2026. It argues that AI research keeps relearning the same lesson at higher and higher levels.

The lesson is simple to state: general methods that make use of more computation eventually beat clever, hand-built solutions, because computation keeps getting cheaper while human effort does not. Researchers tend to forget it because they overestimate how well they understand the problems they are solving.

The first round of the lesson, in 2022 and 2023, was pretraining. Large models trained on broad data could do many tasks, but getting useful work out of them still took careful prompt writing and hand-built workflows.

The second round, in 2024 and 2025, applied the lesson to reasoning. Instead of writing step-by-step prompts, labs let models spend more computation while answering and trained them with reinforcement learning. Behaviors such as checking their own work and backing up after a mistake were learned rather than scripted.

The third round, in 2025 and 2026, applied it to agents. Rather than giving a model dozens of narrow tools and a long rulebook, teams gave it the ability to write and run code and let it work out its own approach. Harbor Labs cut one internal agent's instructions from 650 lines to 40 lines and saw its task success rate rise from 61% to 78%.

Nandakumar's warning is that the field is now making the same mistake one level higher. Most training still depends on people choosing which skills a model lacks, building practice environments for those skills, and designing rewards by hand.

That approach works well for narrow skills, but it does not scale with computation. Its limits are how quickly people can build good practice environments, and how well they can guess which skills will matter next.

Her proposal is to focus on building the best possible student rather than the most knowledgeable expert. What matters most, she argues, is not how good a model already is at a subject, but how quickly it improves at something it is bad at.

She lists six abilities that a good student model needs: noticing its own gaps, building fair tests for itself, estimating how long work will take, planning what to practice next, drawing the right lesson from a failure, and knowing when to stop exploring.

Estimating time is the ability she singles out as most neglected. Models often give estimates in human working days for tasks that take them minutes, or promise a quick fix for work that takes hours, which makes planning around them difficult.

Harbor Labs measures learning ability with an internal benchmark called Second Attempt. A model tries a set of 400 unfamiliar tasks, reviews its own failures without any retraining, and then tries again. The score is the improvement between the first and second attempt.

On Second Attempt, Harbor Labs' own model, Lumen-3, improved by 22 percentage points between attempts, compared with 9 points for the previous version, Lumen-2. Nandakumar notes that Lumen-3 still makes basic mistakes on some simple tasks.

She also found that Lumen-3 was better than earlier models at sorting through conflicting research notes. When given twenty summaries from helper agents, it was more likely to discard outdated ones and combine the rest into a single plan.

Nandakumar is careful to say that none of this means a model is improving itself on its own. She describes the results as early signs that models are becoming better learners, which is a precondition for that kind of self-improvement.

Her conclusion is that better student models will make better research assistants, and better research assistants will help build even better students. She calls this loop the second-order version of the general methods lesson.
