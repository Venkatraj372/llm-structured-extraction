# Extraction examples (hand-written emails)

## Email 101

```
From: helpdesk@demosure.example
Date: 09 Dec 2026
Subject: Fwd: car damage

Forwarding the customer's mail below for claim registration.

---------- Forwarded message ---------
From: Senthil Kumaran <senthil.k@example.com>
Sent: Monday, 7 December 2026

Hi, I'm Senthil Kumaran. Somebody scraped my car while it was parked outside a temple in Madurai on the 6th (Sunday). Body shop says the damage comes to around 48,500 rupees. Policy POL-2024-33817, car is TN 59 AZ 7781. Mobile 9443012876.

Senthil
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Senthil Kumaran | ❌ None | ✅ Senthil Kumaran | ✅ Senthil Kumaran | ✅ Senthil Kumaran | ✅ Senthil Kumaran |
| policy_number | POL-2024-33817 | ✅ POL-2024-33817 | ✅ POL-2024-33817 | ✅ POL-2024-33817 | ✅ POL-2024-33817 | ✅ POL-2024-33817 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-12-06 | ❌ None | ✅ 2026-12-06 | ✅ 2026-12-06 | ✅ 2026-12-06 | ✅ 2026-12-06 |
| incident_type | accident | ❌ None | ✅ accident | ✅ accident | ✅ accident | ✅ accident |
| incident_city | Madurai | ✅ Madurai | ✅ Madurai | ✅ Madurai | ✅ Madurai | ✅ Madurai |
| claim_amount | 48500 | ❌ None | ✅ 48500 | ✅ 48500 | ✅ 48500 | ✅ 48500 |
| vehicle_number | TN59AZ7781 | ✅ TN59AZ7781 | ✅ TN59AZ7781 | ✅ TN59AZ7781 | ✅ TN59AZ7781 | ✅ TN59AZ7781 |
| phone | +919443012876 | ✅ +919443012876 | ✅ +919443012876 | ✅ +919443012876 | ✅ +919443012876 | ✅ +919443012876 |

## Email 102

```
From: a.chandrasekar@example.com
Date: 03 Dec 2026
Subject: claim details

Hello,

Please find the details:
- Name: Abinaya Chandrasekar
- Policy: POL-2025-61094
- What happened: house flooded during the cyclone
- Where: Velachery, Chennai
- When: 29/11/2026
- Damage estimate: one lakh twenty thousand rupees
- Contact: 98400 55123

Thanks
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Abinaya Chandrasekar | ❌ None | ✅ Abinaya Chandrasekar | ✅ Abinaya Chandrasekar | ✅ Abinaya Chandrasekar | ✅ Abinaya Chandrasekar |
| policy_number | POL-2025-61094 | ✅ POL-2025-61094 | ✅ POL-2025-61094 | ✅ POL-2025-61094 | ✅ POL-2025-61094 | ✅ POL-2025-61094 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-11-29 | ✅ 2026-11-29 | ✅ 2026-11-29 | ✅ 2026-11-29 | ✅ 2026-11-29 | ✅ 2026-11-29 |
| incident_type | flood | ✅ flood | ✅ flood | ✅ flood | ✅ flood | ✅ flood |
| incident_city | Chennai | ✅ Chennai | ❌ Velachery, Chennai | ❌ Velachery, Chennai | ❌ Velachery, Chennai | ❌ Velachery, Chennai |
| claim_amount | 120000 | ❌ None | ✅ 120000 | ✅ 120000 | ✅ 120000 | ✅ 120000 |
| vehicle_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| phone | +919840055123 | ✅ +919840055123 | ✅ +919840055123 | ✅ +919840055123 | ✅ +919840055123 | ✅ +919840055123 |

## Email 103

