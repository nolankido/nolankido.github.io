# Current feedback and mechanical cross-check

Material commit: `caaddab821f9ac9031bd95186e74a869edefc4a4`.
Packet fingerprint: `163026b0631756d9aa017b93ffc3255720083ba22159d5f0a983fc914761c867`.
Prepared 2026-12-19 UTC. **Human review: pending.**

This key reproduces the current teaching feedback for inspection. It is not an independent human approval. Check the current prose against the recomputed card and ledger evidence below.

## Start-1

**Check**

Yes. Checking is free. Both checked, ending the round.

**Call**

No bet to call. Try checking for free.

**Bet 4 chips**

Betting costs 4. Try checking to pay nothing.

## Start-2

**Check**

You can’t check. Try calling to match the 4-chip bet.

**Fold**

Folding ends your hand. Try calling to stay in.

**Call 4 chips**

Yes. Calling matches the 4-chip bet.

## Start-3

**Add 2 chips**

That totals 4. Count up from 2 to 6.

**Add 4 chips**

Yes. 6 − 2 = 4 chips. Your blind counts.

Explain it back. When can you check? If you posted 2 and faced a raise to 9, how many more chips would you need to call?

Compare your explanation

Check when you owe nothing. Subtract only chips paid this round. Calling costs 9 − 2 = 7 chips. Is it worth paying? Price alone can’t tell you.

**Add 6 chips**

That totals 8. Subtract your 2 from 6 first.

One hand, two endings

The pot holds all bets. Win it when everyone else folds or you show the best five cards. Tied winners split it.

Replay decisions 1 and 2.

Your cards

- Deal · 3 chips in blinds

You put in 1 chip, your opponent puts in 2. These required bets are the blinds. You add 1. They check.

- Flop · 4 chips

Three shared cards give you two queens. Both check.

- Turn · 8 chips after the bet

Your opponent bets 4. What changes if you call?

You fold · Who wins?

Your opponent wins without showing cards. They collect the original 4, including your 2. Their unmatched 4 returns.

You call 4 · Deal the river

You match 4. The pot reaches 12 chips. Both check the last card.

Five shared cards Your cards Opponent’s cards

At showdown, you reveal your cards. Whose pair wins?

Compare the best five

You · Q Q J 8 5Opponent · 8 8 K Q 5

Queens beat eights despite the king. You collected 12 and paid 6, so you gained 6 chips.

Folding would surrender the better hand.

## L1-W

Your best five are Q-Q-J-8-3: a pair of queens. Calling adds 4 - 0 = 4 counters. You can fold, call 4 or make a legal raise; checking is unavailable. Having a pair does not choose an action for you.

## L1-A

Your best five are Q-Q-J-9-5, a pair of queens. A call adds 7 - 0 = 7. The 6 was paid preflop and does not pay for a flop bet. Facing this wager, you may fold, call 7 or make a legal raise; you cannot check.

Look for both parts in your explanation: five actual cards, and a payment counted on the current round. If you subtracted the earlier 6, reset the round's contribution to zero before counting again.

