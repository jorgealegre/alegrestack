# Apple's design course, by subject

241 rules from 35 of Apple's own design sessions, in our words, each with its reason, the minute that supports it and a check that can be answered with yes or no. Agents of two companies read every row against the transcripts, and the second one corrected what said more than the session does. They are Apple's advice for its own platforms, some of it older than today's system. A product may break one on purpose. Then the decision says which and why.

They live in [apple.tsv](apple.tsv), one per line: subject, rule, why, check, session, minute. Take the subjects your decision touches and leave the rest closed:

```sh
awk -F'\t' '$1=="navigation" || $1=="iphone-duo" {print "- " $2 " CHECK: " $4 " [" $5 " " $6 "]"}' "$ALEGRESTACK/skills/product-blueprint/references/apple.tsv"
```

The session's page is `https://developer.apple.com/videos/play/` and its name in the file.

| Part of the road | Subjects |
| --- | --- |
| Structure | `purpose` (7), `features` (9), `structure` (11) |
| Navigation | `navigation` (18), `iphone-duo` (11) |
| Content | `content` (14), `input` (15), `data` (10), `first-time` (14) |
| Look | `look` (18), `identity` (15), `words` (23), `motion` (13), `touch-and-sound` (10) |
| Always | `for-everyone` (13), `system-surfaces` (5) |
| How we work | `prototyping` (21), `showing-work` (14) |

## Use it

1. **Before drawing,** read the rules of the subject and pick the three that decide this screen. Write them in the brief.
2. **Before showing,** answer the checks that apply, each from what can prove it: a picture for what is seen, the running screen for what is touched, a real phone for what is felt or heard. A no is fixed or explained.
3. **To the owner,** bring one lesson, the one that decides, with a link to its session and minute.

The principles behind the rules, in Apple's order: purpose, agency, responsibility, familiarity, flexibility, simplicity, craft, delight. They are explained in the [Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/design-principles). When a component is in doubt, its page there wins over a session, because sessions grow old.

## The sessions

The number is how much an owner who is new to design should watch it, out of 5.