```
From: prakash.r@example.com
Date: 11 Dec 2026
Subject: bike missing

Sir, en peru Prakash Ramalingam. My bike KA 05 MN 2231 got stolen near Hosur bus stand day before yesterday night. Policy number pol 2023 40512. Bike value is approx forty five thousand. Pls call 7019944310. Claim no CLM-554310 already created by your agent.

Prakash
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Prakash Ramalingam | ❌ None | ✅ Prakash Ramalingam | ✅ Prakash Ramalingam | ✅ Prakash Ramalingam | ✅ Prakash Ramalingam |
| policy_number | POL-2023-40512 | ✅ POL-2023-40512 | ✅ POL-2023-40512 | ✅ POL-2023-40512 | ✅ POL-2023-40512 | ✅ POL-2023-40512 |
| claim_number | CLM-554310 | ✅ CLM-554310 | ✅ CLM-554310 | ✅ CLM-554310 | ✅ CLM-554310 | ✅ CLM-554310 |
| incident_date | 2026-12-09 | ❌ 2026-12-10 | ❌ 2026-12-10 | ❌ 2026-12-10 | ❌ 2026-12-10 | ❌ 2026-12-10 |
| incident_type | theft | ✅ theft | ✅ theft | ✅ theft | ✅ theft | ✅ theft |
| incident_city | Hosur | ✅ Hosur | ✅ Hosur | ✅ Hosur | ✅ Hosur | ✅ Hosur |
| claim_amount | 45000 | ❌ None | ✅ 45000 | ✅ 45000 | ✅ 45000 | ✅ 45000 |
| vehicle_number | KA05MN2231 | ✅ KA05MN2231 | ✅ KA05MN2231 | ✅ KA05MN2231 | ✅ KA05MN2231 | ✅ KA05MN2231 |
| phone | +917019944310 | ✅ +917019944310 | ✅ +917019944310 | ✅ +917019944310 | ✅ +917019944310 | ✅ +917019944310 |

## Email 104

```
From: ravi.v@example.com
Date: 14 Dec 2026
Subject: Hospital claim for my mother

Dear team,

I am writing on behalf of my mother, Mrs. Kamala Venkatesan, who holds policy POL-2022-87745. She was admitted to a hospital in Trichy on 10 December with pneumonia and discharged today. The final bill is Rs. 2,18,750. You can reach me (her son Ravi) on +91 99620 11447.

Regards,
Ravi Venkatesan
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Kamala Venkatesan | ❌ None | ✅ Kamala Venkatesan | ✅ Kamala Venkatesan | ✅ Kamala Venkatesan | ✅ Kamala Venkatesan |
| policy_number | POL-2022-87745 | ✅ POL-2022-87745 | ✅ POL-2022-87745 | ✅ POL-2022-87745 | ✅ POL-2022-87745 | ✅ POL-2022-87745 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-12-10 | ❌ None | ✅ 2026-12-10 | ✅ 2026-12-10 | ✅ 2026-12-10 | ✅ 2026-12-10 |
| incident_type | hospitalisation | ✅ hospitalisation | ✅ hospitalisation | ✅ hospitalisation | ✅ hospitalisation | ✅ hospitalisation |
| incident_city | Trichy | ✅ Trichy | ✅ Trichy | ✅ Trichy | ✅ Trichy | ✅ Trichy |
| claim_amount | 218750 | ✅ 218750 | ✅ 218750 | ✅ 218750 | ✅ 218750 | ✅ 218750 |
| vehicle_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| phone | +919962011447 | ✅ +919962011447 | ✅ +919962011447 | ✅ +919962011447 | ✅ +919962011447 | ✅ +919962011447 |

## Email 105

```
From: farhana.b@example.com
Date: 05 Dec 2026
Subject: Claim - fire at shop

Hello,

This is Farhana Begum. There was a fire at my tailoring shop in Vellore on 2 Dec 2026. I first estimated the loss at 90,000 but after checking stock the actual loss is 1,35,000. Policy: POL-2024-12093. Phone: 8754321098.

Thank you
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Farhana Begum | ✅ Farhana Begum | ✅ Farhana Begum | ✅ FARHANA BEGUM | ✅ FARHANA BEGUM | ✅ FARHANA BEGUM |
| policy_number | POL-2024-12093 | ✅ POL-2024-12093 | ✅ POL-2024-12093 | ✅ POL-2024-12093 | ✅ POL-2024-12093 | ✅ POL-2024-12093 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-12-02 | ❌ None | ✅ 2026-12-02 | ✅ 2026-12-02 | ✅ 2026-12-02 | ✅ 2026-12-02 |
| incident_type | fire | ✅ fire | ✅ fire | ✅ fire | ✅ fire | ✅ fire |
| incident_city | Vellore | ✅ Vellore | ✅ Vellore | ✅ VELLORE | ✅ VELLORE | ✅ VELLORE |
| claim_amount | 135000 | ❌ None | ✅ 135000 | ✅ 135000 | ✅ 135000 | ✅ 135000 |
| vehicle_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| phone | +918754321098 | ✅ +918754321098 | ✅ +918754321098 | ✅ +918754321098 | ✅ +918754321098 | ✅ +918754321098 |

## Email 106

```
From: george.t@example.com
Date: 08 Dec 2026
Subject: accident claim