Snapshot repair: [first-decisions #chips-owed](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-decisions.html#L28); [readable exhibit](reference-text.md#ref-first-decisions-chips-owed). Live navigation: https://nolankido.com/poker/first-decisions/#chips-owed

### L1-A1 · Best five

Q-Q-J-9-5. Your queen pairs the queen on the flop.

### L1-A2 · Call price

7 chips. Your earlier 6 went in before the flop. You have paid zero this round.

### L1-A3 · Legal actions

No. Facing 7, you can fold, call or raise.

Can I explain which payments count toward a call this round?

Snapshot repair: [first-decisions #chips-owed](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-decisions.html#L28); [readable exhibit](reference-text.md#ref-first-decisions-chips-owed). Live navigation: https://nolankido.com/poker/first-decisions/#chips-owed

Can I tell when checking is allowed and what happens next?

Snapshot repair: [first-decisions #legal-actions](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-decisions.html#L17); [readable exhibit](reference-text.md#ref-first-decisions-legal-actions). Live navigation: https://nolankido.com/poker/first-decisions/#legal-actions

### Optional hints for the first attempt

Look for a rank that appears twice among your five cards. Then find the moment the flop was dealt.
Draw a line between preflop and the flop. On the flop side, subtract your payment from the bet. If you still owe chips, can you check?

## L1-R

Yes. There’s no flop bet to match. Your check ends this betting round, and the turn card comes out. The 6 you paid preflop stays in the pot.

### Lesson glossary

- **Counter** · A practice chip. The numbers in these hands count chips, with no money involved.
- **Pot** · All the chips players have put into this hand, including chips from players who folded.
- **Preflop** · The first betting round, before any shared cards appear.
- **Showdown** · When the remaining players compare hands to decide who wins or shares the pot.

## L2-W

You face an unraised big blind. A call would add 2 because you have paid zero. Both blinds still have decisions after your initial action; either may raise. Being on the button does not finish preflop. This description does not prescribe a call or a raise.

## L2-A

A call adds 6 - 1 = 5. The big blind still has an initial decision, and a raise could return action to you or the earlier players. The pot has already been raised and called, and you are in the small blind rather than on the button.

Your two cards did not change, but the earlier action, price and position did. If you reach a flop, the small blind acts before the other remaining seats in this six-player hand. The price alone does not settle whether to continue.

Snapshot repair: [starting-hand-decisions #position](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/starting-hand-decisions.html#L17); [readable exhibit](reference-text.md#ref-starting-hand-decisions-position). Live navigation: https://nolankido.com/poker/starting-hand-decisions/#position

### L2-A1 · Call price

5 chips. Your posted 1 counts toward the 6.

### L2-A2 · Next player

The big blind. Posting 2 was compulsory.

### L2-A3 · Same cards

You moved from the button to the small blind. A raise and a call came before you.

Can I name who still acts after me?

Snapshot repair: [starting-hand-decisions #position](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/starting-hand-decisions.html#L17); [readable exhibit](reference-text.md#ref-starting-hand-decisions-position). Live navigation: https://nolankido.com/poker/starting-hand-decisions/#position

Can I use the raise and my posted blind to price a call?

Snapshot repair: [starting-hand-decisions #price-and-action](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/starting-hand-decisions.html#L29); [readable exhibit](reference-text.md#ref-starting-hand-decisions-price-and-action). Live navigation: https://nolankido.com/poker/starting-hand-decisions/#price-and-action

### Optional hints for the first attempt

Find your seat on the map. Which chips went in before you saw your cards?
Count up from your posted blind to the raise total. Move clockwise from your seat to find anyone who hasn’t acted. Compare your position and the earlier action with the example.

## L2-R

Add 8 − 1 = 7. The big blind still acts after you.

### Lesson glossary

- **Blinds** · Required bets made before players see their cards. With blinds of 1/2, the small blind puts in 1 chip and the big blind puts in 2.
- **Post** · Put in a required payment. A posted blind counts toward that player’s preflop bet.
- **Ante** · A required contribution to the pot before play begins. It gives no credit toward a call.
- **Stack** · The chips a player still has available to bet.

## V1

1. A call costs 4 more counters. Your 1 counts on this round, so you owe 5 − 1. You cannot check while you owe chips.

2. The big blind still has a turn. If the big blind calls, everyone left has matched 5. You act first on the flop as the first remaining player clockwise from the button.

## L3-W

Your best five are T-T-A-7-2: a pair of tens with an ace kicker. There are four hearts, so you also have a heart-flush draw. You may check or bet because nothing is owed. The opponent's check does not tell you which private cards they hold.

## L3-A

Your best five are K-K-Q-8-3, a pair of kings with a queen kicker. Four spades give you a spade-flush draw. You may fold, call 5 or make a legal raise; you cannot check past the bet.

Another spade would complete a flush, but it would not guarantee a win. A stronger flush or another stronger hand can be possible, depending on the later board and opposing cards. Keep 'improves my hand' separate from 'wins the pot.'

Snapshot repair: [first-flop-decisions #made-and-drawing](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-flop-decisions.html#L5); [readable exhibit](reference-text.md#ref-first-flop-decisions-made-and-drawing). Live navigation: https://nolankido.com/poker/first-flop-decisions/#made-and-drawing

### L3-A1 · Made hand

K-K-Q-8-3. You have a pair of kings.

### L3-A2 · Draw

A flush. Two spades in your hand plus two on the board make four so far.

### L3-A3 · Legal actions

No. Your opponent bet 5. You can fold, call or raise.

### L3-A4 · Possible result

No. An opponent with the ace of spades and another spade could make a higher flush.

Can I name my hand now and count the cards still needed for a flush?

Snapshot repair: [first-flop-decisions #made-and-drawing](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-flop-decisions.html#L5); [readable exhibit](reference-text.md#ref-first-flop-decisions-made-and-drawing). Live navigation: https://nolankido.com/poker/first-flop-decisions/#made-and-drawing

Can I show how a helpful card could help my opponent more?

Snapshot repair: [first-flop-decisions #shared-improvement](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-flop-decisions.html#L28); [readable exhibit](reference-text.md#ref-first-flop-decisions-shared-improvement). Live navigation: https://nolankido.com/poker/first-flop-decisions/#shared-improvement

### Optional hints for the first attempt

Sort the cards by rank first, then by suit. What do you already have, and what would need another card?
Count how many spades you have toward a flush. Could an opponent hold a higher spade? Check whether there’s a bet to match before naming your options.

## L3-R

You still have a pair of kings. The king, queen and three of spades give you three spades. You need spades on both the turn and the river to make a flush.

### Lesson glossary

- **Rank** · The number or face of a card. A king of hearts and a king of clubs share a rank.
- **Suit** · Hearts, diamonds, clubs or spades. The symbol on each card shows its suit.
- **Heads-up** · Only two players are still in the hand, even if more players started it.
- **All-in** · A player has put all their remaining chips into the pot.

## L4-W

Your best five are J-J-T-8-5. The heart draw missed; you still have a pair of jacks. The bet makes the current pot 36. Calling adds 12 and makes 48, so 12 / 48 = 25% is the break-even share. It is not a measured chance that your hand wins.

## L4-A

Your best five are Q-Q-J-9-6. Four spades leave a missed flush draw and a pair of queens. The current pot is 48; your additional 12 makes 60. The break-even share is 12 / 60 = 20%.

The same bet of 12 has a different price because the earlier pot changed. You still need a justified model of the opponent's possible hands and their frequencies to estimate your pot share, including ties. The arithmetic alone does not show that calling is best.

Snapshot repair: [turn-and-river-decisions #catching-a-bluff](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/turn-and-river-decisions.html#L29); [readable exhibit](reference-text.md#ref-turn-and-river-decisions-catching-a-bluff). Live navigation: https://nolankido.com/poker/turn-and-river-decisions/#catching-a-bluff

### L4-A1 · Best five

Q-Q-J-9-6. Keep the pair and the three highest remaining ranks.

### L4-A2 · Flush draw

No. Four spades leave you one short. No cards remain.

### L4-A3 · Pot now

36 + 12 = 48 chips. Their bet counts.

### L4-A4 · Pot after calling

48 + 12 = 60 chips. Add your call once.

### L4-A5 · Break-even share

12 ÷ 60 = 20%. One fifth of the final pot returns your 12 chips.

### L4-A6 · Decision

Estimate which hands bet and how often. Compare your expected share, including ties, with the price.

What remains after the missed draw?

Snapshot repair: [turn-and-river-decisions #river-reset](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/turn-and-river-decisions.html#L12); [readable exhibit](reference-text.md#ref-turn-and-river-decisions-river-reset). Live navigation: https://nolankido.com/poker/turn-and-river-decisions/#river-reset

Why can’t the break-even price decide the call?

Snapshot repair: [turn-and-river-decisions #catching-a-bluff](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/turn-and-river-decisions.html#L29); [readable exhibit](reference-text.md#ref-turn-and-river-decisions-catching-a-bluff). Live navigation: https://nolankido.com/poker/turn-and-river-decisions/#catching-a-bluff

### Optional hints for the first attempt

Count the spades and check whether any shared cards are left to come. Then separate the chips already in the pot from the chips you would add.
Start with the pot before the bet. Add the opponent’s bet, then your call. Divide the call by that final total. What would you need to know about the opponent’s hands to use that price?

## L4-R

The pot is now 36 + 18 = 54. Calling adds 18, so the final pot is 72. You need 18 ÷ 72 = 25%. The price changed. Your actual chance of winning is still unknown.

### Lesson glossary

- **Break-even** · An average gain of zero over many repetitions. Here the comparison is calling versus folding at this decision.
- **Pot share** · The fraction of the final pot you receive. A two-way tie with equal claims gives each player half.
- **Fees** · Chips the game operator takes from the pot in some games. These examples use the full pot.
- **Side pot** · A separate pot for additional bets that an all-in player could not match. Only players who contributed to it and stayed in can win it.

## V2

1. You have a pair of eights and four hearts on the flop. Neither later card completes your flush. Your final five are 8-8-A-K-J.

2. Calling adds 15 to the 45 already in the pot. You need 15 out of 60, or 25%, to break even in chips. To estimate your share, you also need to know which hands bet and how often.

## L5-W

A is impossible: it reuses your ace of hearts. B is physically possible, but its frequency is unknown. C is also possible and makes three tens, which beat your pair. Checking therefore does not prove the opponent holds a weaker hand. None of these observations supplies probabilities.

## L5-A

A is impossible because you hold the king of spades. B and C reuse none of the known cards. B makes a pair of kings and beats your queens; C does not. A check is compatible with either legal holding.

Neither physical possibility nor one reveal establishes a frequency. Different models can allow the same observed hand. Say which cards and actions are known, then label any frequency as an assumption needing evidence.

Snapshot repair: [ranges-for-beginners #known-and-possible](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/ranges-for-beginners.html#L5); [readable exhibit](reference-text.md#ref-ranges-for-beginners-known-and-possible). Live navigation: https://nolankido.com/poker/ranges-for-beginners/#known-and-possible

### L5-A1 · Card check

A. You already hold the king of spades.

### L5-A2 · Stronger hand

B. Its pair of kings beats queens. C has no pair.

### L5-A3 · Evidence

No. One reveal shows what happened once. You need more evidence to estimate a frequency.

Can I spot a hand that reuses an exact card?

Snapshot repair: [ranges-for-beginners #remove-known-cards](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/ranges-for-beginners.html#L12); [readable exhibit](reference-text.md#ref-ranges-for-beginners-remove-known-cards). Live navigation: https://nolankido.com/poker/ranges-for-beginners/#remove-known-cards

Can I explain what one showdown leaves unknown about how often someone plays that hand?

Snapshot repair: [ranges-for-beginners #one-reveal](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/ranges-for-beginners.html#L46); [readable exhibit](reference-text.md#ref-ranges-for-beginners-one-reveal). Live navigation: https://nolankido.com/poker/ranges-for-beginners/#one-reveal

### Optional hints for the first attempt

Compare each candidate with your cards and the board. Match both rank and suit. Test each candidate separately.
Cross out any holding that repeats an exact known card. Build the best five for each remaining hand and compare it with yours. What evidence would tell you how often each hand checks?

## L5-R

A becomes possible because the king of spades is available. B becomes impossible because you now hold its king of clubs. Neither change tells you how often the opponent checks.

### Lesson glossary

- **Holding** · The two private cards one player has.
- **Candidate** · One possible holding to test against the cards you can see.
- **Exact card** · A rank together with a suit. T means ten, so T♦ is the ten of diamonds.
- **Frequency** · How often something happens in similar situations, such as how often a player checks with a particular holding.

## L6-W

Your pair of tens beats the nines and loses to three eights. Under these supplied responses, neither candidate supports the proposed value-bet argument: the worse hand does not call, and the better hand does. The better hand does not fold to support a bluff either. Checking already wins against the nines without a new wager. This conclusion is about this restricted model.

## L6-A

Your best five are 9-9-J-8-7. The eights are worse and, under the supplied response, call the bet. They are a candidate source of value. The jacks are better and also call, so they cost you when present. Unlike the worked example, at least one worse hand now calls.

That is useful evidence within the example, not a complete verdict. You still need the frequencies of opposing hands, other possible holdings and their responses, including raises. Compare the resulting expectation with checking. Winning one pot would not fill those gaps or prove the bet was best.

Snapshot repair: [betting-with-a-purpose #value](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/betting-with-a-purpose.html#L12); [readable exhibit](reference-text.md#ref-betting-with-a-purpose-value). Live navigation: https://nolankido.com/poker/betting-with-a-purpose/#value

### L6-A1 · Value

The eights. Unlike the example, a worse hand calls.

### L6-A2 · Risk

The jacks beat your nines and cost you 4 more chips.

### L6-A3 · Compare

How often each hand appears and responds, including possible raises. Checking reaches showdown for free.

Which worse hand would call?

Snapshot repair: [betting-with-a-purpose #value](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/betting-with-a-purpose.html#L12); [readable exhibit](reference-text.md#ref-betting-with-a-purpose-value). Live navigation: https://nolankido.com/poker/betting-with-a-purpose/#value

What would betting gain over checking?

Snapshot repair: [betting-with-a-purpose #purpose](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/betting-with-a-purpose.html#L7); [readable exhibit](reference-text.md#ref-betting-with-a-purpose-purpose). Live navigation: https://nolankido.com/poker/betting-with-a-purpose/#purpose

### Optional hints for the first attempt

Compare your pair with each possible opponent’s pair. Imagine checking and going straight to showdown.
Now imagine each opponent calls. Compared with checking, who gets the extra chips in each case? Did the example tell you how often each case occurs?

## L6-R

Nothing. Your nines beat eights at showdown. You win the same pot either way.

### Lesson glossary

- **Last to act** · Everyone else still in the hand has acted. If you bet, they get a chance to respond.
- **Value bet** · A bet intended to earn more chips when weaker hands call.
- **Bluff** · A bet or raise intended to make stronger hands fold.
- **Showdown** · The point when the remaining hands are compared. On the river, there are no more cards to come.

## V3

1. A uses the queen of spades in your hand. B and C are both possible. Seeing each once on a list tells you nothing about their relative frequency.

2. B has a weaker pair and calls, so betting earns 6 extra counters for value. C has a stronger pair and folds, so the bet wins a pot you would lose at showdown. That is the bluff benefit. These assumed responses do not describe every hand your opponent might hold.

## A-preflop

**Hint 1** · Find the wager to match. Subtract only what you paid this round.
**Hint 2** · Imagine moving chips from your stack until your own total reaches 6. Who posted the big blind?
**Hint 3** · Move clockwise from the button. Posting a blind still leaves a player a decision. What if someone raises?

### Pot breakdown

How did the pot reach 3?

0 from earlier rounds + 3 this round = 3

Button (you) · 0 earlier + 0 this round = 0

Small blind · 0 earlier + 1 this round = 1

Big blind · 0 earlier + 2 this round = 2

The blinds count as payments this round, even before those players act.Follow the seats clockwise. Paid shows this round only. Pot · 3 chips Your turn · Seat 4

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff Folded Paid 0

Seat 4 Button Dealer button You: your turn Paid 0

Seat 5 Small blind In hand Paid 1

Seat 6 Big blind In hand Paid 2

### Explanation

Calling adds 2 - 0 = 2. Raising to 6 adds 6 because you have paid nothing this round. The small blind and big blind still have initial decisions; either could raise and return the action to you. Being on the button does not put you last preflop.

If you said 4 for the raise, you counted the increase over the big blind rather than your own total contribution. If you said the round was over, you skipped two players.

## A-flop

**Hint 1** · Group cards of the same rank. Include the other cards until you have five.
**Hint 2** · Count hearts in your hand and on the board. A flush takes five.
**Hint 3** · Look at the wager on this round. Did the big blind bet or check?
**Hint 4** · Consider how often weaker and stronger hands call, and what might happen on later rounds.

### Pot breakdown

How did the pot reach 13?

13 from earlier rounds + 0 this round = 13

Button (you) · 6 earlier + 0 this round = 6

Small blind (folded) · 1 earlier + 0 this round = 1

Big blind · 6 earlier + 0 this round = 6

A folded player’s chips stay in the pot. Only chips you paid this round count toward matching a bet.Follow the seats clockwise. Paid shows this round only. Pot · 13 chips Your turn · Seat 4

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff Folded Paid 0

Seat 4 Button Dealer button You: your turn Paid 0

Seat 5 Small blind Folded Paid 0

Seat 6 Big blind In hand Paid 0

### Explanation

Your best five are T-T-A-7-2: a pair of tens. Your two hearts plus two board hearts give a heart-flush draw, not a made flush. Checking is available because no one has bet on this round.

A value bet needs calls from worse hands. You would need assumptions about which worse and better hands call, how often, and what can happen later to compare betting with checking. A pair plus a draw alone does not establish that a particular bet is best. Confusing four hearts with five overstates your current hand; naming only a worse hand without its response does not explain value.

## A-turn

**Hint 1** · Set aside the card that helps least. Count the hearts again.
**Hint 2** · Separate the action you saw from a guess about the cards behind it.
**Hint 3** · Start clockwise after the button and skip the folded seats.

### Pot breakdown

How did the pot reach 21?

21 from earlier rounds + 0 this round = 21

Button (you) · 10 earlier + 0 this round = 10

Small blind (folded) · 1 earlier + 0 this round = 1

Big blind · 10 earlier + 0 this round = 10

A folded player’s chips stay in the pot. Only chips you paid this round count toward matching a bet.Follow the seats clockwise. Paid shows this round only. Pot · 21 chips Your turn · Seat 4

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff Folded Paid 0

Seat 4 Button Dealer button You: your turn Paid 0

Seat 5 Small blind Folded Paid 0

Seat 6 Big blind In hand Paid 0

### Explanation

Your best five are now T-T-A-7-4. You still have four hearts among your available cards, so the flush has not arrived. The new card replaces the two as a kicker; it does not change the pair into a different category.

The check establishes that this opponent declined to bet at this turn. It does not identify their cards or measure how often they hold a strong hand. If you check, both players have checked and the round ends. The big blind, the first remaining seat clockwise from the button, acts first on the river.

## A-river

**Hint 1** · Rebuild your hand using the last shared card. Count the hearts one final time.
**Hint 2** · Cross out any exact duplicate, matching rank and suit. Compare each remaining hand with yours.
**Hint 3** · Find the bet on this round. Only a payment on this same round reduces what you owe.
**Hint 4** · The displayed pot already includes the bet. Add your call once, then divide the call by that new total.
**Hint 5** · Why might the opponent bet some hands more often than others? Consider wins, losses and ties.

### Pot breakdown

How did the pot reach 28?

21 from earlier rounds + 7 this round = 28

Button (you) · 10 earlier + 0 this round = 10

Small blind (folded) · 1 earlier + 0 this round = 1

Big blind · 10 earlier + 7 this round = 17

A folded player’s chips stay in the pot. Only chips you paid this round count toward matching a bet.Follow the seats clockwise. Paid shows this round only. Pot · 28 chips Your turn · Seat 4

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff Folded Paid 0

Seat 4 Button Dealer button You: your turn Paid 0

Seat 5 Small blind Folded Paid 0

Seat 6 Big blind In hand Paid 7

### Explanation

You have T-T-A-9-7, still one pair. The heart draw missed. Candidate A is impossible because you hold the ace of hearts. B is legal and weaker: its queen-high hand loses to your pair. C is legal and stronger: three nines beat your pair. These are alternatives to compare, not a complete range or a probability estimate.

Calling adds 7 - 0 = 7. The pot is 21 + 7 = 28 before your call and 35 after it. The break-even equity is 7 / 35 = 20% when this heads-up cash-style call ends the betting, with no fees or prize effects. That is a price, not your measured chance of winning. You still need an appropriate opponent range and frequencies, including any ties. Checking is unavailable while facing the bet; fold, call or a legal raise are the relevant actions.

If you subtracted your earlier 10 from this call, you mixed betting rounds. If you divided by 28, you omitted your own additional 7 from the final pot. One possible missed draw does not show that you meet the price.

## A-showdown

Opponent: 9c, 9d.

Scripted ending: you call 7. The big blind shows nine of clubs and nine of diamonds, making three nines, and wins the 35-chip pot. You contributed 17 across the hand and finish with 83. The big blind finishes with 118; the folded small blind has 99. The other three players still have 100 each, preserving all 600 counters.

This reveal settles this showdown. It does not establish the opponent's earlier frequencies or prove that calling was a mistake. Compare your explanation written before the reveal with the stated facts, not just the loss.

## B-preflop

**Hint 1** · Start with the chip you posted. Trace the remaining preflop turns clockwise from your seat. For the flop, start again just after the button and skip everyone who folded.

### Pot breakdown

How did the pot reach 9?

0 from earlier rounds + 9 this round = 9

Cutoff · 0 earlier + 6 this round = 6

Small blind (you) · 0 earlier + 1 this round = 1

Big blind · 0 earlier + 2 this round = 2

The blinds count as payments this round, even before those players act.Follow the seats clockwise. Paid shows this round only. Pot · 9 chips Your turn · Seat 5

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff In hand Paid 6

Seat 4 Button Dealer button Folded Paid 0

Seat 5 Small blind You: your turn Paid 1

Seat 6 Big blind In hand Paid 2

### Explanation

Calling adds 6 - 1 = 5. Your posted 1 counts toward this preflop wager. The big blind still has an initial decision and could raise; your call does not complete their turn.

With only you and the cutoff remaining, you act first after the flop. You are now out of position rather than on the button. The same two-card category would not erase this change in prior action and order. If you said 6, you omitted the blind already paid; if you said the cutoff acts first, you carried preflop order into the next round.

## B-flop

**Hint 1** · Separate the five cards you have from the improvement you hope for. Draw a line where the flop was dealt. Which payments fall after that line, and what has changed since your check?

### Pot breakdown

How did the pot reach 21?

14 from earlier rounds + 7 this round = 21

Cutoff · 6 earlier + 7 this round = 13

Small blind (you) · 6 earlier + 0 this round = 6

Big blind (folded) · 2 earlier + 0 this round = 2

A folded player’s chips stay in the pot. Only chips you paid this round count toward matching a bet.Follow the seats clockwise. Paid shows this round only. Pot · 21 chips Your turn · Seat 5

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff In hand Paid 7

Seat 4 Button Dealer button Folded Paid 0

Seat 5 Small blind You: your turn Paid 0

Seat 6 Big blind Folded Paid 0

### Explanation

Your best five are Q-Q-K-8-3, a pair of queens, with four hearts among your available cards: a heart-flush draw. Calling adds 7 - 0 = 7. The preflop 6 is already in the pot from a different betting round.

Checking is unavailable now because the cutoff's bet created a new decision for you. Your earlier check did not finish the round or pay the bet. If you counted only 1 more chip, you incorrectly reused preflop chips. If you called this a flush, you counted four hearts as five.

## B-turn

**Hint 1** · Try different groups of five from the six available cards. Do that separately for each opposing hand. If both call, ask how often you would face each one and what you could win by checking.

### Pot breakdown

How did the pot reach 28?

28 from earlier rounds + 0 this round = 28

Cutoff · 13 earlier + 0 this round = 13

Small blind (you) · 13 earlier + 0 this round = 13

Big blind (folded) · 2 earlier + 0 this round = 2

A folded player’s chips stay in the pot. Only chips you paid this round count toward matching a bet.Follow the seats clockwise. Paid shows this round only. Pot · 28 chips Your turn · Seat 5

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff In hand Paid 0

Seat 4 Button Dealer button Folded Paid 0

Seat 5 Small blind You: your turn Paid 0

Seat 6 Big blind Folded Paid 0

### Explanation

You have a king-high flush: K-Q-8-5-3, all hearts. Unlike Hand A, the turn completed your draw. Candidate A has J-T-8-5-3 of hearts. Your king beats the jack. Candidate B has A-J-8-5-3 of hearts. The ace beats your king. These candidate holdings are separate alternatives, not cards held at the same time.

A worse caller is relevant to value, but naming one does not establish that betting is best. You need the relative frequencies of worse and better callers, other responses, the amount bet and possible river action. Checking remains available. If your reason was simply 'a flush must bet,' it skipped the comparison and missing assumptions.

## B-river

**Hint 1** · Check each candidate for an exact card collision, then compare the best five for each legal hand. Could different hands take the same turn action? Count the river bet once and your call once. Think about what a single showdown can tell you.

### Pot breakdown

How did the pot reach 42?

28 from earlier rounds + 14 this round = 42

Cutoff · 13 earlier + 14 this round = 27

Small blind (you) · 13 earlier + 0 this round = 13

Big blind (folded) · 2 earlier + 0 this round = 2

A folded player’s chips stay in the pot. Only chips you paid this round count toward matching a bet.Follow the seats clockwise. Paid shows this round only. Pot · 42 chips Your turn · Seat 5

Seat 1 First seat Folded Paid 0

Seat 2 Next seat Folded Paid 0

Seat 3 Cutoff In hand Paid 14

Seat 4 Button Dealer button Folded Paid 0

Seat 5 Small blind You: your turn Paid 0

Seat 6 Big blind Folded Paid 0

### Explanation

Your best five remain the king-high heart flush, K-Q-8-5-3. Candidate A conflicts with your queen of hearts. B is legal and its ace-high flush beats yours. C is legal and its jack-high flush loses to yours. The checked turn does not physically rule out B or supply a frequency for it.

Calling adds 14 - 0 = 14. The pot is 28 + 14 = 42 before calling and 56 afterward. The break-even equity is 14 / 56 = 25% under the same heads-up, final-call, no-fee cash-style assumptions as Hand A. A made flush does not by itself establish equity against an unspecified betting range.

The changed bet is half the earlier pot, rather than Hand A's one-third pot. Reusing 20% would ignore that change. One later reveal tells you the holding in this scripted hand, not the frequencies of all possible hands that might take this line.

## B-showdown

Opponent: Jh, Th.

Scripted ending: you call 14. The cutoff shows jack of hearts and ten of hearts. Your king-high flush beats the jack-high flush, and you receive the 56-chip pot. You contributed 27, so your net gain is 56 - 27 = 29 and you finish with 129. The cutoff has 73 and the folded big blind 98. The other three stacks remain 100, preserving 600 counters.

Winning this ending does not prove that the call was best against the opponent's unknown range. Review your explanation before seeing the result. Name one way this hand differed from Hand A and one question you would still need to answer.

## hand-a-seat

Check the cost and action order

Check to see the flop. The button matched your 2, so you owe 2 − 2 = 0. Posting the blind put chips in the pot but left you a turn to act.

A raise to 6 costs 6 − 2 = 4 more. In Hand A you were on the button and had paid nothing, so the same raise cost all 6.

If you check, you act again first on the flop. Preflop action ends with your check. The flop starts with the first active player clockwise from the button. The small blind folded, so that’s you.

## hand-b-turn-change

Check the changed turn

Candidate B would need the ace of hearts already on the board. Against Candidate A, both flushes start with the shared ace. Compare the next card. Your A-K-Q-8-3 beats A-J-T-8-3 because the king beats the jack. With two flushes, compare the cards from highest to lowest until a rank differs.

## river-outcomes

What counts as a gain or loss?

Start counting at the river decision. When you win, you get your call back plus the pot already there. When you lose, only the new call costs more than folding.

Check both totals and compare the showdowns

Hand A · 5 wins × 28 chips = 140 gained. 15 losses × 7 chips = 105 lost. Total versus folding = +35 chips, or +1.75 per call.

Hand B · 4 wins × 42 chips = 168 gained. 16 losses × 14 chips = 224 lost. Total versus folding = -56 chips, or -2.80 per call.

You lost Hand A once, yet calling gains chips in its example. You won Hand B once, yet calling loses chips in its example. One showdown cannot tell you how often you would win. To judge the original calls, you still need evidence about which hands the opponent bets and how often.

## split-pot

Compare the cards

Your best five are K-K-Q-J-9. You beat A’s K-K-Q-T-9 because your jack beats the ten. B also has K-K-Q-J-9. Suits do not break the tie. C wins with K-K-A-T-9 because the ace beats your queen.

Count the chips

The final pot is 42 + 14 = 56. A tie returns 28 chips. Subtract the 14 you paid to call and you gain 14 compared with folding. Four wins return 224 chips and two ties return 56. The other 14 calls return nothing. You receive 280 chips and pay 20 × 14 = 280. You break even. Two half pots add up to one full pot. You won outright 20% of the time but received 25% of all the chips in those pots, exactly the share needed.

## course-hand-same-share

Hint for choosing the right pot

Add the opponent’s bet and your call to the starting pot. Multiply that final pot by your expected share to find the average amount you get back. Subtract the cost of calling once to compare with folding.

Check what each call gains or loses

Average return and cost in chips

Step Hand A Hand B

Before your call 28 35

After your call 35 42

18% of final pot 6.30 7.56

Call cost 7 7

Net vs. folding −0.70 +0.56

Subtract the 7-chip call from each average return. A negative result means calling loses chips compared with folding. A positive result means it gains chips.

Hand B has 7 more chips in the final pot. Your share of those extra chips is 0.18 × 7 = 1.26 chips. The call costs the same in both hands, so the whole difference carries through to the result (−0.70 chips in Hand A and +0.56 chips in Hand B).

## AB-river-price

Hand A gives 7 / 35 = 1/5.

Hand B gives 7 / 42 = 1/6.

The larger final pot requires a smaller break-even share for the same call. An estimate of equity still needs assumptions about the opponent’s possible hands.

Snapshot repair: [turn-and-river-decisions #catching-a-bluff](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/turn-and-river-decisions.html#L29); [readable exhibit](reference-text.md#ref-turn-and-river-decisions-catching-a-bluff). Live navigation: https://nolankido.com/poker/turn-and-river-decisions/#catching-a-bluff

## G-position

Current selected answer: B.
The small blind and big blind still act. Before the flop, the initial action begins to the left of the big blind and proceeds clockwise. A raise can give earlier players another decision. The button is last in the initial order after the flop, not before it.

- **A:** Three folds do not finish the round. Both blinds still have decisions.
- **B:** Yes. The two seats after the button still have their initial decisions.
- **C:** The small blind still acts before the big blind. Its forced post was not its initial decision.

Snapshot repair: [starting-hand-decisions #position](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/starting-hand-decisions.html#L17); [readable exhibit](reference-text.md#ref-starting-hand-decisions-position). Live navigation: https://nolankido.com/poker/starting-hand-decisions/#position

## G-call

Current selected answer: C.
The call adds 6 - 2 = 4. The big blind's total contribution becomes 6. The pot then contains 6 + 1 + 6 = 13, and both remaining players have 94 behind. The folded small blind's counter stays in the pot. This explains the accounting, not whether either action is a good strategy.

- **A:** Six is the total wager. The big blind has already paid 2 of that total on this round.
- **B:** Adding the posted 2 to the total 6 counts those forced chips twice.
- **C:** Yes. Subtract the big blind's 2 already paid from the total wager of 6.

Snapshot repair: [first-decisions #chips-owed](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-decisions.html#L28); [readable exhibit](reference-text.md#ref-first-decisions-chips-owed). Live navigation: https://nolankido.com/poker/first-decisions/#chips-owed

## G-flop

Current selected answer: A.
Your current best five are J-J-A-7-2. You have a pair of jacks with an ace kicker, plus four hearts among your available cards. Another heart could complete a flush, but a possible improvement is not a completed hand or a guaranteed win. After the check you can check or bet; you do not call when nothing is owed.

- **A:** Yes. The two jacks make a pair; your two hearts plus two on the board make four hearts.
- **B:** A flush needs five hearts. Only four hearts are available to you now.
- **C:** The board's jack and your private jack already make a pair, even though you also have a draw.

Snapshot repair: [first-flop-decisions #made-and-drawing](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-flop-decisions.html#L5); [readable exhibit](reference-text.md#ref-first-flop-decisions-made-and-drawing). Live navigation: https://nolankido.com/poker/first-flop-decisions/#made-and-drawing

## G-raise

Current selected answer: B.
The call adds 12 - 4 = 8, making the pot 37. Each remaining player has put in 6 preflop and 12 on the flop, leaving 82 from the original 100. You may instead fold or make a legal raise; checking is unavailable against the unmatched wager. The accounting does not establish which choice is best.

- **A:** Twelve is the opponent's total flop wager. Your 4 on this round already pays part of it.
- **B:** Yes. Match 12 total after accounting for your 4 already paid on the flop.
- **C:** The raise is to 12 total, not by another 12 on top of your bet of 4.

Snapshot repair: [first-decisions #chips-owed](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/first-decisions.html#L28); [readable exhibit](reference-text.md#ref-first-decisions-chips-owed). Live navigation: https://nolankido.com/poker/first-decisions/#chips-owed

## G-river

Current selected answer: C.
Your best five are J-J-A-9-7. The flush did not arrive, but your pair remains. A call adds 10 and makes a final pot of 57; a fold or legal raise is also available. There is no universally correct action supplied here because the opponent's hidden hands and their frequencies have not been established.

- **A:** There are still only four hearts available, and an unmatched river bet prevents checking.
- **B:** The river is the fifth and final shared card. No later card will complete this missed draw.
- **C:** Yes. The missed flush leaves your pair, and no earlier-round payment covers this new bet.

Optional after stage 4: if a call ends this heads-up cash-game hand, 10 / 57 is about 17.54%. With no fees or side pots this prices a call in chips; it does not measure your hand's equity or prove that calling is correct.

Snapshot repair: [turn-and-river-decisions #river-reset](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/turn-and-river-decisions.html#L12); [readable exhibit](reference-text.md#ref-turn-and-river-decisions-river-reset). Live navigation: https://nolankido.com/poker/turn-and-river-decisions/#river-reset

## G-showdown

Current selected answer: A.
Your J-J-A-9-7 beats the opponent's J-J-Q-9-7 because the ace kicker outranks the queen. You paid 6 + 12 + 10 = 28 and receive 57, for a net gain of 29. Your stack finishes at 129; the big blind has 72 and the folded small blind has 99. The three earlier folders still have 100 each. All six stacks sum to the original 600 counters.

- **A:** Yes. Your ace kicker wins, and receiving the pot includes getting back your own contributions.
- **B:** You receive 57, but 28 of it is your own earlier contribution. The net gain is 29.
- **C:** One ending does not compare your choices against the alternatives or validate an assumed range.

Snapshot repair: [ranges-for-beginners #one-reveal](https://github.com/nolankido/nolankido.github.io/blob/caaddab821f9ac9031bd95186e74a869edefc4a4/_source/poker/ranges-for-beginners.html#L46); [readable exhibit](reference-text.md#ref-ranges-for-beginners-one-reveal). Live navigation: https://nolankido.com/poker/ranges-for-beginners/#one-reveal

## Independent recomputation from structured fields

Rank tuples are category followed by category-relevant ranks or kickers. Categories run 0 high card through 8 straight flush. Numeric ranks run 2 through 14 (ace). Preflop cards have no five-card rank.

| Task | Recomputed facts |
| --- | --- |
| L1-W | {"best_rank": [1, 12, 11, 8, 3], "category": "one pair"} |
| L1-A | {"best_rank": [1, 12, 11, 9, 5], "category": "one pair"} |
| L2-W | {"best_rank": null, "category": "preflop: no five-card hand"} |
| L2-A | {"best_rank": null, "category": "preflop: no five-card hand"} |
| V1 | {"best_rank": null, "category": "preflop: no five-card hand"} |
| L3-W | {"best_rank": [1, 10, 14, 7, 2], "category": "one pair"} |
| L3-A | {"best_rank": [1, 13, 12, 8, 3], "category": "one pair"} |
| L4-W | {"best_rank": [1, 11, 10, 8, 5], "category": "one pair"} |
| L4-A | {"best_rank": [1, 12, 11, 9, 6], "category": "one pair"} |
| V2 | {"best_rank": [1, 8, 14, 13, 11], "category": "one pair"} |
| L5-W | {"best_rank": [1, 10, 14, 8, 5], "category": "one pair", "candidate_comparisons": ["impossible", "weaker", "stronger"]} |
| L5-A | {"best_rank": [1, 12, 13, 9, 6], "category": "one pair", "candidate_comparisons": ["impossible", "stronger", "weaker"]} |
| L6-W | {"best_rank": [1, 10, 11, 8, 5], "category": "one pair", "candidate_comparisons": ["weaker", "stronger"]} |
| L6-A | {"best_rank": [1, 9, 11, 8, 7], "category": "one pair", "candidate_comparisons": ["weaker", "stronger"]} |
| V3 | {"best_rank": [1, 12, 11, 7, 4], "category": "one pair", "candidate_comparisons": ["impossible", "weaker", "stronger"]} |
| A-preflop | {"pot": 3, "additional_call": 2, "hero_behind": 100, "best_rank": null, "category": "preflop: no five-card hand"} |
| A-flop | {"pot": 13, "additional_call": 0, "hero_behind": 94, "best_rank": [1, 10, 14, 7, 2], "category": "one pair"} |
| A-turn | {"pot": 21, "additional_call": 0, "hero_behind": 90, "best_rank": [1, 10, 14, 7, 4], "category": "one pair"} |
| A-river | {"pot": 28, "additional_call": 7, "hero_behind": 90, "best_rank": [1, 10, 14, 9, 7], "category": "one pair", "candidate_comparisons": ["impossible", "weaker", "stronger"], "pot_after_call": 35, "break_even_share": "1/5"} |
| A-showdown | {"pot_awarded": 35, "hero_rank": [1, 10, 14, 9, 7], "opponent_rank": [3, 9, 10, 7], "winner_seat": 5, "ending_stacks": [100, 100, 100, 83, 99, 118], "hero_net": -17} |
| B-preflop | {"pot": 9, "additional_call": 5, "hero_behind": 99, "best_rank": null, "category": "preflop: no five-card hand"} |
| B-flop | {"pot": 21, "additional_call": 7, "hero_behind": 94, "best_rank": [1, 12, 13, 8, 3], "category": "one pair"} |
| B-turn | {"pot": 28, "additional_call": 0, "hero_behind": 87, "best_rank": [5, 13, 12, 8, 5, 3], "category": "flush", "candidate_comparisons": ["weaker", "stronger"]} |
| B-river | {"pot": 42, "additional_call": 14, "hero_behind": 87, "best_rank": [5, 13, 12, 8, 5, 3], "category": "flush", "candidate_comparisons": ["impossible", "stronger", "weaker"], "pot_after_call": 56, "break_even_share": "1/4"} |
| B-showdown | {"pot_awarded": 56, "hero_rank": [5, 13, 12, 8, 5, 3], "opponent_rank": [5, 11, 10, 8, 5, 3], "winner_seat": 4, "ending_stacks": [100, 100, 73, 100, 129, 98], "hero_net": 29} |
| AB-river-price | {"bet_and_call": 7, "hands": [{"hand": "A", "pot_before_bet": 21, "pot_after_call": 35, "break_even_share": "1/5"}, {"hand": "B", "pot_before_bet": 28, "pot_after_call": 42, "break_even_share": "1/6"}]} |
| hand-a-seat | {"pot": 5, "additional_call": 0, "raise_to_six_cost": 4, "active_clockwise_after_button": ["big blind", "button"]} |
| hand-b-turn-change | {"hero_rank": [5, 14, 13, 12, 8, 3], "candidate_a_rank": [5, 14, 11, 10, 8, 3], "candidate_comparisons": ["weaker", "impossible"]} |
| river-outcomes | {"hands": [{"hand": "A", "wins": 5, "losses": 15, "net": 35, "per_call": "7/4"}, {"hand": "B", "wins": 4, "losses": 16, "net": -56, "per_call": "-14/5"}]} |
| split-pot | {"wins": 4, "ties": 2, "losses": 14, "received": 280, "paid": 280, "net": 0, "pot_share": "1/4"} |
| course-hand-same-share | {"assumed_share": "9/50", "net_by_hand": ["-7/10", "14/25"]} |
| G-position | {"pot": 3, "best_rank": null, "category": "preflop: no five-card hand"} |
| G-call | {"pot": 9, "best_rank": null, "category": "preflop: no five-card hand"} |
| G-flop | {"pot": 13, "best_rank": [1, 11, 14, 7, 2], "category": "one pair"} |
| G-raise | {"pot": 29, "best_rank": [1, 11, 14, 7, 2], "category": "one pair"} |
| G-river | {"pot": 47, "best_rank": [1, 11, 14, 9, 7], "category": "one pair"} |
| G-showdown | {"pot": 57, "best_rank": [1, 11, 14, 9, 7], "category": "one pair", "opponent_rank": [1, 11, 12, 9, 7], "ending_stacks": [100, 100, 100, 129, 99, 72], "hero_net": 29} |

M1: Let P be the pot including the opposing bet and C the additional final call. With no fees, side pots, future betting or prize effects, a modeled expected pot share e has incremental call expectation e(P+C)-C versus folding. Setting this to zero gives e=C/(P+C). This identity supplies a price; it does not estimate e or compare raising.

M2: A physically legal candidate identifies a possible holding. Probability needs a model or evidence about frequencies. One compatible reveal cannot uniquely identify those frequencies. These are editorial reasoning checks, not measured player tendencies.

Prose numbers, legal-action wording and pedagogy require reviewer inspection.
Only split-pot candidate counts are weighted, using the supplied fictional frequencies.
No equity model, solver result, learner outcome or optimal-action grade is computed.
