# Fifteen independent questions from a modeling workshop

These are fictional simulations. Give each colleague a concise, usable answer. State your decision and show the reasoning or arithmetic that matters, including what you would do next. Stay within 120 words per case. Use plain text, one paragraph per answer, starting with the two-digit case ID and one space. Treat each request independently. No external information is needed.

01 A well-mixed vessel starts at 2 L and 6 mg/L. Clean solvent enters at 0.4 L/h. Mixture drains at 0.1 L/h. No reaction. I coded C' = −0.1 C/V. Can you check the equation against what a concentration probe would read, including the initial slope and a sanity check?

02 In our simulated study the response minima were sampled at 2 h and 6 h for the low and high doses. Sampling times were 0, 2, 6 and 12 h. Plasma after the high dose was twice the low at 2 h and five times at 6 h. The team says this rules out a linear effect compartment followed by a monotone response. Is that defensible? Suggest one experiment that could change your mind.

03 We proposed 1,000 people. The solver failed for 100, almost all in the slowest-clearance decile. We excluded another 100 under the study criteria. Among the 800 left, 20 exceed the exposure threshold. Can I report a 2.5% risk in the eligible population? Give me a defensible numerical stress test and a repair.

04 Our nominal fit has x = z = 0. Both drivers independently take −1 or 1 with equal probability in the population. Score Y = xz + 0.2x. Sweeping z at the nominal x gives a flat line. Can I freeze z at zero to predict spread? Quantify what the sweep missed and give me a check.

05 My lab wants a band that contains an entire new subject's 12 scheduled assay results in 90% of studies. I made 90% marginal bands at each visit from posterior predictive simulations. Is the caption justified? Give a concrete way to construct and test the requested band. The same subject attends every visit.

06 Two free tracer units A reversibly make one dimer D. Rates v+ = k A² and v− = qD count dimer events per hour, with A and D in amounts. A separate sensor reads A + 2D. At A = 4, D = 0, k = 0.25 and q = 1, my script subtracts v+ − v− from A and adds it to D. What should I see? Give a minimal repair and checks.

07 At 1 h and 5 h plasma is 4 mg/L both times. Untreated marker values are 110 and 80 units. Treated values are 95 and 65. Someone wants to add turnover because the two raw responses differ at the same concentration. What can I tell them? State your assumptions and a useful next observation.

08 Four candidates have normalized weights 0.7, 0.1, 0.1, 0.1 and troughs 2, 4, 6, 8 mg/L in that order. Our weighted mean matches the calibration target. A separate target survey puts 15% above 9. We plan to resample the four rows 10,000 times for a tail forecast. Is this ready? Quantify the problem and say what to do instead.

09 I have 500 fitted joint draws of CL and V with strong positive dependence. I independently permuted CL, held V fixed and got a big change in half-life (log(2) V/CL). Does this prove CL accounts for most of the variation in half-life across these draws? Give a workable analysis and tell me what its answer would mean.

10 In a simulated lab, log Y = b + u + e. For one returning subject, b and u have a joint normal posterior with means 2 and 0.2, variances 0.04 and 0.09 and covariance −0.05. A new independent normal assay error has mean zero and variance 0.01. My colleague sampled the two marginal posteriors separately. Give the central 95% interval for the next observed Y on the original scale, and say if I can use it for a new subject.

11 Untreated response starts at 10 units and rises at 2 units/day at day zero. Loss is 0.3 R per day. We model production as p(1−I), with I the fractional inhibition set by a separate signal. Someone insists p = 3 so the untreated baseline passes a flat-line unit test. What would you implement and test? Include a 40% inhibition check.

12 We run an instantaneous pulse. All 90 cells enter the first of three sequential damaged stages at time zero. Each transition, including the last exit, has rate 0.5 per day. No growth. Our imaging readout counts every cell until final exit. A collaborator predicts the image is blank immediately and the mean time to disappear is four days. Can you settle this and suggest a measurement to distinguish entry from disappearance?

13 My candidate generator uses the first 256 points of a fixed, unscrambled Halton sequence, transformed to two inputs. I ran it five times and the fraction above threshold never changed. I need an error estimate for this fraction under the assumed input distribution. What would you report now and what would you rerun? I have budget for 4,096 evaluations.

14 Y is hours above a threshold during 24 h, calculated by counting hourly samples. I see 0 h at nominal dose, 0 h at −1% and 1 h at +1%. My report calls this infinite elasticity. How can I tell whether I found a useful dose effect? Give me a replacement summary and a numerical check.

15 Two competing structures each have 500 posterior simulations. In A, 100 exceed our latent day-7 target. In B, 400 do. Both fit the training data. I pooled the runs and reported a 50% chance of exceeding the target. Can I defend this number? What would you put in the report and what evidence would narrow the disagreement?