Hi,

George Thomas here, policy POL-2025-70021. On 07-Dec-2026 a bus (TN 01 N 4471) hit my car (TN 38 BZ 9020) at Gandhipuram, Coimbatore. The other party's insurer may contact you. Repairs: Rs. 82,300. Reach me at 9363012345.

George
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | George Thomas | ❌ None | ✅ George Thomas | ✅ George Thomas | ✅ George Thomas | ✅ George Thomas |
| policy_number | POL-2025-70021 | ✅ POL-2025-70021 | ✅ POL-2025-70021 | ✅ POL-2025-70021 | ✅ POL-2025-70021 | ✅ POL-2025-70021 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-12-07 | ✅ 2026-12-07 | ✅ 2026-12-07 | ✅ 2026-12-07 | ✅ 2026-12-07 | ✅ 2026-12-07 |
| incident_type | accident | ✅ accident | ✅ accident | ✅ accident | ✅ accident | ✅ accident |
| incident_city | Coimbatore | ✅ Coimbatore | ✅ Coimbatore | ✅ Coimbatore | ✅ Coimbatore | ✅ Coimbatore |
| claim_amount | 82300 | ❌ None | ✅ 82300 | ✅ 82300 | ✅ 82300 | ✅ 82300 |
| vehicle_number | TN38BZ9020 | ❌ TN01N4471 | ✅ TN38BZ9020 | ✅ TN38BZ9020 | ✅ TN38BZ9020 | ❌ TN01N4471 |
| phone | +919363012345 | ✅ +919363012345 | ✅ +919363012345 | ✅ +919363012345 | ✅ +919363012345 | ✅ +919363012345 |

## Email 107

```
From: mani.k@example.com
Date: 02 Dec 2026
Subject: claim

kitchen fire 30th nov salem, damage 27k, POL-2023-55190, mani kannan 6380099112
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Mani Kannan | ❌ None | ✅ mani kannan | ✅ mani kannan | ✅ mani kannan | ✅ mani kannan |
| policy_number | POL-2023-55190 | ✅ POL-2023-55190 | ✅ POL-2023-55190 | ✅ POL-2023-55190 | ✅ POL-2023-55190 | ✅ POL-2023-55190 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-11-30 | ❌ None | ❌ 2023-11-30 | ✅ 2026-11-30 | ✅ 2026-11-30 | ✅ 2026-11-30 |
| incident_type | fire | ✅ fire | ✅ fire | ✅ fire | ✅ fire | ✅ fire |
| incident_city | Salem | ❌ None | ✅ salem | ✅ salem | ✅ salem | ✅ salem |
| claim_amount | 27000 | ❌ None | ✅ 27000 | ✅ 27000 | ✅ 27000 | ✅ 27000 |
| vehicle_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| phone | +916380099112 | ✅ +916380099112 | ✅ +916380099112 | ✅ +916380099112 | ✅ +916380099112 | ✅ +916380099112 |

## Email 108

```
From: sujatha.n@example.com
Date: 12 Dec 2026
Subject: Claim for hospitalisation

Dear Sir/Madam,

