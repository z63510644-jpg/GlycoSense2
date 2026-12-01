# Clinical safety and validation plan

## Current intended use

GlycoSense2 is an educational prototype that displays laboratory reference-range comparisons and a separate, non-validated lifestyle indicator score. It is not a medical device, diagnostic service, screening recommendation, or substitute for a clinician.

## Laboratory reference logic

The educational interpretation endpoint compares supplied values with the American Diabetes Association (ADA) Standards of Care in Diabetes—2026, Section 2:
- HbA1c: 5.7–6.4% is the prediabetes range; 6.5% or higher is the diabetes range.
- Fasting plasma glucose: 100–125 mg/dL is the prediabetes range; 126 mg/dL or higher is the diabetes range.
- 2-hour plasma glucose during a standardized 75-g OGTT: 140–199 mg/dL is the prediabetes range; 200 mg/dL or higher is the diabetes range.

Reference: https://doi.org/10.2337/dc26-s002

These thresholds are not a diagnosis. In the absence of unequivocal hyperglycemia, abnormal results require confirmatory testing. The current prototype does not verify laboratory method, sample type, fasting status, OGTT protocol, symptoms, pregnancy status, interfering conditions, or clinical history. It therefore must not independently classify a person as having diabetes.

## Required clinical validation before any diagnostic claim

1. Define intended use, users, care setting, target population, exclusions, and clinical workflow with licensed clinicians.
2. Obtain ethics approval and lawful access to representative, de-identified, high-quality clinical data with documented reference diagnoses and laboratory methods.
3. Separate development, tuning, and external validation cohorts by person and preferably by site/time; prevent leakage and repeated-person overlap.
4. Compare predictions with an appropriate clinician-adjudicated reference standard.
5. Pre-specify sensitivity, specificity, PPV, NPV, calibration, ROC-AUC, confidence intervals, subgroup performance, missing-data handling, and failure criteria.
6. Evaluate performance across age groups, sex, geography, relevant comorbidities, pregnancy status where applicable, and laboratory platforms; do not extrapolate beyond the validated population.
7. Conduct prospective workflow and human-factors evaluation, including false-negative and false-positive harm analysis.
8. Obtain regulatory and legal review for the intended country and product claims before any real-world clinical deployment.
9. Establish monitoring, versioning, incident reporting, data governance, security, and periodic re-validation.

## Machine-learning stability experiment

The optional 1,000-run endpoint performs repeated stratified 80/20 holdout evaluations on the same 768-row Pima dataset. The splits overlap and are not 1,000 independent datasets. The summary is a measure of resampling stability only; it is not external validation, clinical validation, or evidence of suitability for diagnosis.

## Current limitations

- The Pima dataset contains 768 women aged 21 years or older from one community.
- The ML model uses glucose from the 2-hour OGTT, BMI, and age only.
- The current prototype has no representative local clinical cohort or independent external validation.
- Clinical interpretation is limited to adult, non-pregnant reference thresholds and cannot account for all conditions that affect HbA1c or plasma glucose.
- No patient data should be used to make treatment decisions through this prototype.

## Release gate

Do not remove the educational-only warnings, call the system a diagnostic tool, or use it to make care decisions until the validation program above is completed and qualified clinical/regulatory reviewers approve the intended use.
