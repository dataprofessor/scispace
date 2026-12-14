The brief is below. Only one primary result reports a pressure under 5 MPa, and at 4.9 MPa it sits right at the limit. I read the open full text of three papers (pap_fogxwzgngipc, pap_syz5muzcja4q, pap_mq9kzgn4jj35). For pap_8rti710q9eaj and pap_1je4ptjrffr1 I had only the abstract and highlights, because I found no open full text. I counted a result as meeting the limit only if a reported pressure is 5 MPa or lower.

## Three takeaways

1. **Only the pouch cells of pap_mq9kzgn4jj35 meet the limit.** They were stacked at "700 kg (4.9 × 10^6 Pa)" [An et al.](https://doi.org/10.1038/s41467-026-77650-6) [1]. The 13,000-cycle coin-cell result has no stated pressure. The two other cell papers report none in the text I could access [Sun et al.](https://doi.org/10.1002/adma.75225) [2] [Sun et al.](https://doi.org/10.1016/j.est.2026.125066) [3].
2. **The sulfide/halide literature is mostly benchmarked well above 5 MPa.**
   - The mini-review marks about 10 MPa as its low-pressure regime and above 25 MPa as high. Sulfides typically need more than 20 MPa to exceed about 1.5 mA cm⁻² critical current density. Hybrid halide-on-sulfide designs are said to do better at lower pressure, without numbers [Tron](https://doi.org/10.3389/fbael.2026.1844424) [4].
   - The one low-pressure demonstration is a cited study at 1 MPa. It used a negative-stress NMC622 cathode and ran more than 200 cycles with 99% retention at 5 mAh cm⁻² [Li et al.](https://doi.org/10.3390/batteries12100392) [5].
3. **The headline cycle counts are not comparable with practical conditions.** The 13,000 cycles use a 1.0 mg cm⁻² NCM811 cathode and 450 µm Li. The pouch cells use 50 µm Li on Cu and retain 93% after 200 cycles and 82% after 360 cycles [An et al.](https://doi.org/10.1038/s41467-026-77650-6) [1].

## Evidence table

| Source ID | Material | Format | Li thickness | Pressure | Cycles | ≤ 5 MPa? | Limitations |
|---|---|---|---|---|---|---|---|
| pap_fogxwzgngipc | Sulfide and halide solid electrolytes vs Li; hybrid halide/sulfide | Mini-review | Unknown | About 10 MPa "low" and above 25 MPa "high" regimes | Unknown | No (lowest regime about 10 MPa) | Narrative; pressure figure adapted from other work; no cell data |
| pap_syz5muzcja4q | All-solid-state Li-metal batteries; NMC622 negative-stress cathode example | Review; cited cell | Unknown | 1 MPa (cited example); other cited work spans 0.1 to above 50 MPa | More than 200 cycles, 99% retention | Yes, for the cited example only | Secondary reporting; electrolyte not named in the passage |
| pap_8rti710q9eaj | Polypyrrole-regulated polymer electrolyte with LiTFSI; Li‖LFP and Li‖NCM811 | Full cells, format Unknown | Unknown | Unknown | More than 8000 h plating/stripping (hours); cell cycles Unknown | Cannot assess | Abstract only |
| pap_mq9kzgn4jj35 | PVDF/LATP/proton-doped polyaniline polymer electrolyte; Li‖NCM811 | CR2032 coin cells and pouch cells | 450 µm (coin); 50 µm on Cu (pouch) | Coin cells Unknown; pouch 4.9 MPa as stated | 13,000 (coin); 93% at 200 and 82% at 360 (pouch) | Pouch yes (marginal); coin not confirmed | Thick Li and low cathode loading in the headline result; the 4.9 MPa figure is unverified |
| pap_1je4ptjrffr1 | In-situ polymer layer plus LLZTO layer, succinonitrile, LiTFSI; NCM811/Li | In-situ polymerised cell; format Unknown | Unknown | Unknown | 500 cycles at 0.5C, 87.5% retention; Li‖Li more than 1600 h | Cannot assess | Abstract and highlights only |

Conductivity, transference number and areal capacity values are in the CSV.

## Gaps

- Pressure is missing for two of the three cell papers. The 5 MPa screen cannot be completed for them without full texts.
- Only pap_mq9kzgn4jj35 reports Li thickness. Excess Li inflates cycle life, so Li inventory cannot be compared across papers.
- No record pairs a sulfide or halide ceramic electrolyte with cycling data at 5 MPa or below. The only ceramic-class low-pressure evidence is one secondhand 1 MPa example.
- Both reviews call for standardised reporting of pressure, areal capacity and current density.
- The 4.9 MPa figure should be checked against the contact area. By my calculation, 700 kgf is about 6.5 MPa over the 3 × 3.5 cm cathode and about 2.5 MPa over the 5 × 5.5 cm electrolyte.

## Meeting question

Which of these systems keeps its cycle life at 5 MPa or below with Li of 50 µm or less? Do we have the cell-level pressure and contact-area data to test that?