My name is Sujatha Narayanan (policy POL-2024-90876). I work in Bengaluru but I was hospitalised in Erode for typhoid from 4th December 2026. Total hospital bill was INR 64,200. Office landline 080-41234567 (don't call this), mobile 9845012399.

Thanks,
Sujatha
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Sujatha Narayanan | ✅ Sujatha Narayanan | ✅ Sujatha Narayanan | ✅ Sujatha Narayanan | ✅ Sujatha Narayanan | ✅ Sujatha Narayanan |
| policy_number | POL-2024-90876 | ✅ POL-2024-90876 | ✅ POL-2024-90876 | ✅ POL-2024-90876 | ✅ POL-2024-90876 | ✅ POL-2024-90876 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 |
| incident_type | hospitalisation | ✅ hospitalisation | ✅ hospitalisation | ✅ hospitalisation | ✅ hospitalisation | ✅ hospitalisation |
| incident_city | Erode | ✅ Erode | ✅ Erode | ✅ Erode | ✅ Erode | ✅ Erode |
| claim_amount | 64200 | ✅ 64200 | ✅ 64200 | ✅ 64200 | ✅ 64200 | ✅ 64200 |
| vehicle_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| phone | +919845012399 | ✅ +919845012399 | ✅ +919845012399 | ✅ +919845012399 | ✅ +919845012399 | ✅ +919845012399 |

## Email 109

```
From: legal@raghavan-associates.example
Date: 10 Dec 2026
Subject: Ref CLM-201877 / POL-2022-44310

Dear Claims Officer,

We act for our client Mr. Raghavan Iyengar in respect of claim CLM-201877 under policy POL-2022-44310. Our client's vehicle, registration TN 72 CD 1180, was stolen from Tirunelveli Junction parking on 25.11.2026. The insured declared value, which our client claims in full, is Rs. 3,90,000. Please direct correspondence to our office at +91 94430 78812.

Yours faithfully,
Raghavan & Associates
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Raghavan Iyengar | ❌ None | ✅ Raghavan Iyengar | ✅ Raghavan Iyengar | ✅ Raghavan Iyengar | ✅ Raghavan Iyengar |
| policy_number | POL-2022-44310 | ✅ POL-2022-44310 | ✅ POL-2022-44310 | ✅ POL-2022-44310 | ✅ POL-2022-44310 | ✅ POL-2022-44310 |
| claim_number | CLM-201877 | ✅ CLM-201877 | ✅ CLM-201877 | ✅ CLM-201877 | ✅ CLM-201877 | ✅ CLM-201877 |
| incident_date | 2026-11-25 | ✅ 2026-11-25 | ✅ 2026-11-25 | ✅ 2026-11-25 | ✅ 2026-11-25 | ✅ 2026-11-25 |
| incident_type | theft | ✅ theft | ✅ theft | ✅ theft | ✅ theft | ✅ theft |
| incident_city | Tirunelveli | ✅ Tirunelveli | ✅ Tirunelveli | ✅ Tirunelveli | ✅ Tirunelveli | ✅ Tirunelveli |
| claim_amount | 390000 | ❌ None | ✅ 390000 | ✅ 390000 | ✅ 390000 | ✅ 390000 |
| vehicle_number | TN72CD1180 | ✅ TN72CD1180 | ✅ TN72CD1180 | ✅ TN72CD1180 | ✅ TN72CD1180 | ✅ TN72CD1180 |
| phone | +919443078812 | ✅ +919443078812 | ✅ +919443078812 | ✅ +919443078812 | ✅ +919443078812 | ✅ +919443078812 |

## Email 110

```
From: voicebot@demosure.example
Date: 13 Dec 2026
Subject: Voice note transcript

um hello this is uh Lakshmi Prabhu calling about my policy P O L two zero two four dash six six one zero two, there was flooding in our house in erode on the eleventh of december and the damage is around three lakh rupees, my number is nine eight four three one two three four five six, thank you
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Lakshmi Prabhu | ❌ None | ✅ Lakshmi Prabhu | ✅ Lakshmi Prabhu | ✅ Lakshmi Prabhu | ✅ Lakshmi Prabhu |
| policy_number | POL-2024-66102 | ❌ None | ✅ POL-2024-66102 | ✅ POL-2024-66102 | ✅ POL-2024-66102 | ✅ POL-2024-66102 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-12-11 | ❌ None | ✅ 2026-12-11 | ✅ 2026-12-11 | ✅ 2026-12-11 | ✅ 2026-12-11 |
| incident_type | flood | ✅ flood | ✅ flood | ✅ flood | ✅ flood | ✅ flood |
| incident_city | Erode | ❌ None | ✅ Erode | ✅ Erode | ✅ Erode | ✅ Erode |
| claim_amount | 300000 | ❌ None | ✅ 300000 | ✅ 300000 | ✅ 300000 | ✅ 300000 |
| vehicle_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| phone | +919843123456 | ❌ None | ✅ +919843123456 | ✅ +919843123456 | ✅ +919843123456 | ✅ +919843123456 |

## Email 111

```
From: arjun.s@example.com
Date: 06 Dec 2026
Subject: Accident - repair + towing

Hi team,

Arjun Sekar, POL-2025-38821. My car KA 51 MJ 6672 skidded and hit a divider on the Salem-Bengaluru highway near Krishnagiri on Dec 4, 2026. Garage estimate Rs. 61,000 plus towing Rs. 4,500, so I am claiming Rs. 65,500 in total. Phone: 9886123450.

Arjun
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Arjun Sekar | ❌ None | ✅ Arjun Sekar | ✅ Arjun Sekar | ✅ Arjun Sekar | ✅ Arjun Sekar |
| policy_number | POL-2025-38821 | ✅ POL-2025-38821 | ✅ POL-2025-38821 | ✅ POL-2025-38821 | ✅ POL-2025-38821 | ✅ POL-2025-38821 |
| claim_number | None | ✅ None | ✅ None | ✅ None | ✅ None | ✅ None |
| incident_date | 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 | ✅ 2026-12-04 |
| incident_type | accident | ✅ accident | ✅ accident | ✅ accident | ✅ accident | ✅ accident |
| incident_city | Krishnagiri | ❌ Salem | ❌ Salem-Bengaluru | ❌ Salem-Bengaluru | ❌ Salem-Bengaluru | ❌ Salem-Bengaluru |
| claim_amount | 65500 | ❌ 61000 | ✅ 65500 | ✅ 65500 | ✅ 65500 | ✅ 65500 |
| vehicle_number | KA51MJ6672 | ✅ KA51MJ6672 | ✅ KA51MJ6672 | ✅ KA51MJ6672 | ✅ KA51MJ6672 | ✅ KA51MJ6672 |
| phone | +919886123450 | ✅ +919886123450 | ✅ +919886123450 | ✅ +919886123450 | ✅ +919886123450 | ✅ +919886123450 |

## Email 112

```
From: bhuvana.m@example.com
Date: 16 Dec 2026
Subject: Theft claim

Hello,

I am Bhuvana Murthy. My scooter TN 09 CY 3345 was stolen from my apartment parking in Chennai last Saturday. FIR is filed. Policy POL-2023-71450, claim reference CLM-660917. Claim amount Rs. 72,000. Contact 9500012678.

Thanks
```

| field | truth | rules (regex) | LLM, prompt only | LLM + JSON schema | LLM + schema + validation/retry | hybrid: rules for ids + validated LLM |
|---|---|---|---|---|---|---|
| claimant_name | Bhuvana Murthy | ✅ Bhuvana Murthy | ✅ Bhuvana Murthy | ✅ Bhuvana Murthy | ✅ Bhuvana Murthy | ✅ Bhuvana Murthy |
| policy_number | POL-2023-71450 | ✅ POL-2023-71450 | ✅ POL-2023-71450 | ✅ POL-2023-71450 | ✅ POL-2023-71450 | ✅ POL-2023-71450 |
| claim_number | CLM-660917 | ✅ CLM-660917 | ✅ CLM-660917 | ✅ CLM-660917 | ✅ CLM-660917 | ✅ CLM-660917 |
| incident_date | 2026-12-12 | ✅ 2026-12-12 | ❌ 2026-12-11 | ❌ 2026-12-11 | ✅ 2026-12-12 | ✅ 2026-12-12 |
| incident_type | theft | ✅ theft | ✅ theft | ✅ theft | ✅ theft | ✅ theft |
| incident_city | Chennai | ✅ Chennai | ✅ Chennai | ✅ Chennai | ✅ Chennai | ✅ Chennai |
| claim_amount | 72000 | ❌ None | ✅ 72000 | ✅ 72000 | ✅ 72000 | ✅ 72000 |
| vehicle_number | TN09CY3345 | ✅ TN09CY3345 | ✅ TN09CY3345 | ✅ TN09CY3345 | ✅ TN09CY3345 | ✅ TN09CY3345 |
| phone | +919500012678 | ✅ +919500012678 | ✅ +919500012678 | ✅ +919500012678 | ✅ +919500012678 | ✅ +919500012678 |
