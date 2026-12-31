---
name: product-blueprint
description: Use when a whole product, or a redesign of one, goes from an idea to a finished design that another agent can build. Load it before every decision put to the owner. It holds the order of the decisions, how to put one with its context, Apple's design course by subject, and what each finished screen must say.
---

# From an idea to a blueprint

The work is a short list of decisions, from the most general to the most concrete. The owner takes them. You prepare each one, write it down, and make everything that follows from it. Drawing is cheap now. The owner's attention is what runs out, so show fewer things, and make them look finished (Jorge, 2026-12-30).

One screen or flow inside an accepted product follows `$ALEGRESTACK/playbooks/design.md`. For a whole product, its steps run inside the parts below: requirements and facts in Structure, the flow in Navigation and Content, references and looks in Look, review and build in Every screen. Prototypes come as soon as a decision needs one, on the features that are already confirmed.

## The road

The middle of the road is Apple's session [Design foundations from idea to interface](https://developer.apple.com/videos/play/wwdc2025/359/), nineteen minutes that an owner who is not a designer can watch: structure, navigation, content, look. Name the parts that way to the owner. Copy the decisions to one start page in the project's own record (make it if there is none), with a mark for each: closed (date, the owner's words), now, or later. Merge, split or move a row when the product or the owner asks for it, and say why. An owner who needs to see something finished may choose the look on the first main screen, before the content of the others.

| Part | The owner decides | Looks at |
| --- | --- | --- |
| Structure | What it is and for whom. What the first version does. What happens when money, people or missing data make it hard. What people come for, in order | A paragraph, short stories of real days, one page grouped by story. Never the whole list |
| Navigation | What is always on screen, and how you get around | The same main screen, moved through in two or three ways |
| Content | For each main place, as many as the errands need: what comes first, second and third, and the one main action. Last, a walk through the whole product with its most common errands | Options on one screen with the same real content. For the walk, a version that can be touched |
| Look | Who it is, in about four words, each with what it is not. How it talks, looks and moves. How you recognize it outside | Many looks on one screen, then a mix, then one adjustment at a time. Where touch matters, the gestures and vibrations of that same screen come next, on the device, so that every later screen arrives with both |
| Every screen | Each main place and main flow, finished, one at a time | The finished thing, on the device |
| The blueprint | Go | One flow, built from the blueprint by an agent who was not there |

The team alone takes everything else: the other screens, the components, every state, large text, both appearances, the languages. It brings the owner only what no pattern covers.

## Put a decision, context first

You are much further along the road than the owner, and you forget it. Before you write, answer the questions the owner would ask: why this, why now, what does it touch? A decision is one page, in this order:

1. **Where we are.** The part of the road, what the last answer was, and what it changed in the design. An answer that changed nothing visible looks ignored.
2. **What this is about.** Two or three sentences for someone who has not thought about it since the last message: the situation, in the first person or in the owner's own words, and what is still open. Say the problem in one sentence.
3. **Two or three real options.** Words for a question of scope, still pictures for a layout, something to touch when the behavior decides. They share the screen and the real content. For each: what it is in one sentence, why yes, why not, and, where one exists, a known product that does it, checked today and not from memory.
4. **What you left out,** with a line of reason each, above all what the owner asked about.
5. **Your pick,** after the options so they can try them first, with the reason and what would change your mind.
6. **Your questions.** The one choice, and with it the few facts that only the owner knows and that the next steps need, each with why you ask. Open questions about a real moment ("the last time you opened it, where were you?") bring more than a choice between names.

Say all of it in few words: the picture first, then one line for each reason. What does not fit stays in the decision's folder. An owner who comes back after a day reads the picture and one sentence.

The answer goes to the start page the same turn.

## What you show looks finished

A prototype answers one question and may fake everything else. What shows still looks like the product: real content, real type, the device in the owner's hand with its own bars, one thing that works well enough to be worth repeating. A gray sketch of everything is a checklist for the team.

For how it looks, work the way Apple's prototypers do ([Create UI prototypes using agents](https://developer.apple.com/videos/play/wwdc2026/227/)):

- **Go wide.** Many versions of one screen, from makers who do not see each other, each with a name.
- **Remix.** The owner says what they like in each, not which one wins. Mix those pieces, and repeat until the answer stops changing.
- **Live in it.** Long names, an empty first day, far too many of something, a bad photo.
- **Tune.** When a few values must feel right, a small panel to change them on the running screen can be faster than ten more versions.

## Load these, by name

| When | Load |
| --- | --- |
| At the start, and for navigation and content | `$ALEGRESTACK/skills/design-direction/SKILL.md` |
| Before every decision | [Apple's course, by subject](references/apple.md): only the subjects this decision touches. Take one lesson to the owner, with its session and minute |
| A new screen or a new look | `$ALEGRESTACK/skills/second-opinion/SKILL.md`: a maker from each company, apart |
| Before anything designed reaches the owner | `$ALEGRESTACK/skills/design-review/SKILL.md` |
| A screen is accepted | [The sheet of a screen](references/screen-sheet.md) |

Use the host's skill tool where it has one and accepts the skill, so that the owner can see which ones are at work. Otherwise read the file. Either way, the message that shows a design names them in one line.

## Rules

- **One decision in front of the owner.** Nothing else is shown, however finished it is, and no second message goes out until this one is answered. Work that survives either answer goes on behind.
- **Never take an owner's decision in silence.** A test with simulated people, a review or a deadline does not close it. If you had to assume one to go on, say so in the next message.
- **The question comes before the picture.** When the owner cannot say what is better, the picture answered several questions at once. Take it apart.
- **Hold everything else still.** Options for one decision share the content, the size and the finish.
- **A few places set the pattern.** Never ask for a review of every screen.
- **One thing fills each screen.** There is one main thing to do on it, and the rest waits one clear step away. This is not a limit on the number of controls. Whatever can be dragged can also be touched, because a gesture is invisible.
- **A glance first.** People do not read. Before the owner sees a screen, give it to about six fresh agents with no explanation: a blurred picture, as in a look of three seconds, then the sharp one. Ask what the screen is, what the largest thing on it means, what they would touch first and what they misread. Fix what two of them get wrong, and try once more. They find misreadings, never preferences.
- **What the owner loves early is evidence, not a decision.** Write down what was loved and in which part it counts.
- **A closed decision opens again for four reasons:** the need changed, a fact was missing, a real person failed with it, or the owner changed their mind. Say which one, what it touches and the smallest correction.

## From a closed decision to the blueprint

1. **The map is the checklist.** One line for each screen: its number, the features it serves, its states, its frame on the canvas, its sheet, and its mark: open, made, checked. Every feature of the first version has at least one line. Nothing is finished while a line is open.
2. **The owner's screens come first.** Each accepted main screen gets its running components, its frame and [its sheet](references/screen-sheet.md) before the next one starts.
3. **The team makes the others from them.** A screen that follows an accepted pattern is closed by a reader from the other company with the sheet's checks. One that no pattern covers goes to the owner as a decision.
4. **One canvas** that the owner opens by a link holds the design system, the screens and their sheets. It opens with the first finished main screen and grows with each decision, because an empty frame teaches nobody anything. Before the first private screen goes up, have the owner's yes to that home. Choose it by three things: it opens well on their phone, they can leave a comment on a screen, and agents can read and change it without running out of calls. Its pictures come from the running components, so nothing is drawn twice.
5. **One page to hand over.** The start page becomes the door for a fresh agent: the approved version, the map, where the components live, the rules, the order to build in, the checks that can be run, and what the owner's go allows.

**It is complete when every line of the map is checked, a fresh agent builds a flow it has never seen without one product question, and another agent finds the recording equal to the pictures and the rules.** Each question it asks is a hole. Fill it, and try another flow, with a rare one among them.

**Reply:** where we are on the road, what the last answer changed, the one decision that is open with your pick, and what depends on it.

The order also follows Jesse James Garrett's five planes (strategy, scope, structure, skeleton, surface). Ranking what people come for follows Gerry McGovern's [top tasks](https://alistapart.com/article/what-really-matters-focusing-on-top-tasks/). How a decision is put follows Apple's [Presenting Design Work](https://developer.apple.com/videos/play/wwdc2018/811/).
