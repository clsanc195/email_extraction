# Sample emails for testing

Paste any of these into the UI. Each includes entities (names, order IDs,
dates, amounts) so the extraction step has something to find. Intents are
mixed so you can see `complaint`, `appreciation`, and `neutral` all appear.
The last section has deliberately ambiguous emails likely to fall below the
confidence threshold and trigger human review.

---

## billing_dispute

**1.**
> Subject: Charged twice for the same order
>
> Hi, I'm writing because my credit card statement shows two charges of $89.99 on March 3rd for order #45213, but I only placed one order. Please refund the duplicate charge. My account email is m.reyes@gmail.com. This is really frustrating — I've been a customer for four years and expect better.
> — Marta Reyes

**2.**
> Subject: Invoice INV-2024-0871 doesn't match the quote
>
> Hello, our finance team flagged that invoice INV-2024-0871 from Acme Corp totals $4,250, but the quote we approved in January was $3,800. Can you send a corrected invoice or explain the difference before we process payment? Payment is due on the 15th.
> — David Chen, Accounts Payable

**3.**
> Subject: Refund never arrived
>
> I returned my order (#78002) over three weeks ago and was told a refund of $156.40 would be issued within 5-7 business days. It's now been 22 days and nothing has shown up. I'd like this resolved this week or I'll dispute the charge with my bank.

---

## technical_issue

**1.**
> Subject: App crashes on export
>
> Hi support, since updating to version 3.2.1 yesterday, the app crashes every time I try to export a report to PDF. I'm on macOS 14.5, MacBook Pro M2. Error code: EXP-500. This is blocking a client deliverable due Friday — please help ASAP.
> — Jordan Blake

**2.**
> Subject: Can't connect the integration
>
> Hello, I'm trying to connect our Salesforce integration but the OAuth flow keeps failing with "invalid_grant" after I approve access. I've tried Chrome and Firefox, cleared cookies, same result. Our workspace ID is WS-99120. Not urgent, but I'd appreciate a fix.

**3.**
> Subject: THE DASHBOARD HAS BEEN DOWN ALL MORNING
>
> Your status page says everything is operational but none of my team in the London office can load the analytics dashboard since 8am GMT. We pay for the Enterprise plan precisely to avoid this. Who can I speak to about your SLA?
> — A. Whitfield, Ops Director, Brightline Ltd

---

## account_management

**1.**
> Subject: Locked out of my account
>
> Hi, I can't log in — it says my account is locked after too many attempts. The password reset email never arrives (checked spam). Username: kwatanabe88, registered email k.watanabe@outlook.com. Could you unlock it or send the reset manually?

**2.**
> Subject: Upgrade to the Team plan
>
> Hello! We'd like to upgrade from the Starter to the Team plan starting next month, and add three seats for our new hires. Do we keep our current billing date? Account: hello@northpine.studio.
> — Priya

**3.**
> Subject: Please cancel my subscription
>
> I'd like to cancel my Pro subscription effective at the end of this billing cycle (April 30). Nothing wrong with the product — we're consolidating tools after a merger. Please confirm no further charges will occur. Account ID 55-30219.

---

## shipping_delivery

**1.**
> Subject: Where is my package?
>
> Order #91245 was supposed to arrive on Tuesday, but the tracking (1Z999AA10123456784) hasn't updated since it left the warehouse in Memphis five days ago. I need this before my daughter's birthday on Saturday. Can you find out what's going on?
> — Tom Delgado

**2.**
> Subject: Arrived damaged
>
> My order #88761 arrived today but the box was crushed and the ceramic lamp inside is shattered. I've attached photos. I'd like a replacement sent, not a refund — it was a gift. Honestly, the packaging was just a single layer of paper, which seems careless.

**3.**
> Subject: Change delivery address
>
> Hi, I placed order #90333 this morning but used my old address by mistake. Could you update it to 418 Cedar Lane, Apt 2B, Portland, OR 97205 before it ships? Thanks so much.

---

## product_feedback

**1.**
> Subject: The new search feature is fantastic
>
> Just wanted to say the search overhaul in last week's release is a massive improvement — what used to take me five minutes now takes seconds. Whoever led that project deserves a raise. Keep it up!
> — Sam O'Neill

**2.**
> Subject: Suggestion: dark mode for the mobile app
>
> Love the product overall. One request: a dark mode for the iOS app would be great for those of us checking dashboards late at night. Not a dealbreaker, just a nice-to-have.

**3.**
> Subject: Thank you, Rachel from support!
>
> I rarely write emails like this, but Rachel on your support team spent 45 minutes on Monday walking me through the data migration and saved us days of work. Outstanding service. Please pass along my thanks to her manager.

---

## general_inquiry

**1.**
> Subject: Question about student discounts
>
> Hi, I'm a graduate student at UT Austin and was wondering whether you offer educational pricing on the Pro plan? If so, what verification do you need?
> — Lena Hoffman

**2.**
> Subject: GDPR compliance question
>
> Hello, before we can evaluate your product, our legal team needs to know: where is customer data stored, and do you offer an EU data residency option? A link to your DPA would be helpful.

**3.**
> Subject: Do you integrate with QuickBooks?
>
> Quick question — does your platform sync invoices with QuickBooks Online? Couldn't find it on the integrations page. If not, is it on the roadmap?

---

## Ambiguous (likely to trigger human review)

**1.** *(billing vs. account_management)*
> Subject: Charged after cancelling??
>
> I cancelled my subscription last month but was just charged $29 again. Either the cancellation didn't go through or something is wrong with billing. Can someone look into my account (j.miller@fastmail.com) and refund this?

**2.** *(technical vs. shipping)*
> Subject: Smart lock won't pair — or was I sent the wrong model?
>
> The smart lock from order #77401 won't pair with the app at all. The manual mentions model SL-200 but the box says SL-150, so I'm not sure if this is a defect or you shipped the wrong item. What should I do?

**3.** *(feedback vs. inquiry vs. complaint — vague)*
> Subject: Some thoughts
>
> Been using the service for a while now. It's fine I guess, though a few things have been bugging me lately and I'm starting to wonder whether the price is still worth it. Are there any changes coming?

**4.** *(billing vs. shipping — many same-type entities; verified to trigger human review at ~0.6 confidence)*
> Subject: Three botched orders in one month
>
> To whom it may concern,
>
> I am beyond frustrated. On June 2nd I placed order #10441 ($45.00) which arrived with the wrong item. On June 9th I placed a replacement order #10502 ($45.00) that never shipped at all. Then on June 20th your agent Kevin promised me a refund, and instead I was charged AGAIN — $12.50 in shipping fees on order #10577. I have spoken to Kevin, then to Alicia, and finally to a supervisor named Mr. Grant, and each one tells me something different. I want all three orders refunded: $45.00, $45.00 and $12.50, that is $102.50 total, back on my card by July 1st or I am filing a chargeback. You can reach me at 555-0182 or dana.kowalski@yahoo.com.
>
> Dana Kowalski