| | Session | What it teaches | Best minutes |
| --- | --- | --- | --- |
| 5 | [Create UI prototypes using agents in Xcode](https://developer.apple.com/videos/play/wwdc2026/227/) (WWDC2026) | How Apple’s prototypers work with agents: many versions, mix the best pieces, fill them with real content, tune with a panel. | 2:33 to 10:37, then 12:56 to 17:43 |
| 5 | [Design an effective chart](https://developer.apple.com/videos/play/wwdc2022/110340/) (WWDC2022) | How to design one chart step by step: its question, shape, scale, title, touch and color. | 1:31 to 16:13, then 20:01 to 23:03 |
| 5 | [Design foundations from idea to interface](https://developer.apple.com/videos/play/wwdc2025/359/) (WWDC2025) | It walks one weak app into a good one by fixing its parts, its moves, its content and then its looks. | 1:41 to 7:52, then 13:15 to 16:20 |
| 5 | [Designing Fluid Interfaces](https://developer.apple.com/videos/play/wwdc2018/803/) (WWDC2018) | How to make touch and motion feel like part of your own body: instant, interruptible, consistent in space and aware of how hard you threw. | 5:00 to 16:26, then 35:38 to 38:38 and 43:58 to 45:30 |
| 5 | [Discoverable design](https://developer.apple.com/videos/play/wwdc2021/10126/) (WWDC2021) | How to make features and content findable without a tutorial, by ranking them and using words, hints, gestures and grouping. | 3:12 to 16:56 |
| 5 | [Essential Design Principles](https://developer.apple.com/videos/play/wwdc2017/802/) (WWDC2017) | The basic ideas for judging any screen: knowing where you are, getting a response, seeing what matters, matching what people expect, placing controls well and hiding complexity. | 8:14 to 27:18, then 31:07 to 51:35 |
| 5 | [Explore navigation design for iOS](https://developer.apple.com/videos/play/wwdc2022/10001/) (WWDC2022) | It teaches what earns a tab, when the next screen slides in and when a sheet rises from the bottom. | 3:54 to 11:36, then 13:06 to 23:01 |
| 5 | [Iterative UI Design](https://developer.apple.com/videos/play/wwdc2016/805/) (WWDC2016) | How to go from a list of ideas to a screen and a flow by setting goals, drawing many versions and judging them honestly. | 4:20 to 12:06, then 23:02 to 39:09 |
| 5 | [Presenting Design Work](https://developer.apple.com/videos/play/wwdc2018/811/) (WWDC2018) | How to put a design in front of people who must decide: context first, their last feedback, one problem in one sentence, reasons. | 2:36 to 13:58 |
| 5 | [Prototyping: Fake It Till You Make It](https://developer.apple.com/videos/play/wwdc2014/223/) (WWDC2014) | How to test an app with fake pictures, then fake motion, then fake touch, before building anything real. | 5:35 to 11:47, 20:19 to 30:25, 42:00 to 44:17 |
| 5 | [The Life of a Button](https://developer.apple.com/videos/play/wwdc2018/804/) (WWDC2018) | How much there is to decide in one button: its words, look, place, response before, during and after a touch, and sound. | 5:06 to 19:32 |
| 5 | [Writing for interfaces](https://developer.apple.com/videos/play/wwdc2022/10037/) (WWDC2022) | Words are part of the design: decide what each screen is for, then write its headline, buttons, alerts, errors and empty states. | 3:18 to 7:11, then 13:19 to 17:56 |
| 4 | [60-Second Prototyping](https://developer.apple.com/videos/play/wwdc2017/818/) (WWDC2017) | A rough prototype made in minutes, tried on a real task, shows what to change and what you do not yet know. | 4:07 to 9:33 |
| 4 | [Communicate your brand identity on iOS](https://developer.apple.com/videos/play/wwdc2026/251/) (WWDC2026) | It shows where an app can have its own face and where it should look like any iPhone app. | 2:24 to 6:59, then 9:17 to 10:48 |
| 4 | [Design app experiences with charts](https://developer.apple.com/videos/play/wwdc2022/110342/) (WWDC2022) | Where charts belong in an app, how a small one opens into a big one, and how several charts stay easy to tell apart. | 3:57 to 8:32, then 10:05 to 12:27 |
| 4 | [Design for iPhone Duo](https://developer.apple.com/videos/play/tech-talks/111466/) (Tech Talks) | It shows how an app should be laid out when the folding iPhone is closed, open, half folded or split. | 0:53 to 2:24, then 5:27 to 9:20 |
| 4 | [Design with SwiftUI (Meet with Apple)](https://developer.apple.com/videos/play/meet-with-apple/270/) (Meet with Apple) | How to shape an iPhone app with standard parts: a few tabs, clear actions, the right layout and restrained color and type. | 1:34 to 12:27, then 17:56 to 18:42 |
| 4 | [Intentional Design](https://developer.apple.com/videos/play/wwdc2018/802/) (WWDC2018) | How to decide what an app should be by knowing one real person's deeper problem, cutting hard, and naming things directly. | 3:36 to 22:40, then 30:22 to 33:24 |
| 4 | [Love at First Launch](https://developer.apple.com/videos/play/wwdc2017/816/) (WWDC2017) | Let people use the real thing on first open, teach by doing, and ask for data only when its use is obvious. | 3:26 to 10:13 |
| 4 | [Make a big impact with small writing changes](https://developer.apple.com/videos/play/wwdc2025/404/) (WWDC2025) | Four cheap edits to any screen's text: cut filler, say things once, put the benefit first, keep a word list. | 4:01 to 11:43 |
| 4 | [Principles of great design](https://developer.apple.com/videos/play/wwdc2026/250/) (WWDC2026) | It gives the questions of value, control, trust, habit and care to hold any design against. | 0:07 to 5:30, then 11:39 to 13:58 |
| 3 | [Add personality to your app through UX writing](https://developer.apple.com/videos/play/wwdc2024/10140/) (WWDC2024) | How to give an app one recognisable way of talking, and how to adjust it for good news, bad news and first meetings. | 6:21 to 8:39, then 15:37 to 19:24 |
| 3 | [Craft clear names for features and labels in your app](https://developer.apple.com/videos/play/wwdc2026/290/) (WWDC2026) | How to choose a name for a feature, plan or number that people understand and trust, and how to test it. | 2:24 to 9:23 |
| 3 | [Design with SwiftUI](https://developer.apple.com/videos/play/wwdc2023/10115/) (WWDC2023) | A working design on the real device, fed with real data, shows problems that still pictures hide. | 6:15 to 8:34, then 11:39 to 16:19 |
| 3 | [Get to know the new design system](https://developer.apple.com/videos/play/wwdc2025/356/) (WWDC2025) | It explains how shapes, bars, buttons and sheets should behave in Apple's current glass style. | 4:44 to 10:52, then 15:32 to 16:17 |
| 3 | [Practice audio haptic design](https://developer.apple.com/videos/play/wwdc2021/10278/) (WWDC2021) | Sound and vibration should have a visible cause, match what you see and be kept for moments that matter. | 2:34 to 4:51, then 7:10 to 10:15 |
| 3 | [Principles of inclusive app design](https://developer.apple.com/videos/play/wwdc2025/316/) (WWDC2025) | Give people more than one way to take in and enter information, and let them shape the screen to their needs. | 8:34 to 13:57 |
| 2 | [Design interactive snippets](https://developer.apple.com/videos/play/wwdc2025/281/) (WWDC2025) | It shows how to design the small card with buttons that appears over other apps from Siri, search or Shortcuts. | 1:40 to 6:21 |
| 2 | [Design intuitive search experiences](https://developer.apple.com/videos/play/wwdc2026/292/) (WWDC2026) | Where search should live on each screen size and how it should behave before, during and after typing. | 3:16 to 7:53, then 10:10 to 14:48 |
| 2 | [Enhance your UI animations and transitions](https://developer.apple.com/videos/play/wwdc2024/10145/) (WWDC2024) | A tapped tile can grow into its screen and be dragged back at any time; most of the rest is code. | 0:53 to 2:29 |
| 2 | [Raise the bar with iPhone Duo](https://developer.apple.com/videos/play/tech-talks/111462/) (Tech Talks) | How tabs and buttons move to the side of the closed folding iPhone, and what stays when there is no room. | 0:51 to 5:23 |
| 2 | [Say hello to the new look of app icons](https://developer.apple.com/videos/play/wwdc2025/220/) (WWDC2025) | It shows how to draw an app icon as a few simple flat layers that the system turns into glass. | 5:29 to 10:57 |
| 2 | [Strike a pose with adaptive layouts on iPhone Duo](https://developer.apple.com/videos/play/tech-talks/111463/) (Tech Talks) | It teaches what should move, and where, when the fold or a camera gets in the way. | 0:49 to 6:12 |
| 2 | [The Qualities of Great Design](https://developer.apple.com/videos/play/wwdc2018/801/) (WWDC2018) | Good design comes from care for the people using it, shown in small details, simplicity and testing with real people. | 23:18 to 30:09, then 36:16 to 45:25 |
| 1 | [Compose advanced graphics effects with SwiftUI](https://developer.apple.com/videos/play/wwdc2026/322/) (WWDC2026) | A rich screen is built from simple layers fed by data you already have; most of the rest is shader code. | 1:40 to 3:58, then 12:24 to 13:10 |
