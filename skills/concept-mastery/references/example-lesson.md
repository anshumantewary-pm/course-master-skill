# Example lesson

A complete one-lesson `course.md`. Copy its shape and tone, not its content.

**The sources are placeholders.** S1, S2 and S3 do not exist. They only show where citations go. Never copy them, or
the video time, into a real course; cite only what is in that course's `sources/` folder.

| Id | Stands for |
|---|---|
| S1 | PLACEHOLDER: an open accounting textbook chapter |
| S2 | PLACEHOLDER: a recorded university lecture with a transcript |
| S3 | PLACEHOLDER: open course notes on cost behaviour |

**Why these levels.** Break-even is a formula, so the core is what, how, example, application and prediction. `why` was
added because a first-time founder needs a reason to care, `comparison` because break-even is often confused with
payback, and `exception` because hiring a second cook breaks the simple formula. `components` was skipped (`how` names
the parts), as were `cause` and `effect` (`prediction` covers them), `daily-life` (the examples are already familiar
businesses), `connection` and `critical-test` (neither helps set a price) and `explain` (`application` does that job).

````markdown
---
title: Break-even for Your First Business
subtitle: Know how much you must sell before you earn a rupee
audience: First-time founder in India, no accounting background
goal: Work out the break-even point of your own business and test a price change
time: 30 minutes
language: English
---
# Know your numbers
EXAMPLE ONLY: the sources cited in this lesson (S1, S2, S3) are placeholders, not real references.

## The break-even point
Asha runs a tiffin service in Pune. Orders are growing, yet the bank balance is not. How many meals must she sell before
the business stops losing money?

### what: The point where you stop losing money
The **break-even point** is the amount you must sell for total sales to equal total costs [S1]. Below it you make a loss.
Above it you make a profit. At it, profit is exactly zero.

It covers a set period, usually a month. It is not a sales target, and it does not say how many meals you *will* sell. It
only says how many you *must* sell.

> Rule: Break-even tells you what you need, not what you will get.

### why: Busy is not the same as profitable
Some costs arrive even if you sell nothing: rent, salaries, software. Each sale has to help pay them off. Until enough
sales have done that, a busy month can still be a loss.

Knowing the number before you start lets you ask a useful question early: can this kitchen, in this area, really sell that
much? [S2 @ 04:15]

### how: Each sale pays off a little of the fixed cost
You need three numbers [S1]:

- **Fixed costs** stay the same however much you sell, within limits. Rent is one.
- **Variable cost per unit** is what one more sale costs you. Ingredients are one.
- **Price per unit** is what the customer pays.

Price minus variable cost is the **contribution** per unit. It is what each sale leaves over to pay the fixed costs.

**Break-even units = Fixed costs ÷ (Price - Variable cost per unit)**

```flow
Price - Variable cost -> Contribution per meal -> Pays off fixed costs -> Break-even -> Profit
```

Always round up. You cannot sell a fraction of a meal, and rounding down leaves you just short.

> Rule: Fixed costs are the hole. Contribution is the size of your spade.

### example: Three businesses, one pattern
All the figures here are invented to keep the sums easy.

**Asha's tiffin service.** A meal sells for ₹120. Ingredients, packing and delivery cost ₹70, so each meal contributes
₹50. Rent, one cook's salary and other fixed costs come to ₹60,000 a month. Break-even is 60,000 ÷ 50 = **1,200 meals a
month**, or about 47 a day over 26 working days.

| Meals sold | Sales | Variable costs | Fixed costs | Profit |
|---|---|---|---|---|
| 1,000 | ₹1,20,000 | ₹70,000 | ₹60,000 | -₹10,000 |
| 1,200 | ₹1,44,000 | ₹84,000 | ₹60,000 | ₹0 |
| 1,400 | ₹1,68,000 | ₹98,000 | ₹60,000 | ₹10,000 |

**An online course.** Fixed costs are ₹1,90,000. Each student pays ₹2,000 and costs ₹100 to serve. Break-even is
1,90,000 ÷ 1,900 = **100 students**.

**A phone cover stall.** Fixed costs are only ₹10,000. A cover sells for ₹200 and costs ₹180. Break-even is 10,000 ÷ 20 =
**500 covers**.

The stall has the smallest fixed costs and still needs five times as many sales as the course. Low rent does not make a
business safe. What matters is fixed costs *compared with* contribution.

### comparison: Break-even, payback and positive cash flow
These three get mixed up, often in front of investors.

