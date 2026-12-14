# Monday R&D brief: solid-state lithium-metal batteries

Scope: the five records supplied (IDs below). Stack-pressure screen: result counts as meeting the limit only if a reported pressure is at or below 5 MPa. Missing items are marked Unknown.

## Three takeaways

1. **Only one primary result reports a pressure under the 5 MPa limit, and it sits right at the limit.** The polymer-electrolyte pouch cells of pap_mq9kzgn4jj35 were stacked at "700 kg (4.9 x 10^6 Pa)" [3]. The headline 13,000-cycle coin-cell result has no stated pressure [3], and the two other cell papers (pap_8rti710q9eaj, pap_1je4ptjrffr1) report none in the text I could access [4][5].
2. **The sulfide/halide literature is mostly benchmarked far above 5 MPa.** The mini-review marks ~10 MPa as its low-pressure regime and >25 MPa as high. Sulfides typically need >20 MPa to exceed ~1.5 mA cm-2 critical current density, and only hybrid halide-on-sulfide designs are said to do better at lower pressure, without numbers [1]. The one low-pressure demonstration in the electro-chemo-mechanical review (a cited study at 1 MPa) used a negative-stress NMC622 cathode: >200 cycles, 99% retention, 5 mAh cm-2 [2].
3. **Headline cycle counts are not comparable with practical conditions.** The 13,000-cycle result uses a 1.0 mg cm-2 NCM811 cathode against 450 um Li. Pouch cells with 50 um Li on Cu and higher loading give 93% retention after 200 cycles and 82% after 360 cycles [3]. The other two polymer/composite papers give hours or cycles with no pressure or Li-thickness data [4][5].

## Evidence table

| Source ID | Material | Format | Li thickness | Pressure | Cycles | <= 5 MPa? | Limitations |
|---|---|---|---|---|---|---|---|
| pap_fogxwzgngipc [1] | Sulfide and halide SEs vs Li; hybrid halide/sulfide | Mini-review | Unknown | ~10 MPa "low" and >25 MPa "high" regimes; sulfide >20 MPa for >1.5 mA cm-2 | Unknown | No: lowest regime ~10 MPa | Narrative; pressure figure adapted from other work; no cell data |
| pap_syz5muzcja4q [2] | ASSLMBs; NMC622 negative-stress cathode example | Review; cited ASSLMB cell | Unknown | 1 MPa (cited example); other cited work spans 0.1 to >50 MPa | >200 cycles, 99% retention (5 mAh cm-2, 1.25 mA cm-2) | Yes for the cited example only | Secondary reporting; electrolyte not given in passage; mixes pressures |
| pap_8rti710q9eaj [4] | PPy-regulated polymer electrolyte (PPyPL), LiTFSI; Li//LFP and Li//NCM811 | Full cells, format Unknown | Unknown | Unknown | >8000 h plating/stripping (hours); cell cycles Unknown | Cannot assess | Abstract only; no conditions |
| pap_mq9kzgn4jj35 [3] | PVDF/LATP/proton-doped polyaniline polymer electrolyte; Li//NCM811 | CR2032 coin; pouch | 450 um (coin); 50 um on Cu (pouch) | Coin Unknown; pouch 4.9 MPa as stated | 13,000 (coin, 1800 mA g-1); 93% at 200 and 82% at 360 (pouch) | Pouch: yes (marginal); coin: not confirmed | 1.0 mg cm-2 cathode, thick Li; 700 kg to 4.9 MPa not reproducible from stated areas |
| pap_1je4ptjrffr1 [5] | In-situ polymer layer plus LLZTO layer, SN, LiTFSI (MVFS-CSE); NCM811/Li | Injected in-situ cell; format Unknown | Unknown | Unknown | 500 cycles, 87.5% retention at 0.5C; Li//Li >1600 h | Cannot assess | Abstract/highlights only |

Other reported values (conductivity, transference number, areal capacity) are in the CSV.

## Gaps

- Pressure is missing for 2 of 3 cell papers, and the 13,000-cycle result has no pressure. A 5 MPa screen cannot be completed for them without full texts.
- Li thickness is reported by only one paper [3]. Excess Li inflates cycle life, so no cross-paper comparison on Li inventory is possible.
- No record pairs sulfide/halide ceramic electrolytes with <= 5 MPa cycling data. The only ceramic-class low-pressure evidence is a single secondhand 1 MPa example [2].
- The two reviews say standardised reporting is needed: pressure, areal capacity and current density [1][2].
- The 4.9 MPa figure in [3] should be checked against the contact area. By my calculation 700 kgf is about 6.5 MPa over the 3 x 3.5 cm cathode and about 2.5 MPa over the 5 x 5.5 cm electrolyte.

## Meeting question

Which of these systems keeps its cycle life at <= 5 MPa with Li of 50 um or less, and do we have the cell-level pressure and contact-area data to test that?

## Sources

[1] A. Tron, "Interface failure mechanisms and engineering strategies in sulfide and halide solid electrolytes for lithium metal solid-state batteries," 2026. https://doi.org/10.3389/fbael.2026.1844424
[2] Q. Li et al., "Electro-chemo-mechanical coupling in all-solid-state lithium metal batteries: from stress generation to failure mitigation," Batteries, 2026. https://doi.org/10.3390/batteries12100392
[3] X. An et al., "Electron delocalization-driven high dielectric electrolyte for solid-state lithium metal batteries," Nature Communications, 2026. https://doi.org/10.1038/s41467-026-77650-6
[4] Z. Sun et al., "Polypyrrole as dissociation promoter and interface stabilizer of solid polymer electrolytes for solid-state Li metal batteries," Advanced Materials, 2026. https://doi.org/10.1002/adma.75225
[5] Y. Sun et al., "In-situ fabrication of an interface-integrated asymmetric bilayer composite solid electrolyte for high-performance lithium metal batteries," Journal of Energy Storage, 2026. https://doi.org/10.1016/j.est.2026.125066
