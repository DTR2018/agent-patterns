# Keeping Pace: Leading Engineering Teams When Agents Write the Code

This essay was written by Marcus Webb, Vice President of Engineering at the fictional Brightline Consulting, in December 2026. Brightline is a 140-person services firm with three teams: Cloud Platform, Data Engineering, and Application Modernization.

Webb starts by admitting he had not published anything for about a year. He spent that time building with coding agents on nights and weekends and rethinking how his teams work during the day.

He first tried writing his own agent harness, a tool called Trellis that split each task into a fixed sequence of planning, coding and review steps. After four months he stopped using it, because newer models did better work with less structure and Trellis mostly added delay and cost.

His current setup uses one supervising agent that hands tasks to several coding agents running in parallel. He describes his own role as setting goals and checking results, not writing code line by line.

His main finding as a builder is that capable models do worse when a harness forces them through a rigid process. A short description of the goal and a light touch work better than detailed step-by-step instructions.

Webb lists five areas where agents still need an engineer's judgment: understanding how a distributed system fits together, gathering the right context before work starts, designing a good user experience, balancing several competing goals, and noticing when the work has drifted away from the original specification.

Specification drift is the problem he sees most often. On long tasks, agents tend to keep building on their own earlier output instead of rereading the requirements, and the drift gets worse when the conversation history has to be shortened to fit.

On the management side, Webb rewrote Brightline's engineer reviews in February 2026. Performance is now judged mainly by customer satisfaction, where an engineer's customers are their manager, their coworkers, and the clients they are assigned to.

He says the change was uncomfortable at first because it measures outcomes rather than effort. Six months later, Brightline's internal survey showed team morale up from 3.4 to 4.1 out of 5, and client renewal rates rose from 82% to 90%.

Hiring changed in the same direction. Brightline still tests technical skill, but interviews now put more weight on reliability, clear communication, and taking initiative, because those traits decide whether a client wants to keep working with an engineer.

Webb expected demand for infrastructure work to fall once agents could write it. Instead it grew. Clients are moving between clouds, setting up GPU clusters, and replacing expensive hosted services with open-source tools that are now cheap enough to run themselves.

One client replaced a monitoring service that cost $850,000 a year with an open-source stack that Brightline now operates for them for about $200,000 a year. Webb calls this a shift from renting software to owning it, and says it is the fastest-growing part of Brightline's business.

He believes traditional sprint planning no longer fits. When an agent can build a working prototype in a week, breaking work into small stories and estimating each one costs more than it saves. Brightline now assigns each engineer a workstream, with the boundaries between workstreams agreed up front.

For quality, Brightline requires engineers to agree on the system design, the interfaces, and a thorough test suite before agents start building. After that, any change to an existing test needs a human's approval and a written reason. Human code review is still required, but Webb expects agent reviews to replace most of it within two years.

Webb ends on a mixed note. He enjoys the work more than ever, but he describes the pace as a roller coaster that keeps speeding up. He believes people who can direct agents well are more valuable than ever today, and says he is not sure that will still be true in five years.
