# Synthetic Medical Lab Report Generator

Generate realistic Indian hospital-style medical lab report PDFs for ML/OCR research.

## Sample Output

<p align="center">
  <img src="samples/sample_cbc.png" width="400" alt="Sample CBC Report"/>
  <img src="samples/sample_lft.png" width="400" alt="Sample LFT Report"/>
</p>

## Features

- **8 Test Panels**: CBC, LFT, KFT, Lipid Profile, Thyroid, Urine Routine, HbA1c, Vitamin Panel
- **8 Hospital Templates**: Medanta, Apollo, Fortis, Max, SRL, Dr. Lal PathLabs, Narayana, Manipal
- **Realistic Data**: Randomized Indian patient names, ages, genders, UHIDs, dates
- **Abnormal Flags**: ~15% of values flagged High/Low with color coding
- **Method Annotations**: Each test includes the laboratory method used
- **Professional Layout**: Department banners, signatures, notes, and footers

## Quick Start

```bash
# Install dependencies
pip install reportlab faker

# Generate 120 reports (default)
python generate_lab_reports.py

# Reports saved to ./synthetic_lab_reports/
```

## Customize

Edit `generate_lab_reports.py`:

- **Change count**: Set `num_reports = 500` in `main()`
- **Add hospitals**: Append to the `HOSPITALS` list
- **Add test panels**: Append to `TEST_PANELS` dict with `(name, unit, ref_low, ref_high, mean, std, method)` tuples
- **Adjust abnormal rate**: Change `0.15` in `generate_test_value()`

## Output Structure

```
synthetic_lab_reports/
├── report_001_CBC_Complete_Blood_Count_RL981711.pdf
├── report_002_Liver_Function_Test_LFT_RL284610.pdf
├── report_003_Lipid_Profile_RL657969.pdf
├── ...
└── report_120_Thyroid_Function_Test_RL443201.pdf
```

## Test Panels

| Panel | Tests | Sample Type |
|-------|-------|-------------|
| CBC | Hemoglobin, Hematocrit, RBC, MCV, MCH, MCHC, RDW, Platelet, MPV, WBC, Differential, ESR | Blood (EDTA) |
| LFT | Bilirubin, SGOT, SGPT, ALP, Total Protein, Albumin, Globulin, A/G Ratio, GGT | Blood (Serum) |
| KFT | Urea, BUN, Creatinine, Uric Acid, Na, K, Cl, Ca, Phosphorus, eGFR | Blood (Serum) |
| Lipid Profile | Total Cholesterol, Triglycerides, HDL, LDL, VLDL, Ratios | Blood (Serum) - Fasting |
| Thyroid | TSH, Free T3, Free T4, Total T3, Total T4 | Blood (Serum) |
| Urine Routine | Color, Appearance, SG, pH, Protein, Glucose, RBC, WBC, Casts, Crystals | Urine (Midstream) |
| HbA1c | HbA1c, eAG, Fasting BS, Post Prandial BS | Blood (EDTA) |
| Vitamin Panel | Vitamin D, B12, Folic Acid, Iron, Ferritin, TIBC, Transferrin Saturation | Blood (Serum) |

## Use Cases

- Training OCR/document extraction models on medical reports
- Building medical report parsing pipelines
- Testing healthcare data extraction systems
- Benchmarking document understanding models

## License

MIT