| | Break-even point | Payback period | Positive cash flow |
|---|---|---|---|
| Question | How much must I sell to cover this period's costs? | How long until I recover the money I put in at the start? | Did more cash come in than go out? |
| Measured in | Units or rupees of sales | Months or years | Rupees in a period |
| Asha's case | 1,200 meals a month | Time to earn back the cost of her stove and fridge | Can be negative in a good month if office clients pay 45 days late |

To tell them apart, ask: is the answer an amount of sales, a length of time, or a change in the bank balance?

### exception: When one break-even number is not enough
The formula assumes that price, variable cost and fixed costs all hold steady [S3]. Watch for three cases.

- **Fixed costs jump.** One cook can make 1,500 meals a month. Meal 1,501 needs a second cook at ₹28,000, so fixed costs
  become ₹88,000 and break-even moves to 88,000 ÷ 50 = 1,760 meals. Between 1,501 and 1,759 meals Asha is back in loss.
- **Contribution is zero or negative.** If a meal costs ₹125 to make and sells for ₹120, there is no break-even. Every
  extra sale makes the loss bigger.
- **You sell several products.** Each has its own contribution, so the answer depends on the mix you sell.

> Rule: Work out break-even again whenever you hire, move or add a product.

### application: Find your own number
Use last month's figures. Rough ones are fine.

1. List the costs you would pay even with no sales. Include a salary for yourself. Add them up.
2. Pick your main product. List what one more sale costs you, including payment fees and delivery.
3. Subtract that from the price. If the result is zero or less, stop and fix the price or the cost first.
4. Divide step 1 by step 3 and round up.
5. Divide by your working days. Have you ever sold that many in a day?

If the answer to step 5 is no, you have three levers: raise the price, cut the variable cost, or cut the fixed costs. Try
each one on paper before you spend more on marketing.

### prediction: Why a small discount hurts so much
Asha thinks about cutting her price by 10%, from ₹120 to ₹108. Guess the new break-even before you read on.

```flow
Price ↓ 10% -> Contribution ↓ 24% -> Break-even ↑ 32%
```

Her costs per meal do not move, so the whole ₹12 comes out of the contribution, which drops from ₹50 to ₹38. Break-even
becomes 60,000 ÷ 38, or **1,579 meals**. That is also more than one cook can make.

| Change | Contribution | Fixed costs | Break-even |
|---|---|---|---|
| Today | ₹50 | ₹60,000 | 1,200 |
| Price up 10% | ₹62 | ₹60,000 | 968 |
| Price down 10% | ₹38 | ₹60,000 | 1,579, before a second cook |
| Ingredients up ₹10 a meal | ₹40 | ₹60,000 | 1,500 |
| Rent up ₹6,000 | ₹50 | ₹66,000 | 1,320 |

A lower break-even does not prove that the price rise is wise. Some customers may leave, and the formula cannot tell you
how many.

### summary: Keep these
- Break-even units = fixed costs ÷ contribution per unit, rounded up.
- A discount comes straight out of contribution, so it hurts more than its percentage suggests.
- The number holds only while price, variable cost and fixed costs hold.

### quiz: Check yourself
1. In your own words, what does the contribution from one sale do before break-even, and what does it do after?
2. A tutor pays ₹24,000 a month for a room. Each student pays ₹1,500 a month and costs ₹300 in printed notes. How many
   students does the tutor need to break even?
3. The same tutor wants a profit of ₹12,000 a month. How many students now?
4. A juice stall sells a glass for ₹60 with a variable cost of ₹40. The owner cuts the price to ₹50 and says, "I only need
   a few more customers." With fixed costs unchanged, what happens to break-even?
5. A founder says, "We lose ₹5 on every order, but we will make it up with more orders." What is wrong with this?

### answers:
1. Before break-even it pays off part of the fixed costs. After break-even those costs are already covered, so it becomes
   profit.
2. 20 students. Contribution is 1,500 - 300 = ₹1,200, and 24,000 ÷ 1,200 = 20. Dividing by the full ₹1,500 gives 16,
   which forgets that each student also costs money.
3. 30 students. Treat the profit you want as one more amount to cover: (24,000 + 12,000) ÷ 1,200 = 30.
4. It doubles. Contribution falls from ₹20 to ₹10, so each glass pays off half as much. The price fell by only about 17%,
   which is why the owner's guess sounds reasonable and is wrong.
5. If each order loses ₹5 before fixed costs, contribution is negative and more orders mean a bigger loss. If the ₹5 loss
   includes a share of fixed costs, the founder could be right, because more orders spread those costs. Ask which one is
   meant.
````
