# product-blueprint

Use when: a whole product, or a redesign of one, is defined before it is built, so that an agent who never met the owner can build it.

The work is a short list of decisions, from the most general to the most concrete. The owner takes the decisions. You prepare each one, write it down, and make everything that follows from it. Drawing is cheap now. The owner's attention is what runs out, so show fewer things, never uglier things (Jorge, 2026-12-30).

One screen or flow inside an accepted product follows `$ALEGRESTACK/playbooks/design.md`. This playbook comes before it and calls it.

## The decisions

Copy this list to the project's start page, with a mark for each: closed (date, the owner's words), now, or later. Merge or split a row when the product asks for it, before the first review and not in the middle.

| Step | The owner decides | Looks at |
| --- | --- | --- |
| 1. What it is | What it is and for whom. What it does better than anything else | One paragraph, and short stories of real days |
| 2. What it does | What the first version does. What happens when money, people or missing data make it hard | One page grouped by story, then the hard cases as short stories. Never the whole list |
| 3. Where things go | What people come for, in order. What is always on screen, and how you move. Then, for each of the 5 to 7 main places: what comes first, and the one main action. Last, a walk through the whole product with ten errands | Options on the same screen, with the same real content. For the walk, a version that can be touched |
| 4. Its character | Who it is, in about four words, each with what it is not. How it talks. How it looks. Then one adjustment at a time. How it moves. How you recognize it outside | The same main place, finished, in two or three complete looks. Movement only on the device |
| 5. Every screen, finished | Each main place and main flow, one at a time | The finished thing, on the device |
| 6. The blueprint | Go | One flow, built from the blueprint by an agent who was not there |

The team alone takes everything else: the other screens, the components, every state, large text, both appearances, the languages. It brings the owner only what no pattern covers.

## How a decision is put

1. The question, in the owner's words, and what depends on it.
2. Two or three real options. For each: a picture, why yes, why no, and a product that does it.
3. Your pick, and what would change your mind.
4. The answer goes to the start page the same turn. Then the next question.

A question that needs no picture gets none. A first story, then the choice, when the owner cannot picture the situation.

## Rules

- **One decision in front of the owner.** Everything else waits, however finished it is. No second message until this one is answered.
- **Never take an owner's decision in silence.** A test with simulated people, a review or a deadline does not close it. If you had to assume one to go on, say so in the next message.
- **The question comes before the picture.** When the owner cannot say what is better, the picture answered several questions at once. Take it apart.
- **Hold everything else still.** Options for one decision share the content, the size and the finish.
- **A few places set the pattern.** Never ask for a review of every screen. A full set of screens is a checklist for the team.
- **What the owner loves early is evidence, not a decision.** Write down what was loved and in which step it counts.
- **A closed decision opens again for four reasons:** the need changed, a fact was missing, a real person failed with it, or the owner changed their mind. Say which one, what it touches and the smallest correction.

## The blueprint

One document for each step, in the words that closed it: what it is, features and rules, the map with each main place and its order, the character with the design system as running code, every screen with its states, and the plan with checks that can be run. Beside each screen, a picture, and a recording where it moves.

**It is complete when a fresh agent builds a flow it has never seen without one product question, and another agent finds the recording equal to the pictures and the rules.** Each question it asks is a hole. Fill it, and try another flow.

**Reply:** the step, how many decisions are closed, the one that is open with your pick, and what depends on it.

The order follows Jesse James Garrett's five planes (strategy, scope, structure, skeleton, surface) and Apple's session [Design foundations from idea to interface](https://developer.apple.com/videos/play/wwdc2025/359/): structure, navigation, content, then visual design. Ranking what people come for follows Gerry McGovern's [top tasks](https://alistapart.com/article/what-really-matters-focusing-on-top-tasks/).
