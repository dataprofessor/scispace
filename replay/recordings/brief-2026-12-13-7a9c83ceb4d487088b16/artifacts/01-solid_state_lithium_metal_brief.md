# Monday R&D brief: solid-state lithium-metal batteries

Scope: 19 supplied records (2026), read from their abstracts retrieved by DOI. 11 are experimental papers and 8 are reviews or accounts. Anything not in an abstract is marked Unknown.

## Three takeaways

1. **The 5 MPa stack-pressure check cannot be passed or failed by any record.** None of the 19 abstracts reports a stack or cell pressure, so none can be confirmed as at or below 5 MPa. The reviews treat stack pressure as a key variable: pap_syz5muzcja4q lists regulated stack pressure as a mitigation and asks for standardised testing under practical conditions [1]. The only MPa figure in an experimental abstract, 19.40 MPa in pap_4okicxspubhq, is the electrolyte's mechanical strength and not a cell pressure [2].
2. **Polymer and composite electrolytes give the longest reported cycling, but the tests are not comparable.** Examples are >13000 cycles at 1800 mA/g for pap_mq9kzgn4jj35 [3], 90.5% retention after 1500 cycles for pap_psj1bgwg1ta7 [4] and 86.8% after 1000 cycles for pap_ffpwux4bw1zb [5]. Cathode, C-rate, temperature and retention basis all differ. pap_psj1bgwg1ta7 is a solvent-lean PVDF system, so it is quasi-solid. Treat the numbers as screening-level only.
3. **Practical-cell claims are the least documented.** pap_ryu2wiy8c1qt reports a 5 um electrolyte, 5.4 mAh cm-2 and 573 Wh/kg in a pouch cell [6]. pap_04mwg9oon0m5 reports a 10 um electrolyte, 521.6 Wh/kg and an 'ultrathin' Li anode [7]. Neither abstract gives the lithium thickness value or the pressure. Both quantities set the energy-density figure and its credibility. No record reports a numeric lithium thickness.

## Evidence table

Pressure check = whether the reported stack pressure is at or below 5 MPa. Electrolyte thicknesses (5, 10, 40 um) are not lithium thickness.

| Source ID | Material | Format | Li thickness | Pressure (5 MPa check) | Cycles | Limitations |
|---|---|---|---|---|---|---|
| pap_p2f5dagyg310 [8] | In situ polymerized (cross-linked polymer) electrolytes | Review/Account; cell formats discussed (abstract gives no cell data) | Unknown | Unknown: not verifiable | Unknown | Account of the authors' own work; abstract (truncated in record) gives no numeric Li thickness, pressure or cycle data. |
| pap_60wdpaw04tnb [9] | Garnet LLZO ceramic electrolyte | Review | Unknown | Unknown: not verifiable | Unknown | No quantitative data in abstract. |
| pap_70peygvy7k1a [10] | UV-polymerized PEGDA/TEGDME composite polymer electrolyte, LiTFSI/LiDFOB, PDA@LLZAO filler | Li\|\|Li symmetric cells and LiFePO4 full cells (cell type not stated) | Unknown | Unknown: not verifiable | ~95% retention after 600 cycles (LFP, room temperature); Li\|\|Li >600 h at 0.1 mA cm-2/0.1 mAh cm-2 | Plasticised (TEGDME) and additive-containing, so not strictly solid; low current density; pressure and Li thickness not reported. |
| pap_fogxwzgngipc [11] | Sulfide and halide solid electrolytes | Mini-review | Unknown | Unknown: not verifiable | Unknown | No quantitative data in abstract. |
| pap_ryu2wiy8c1qt [6] | 5 um-thick electrolyte with ML-screened high-entropy interphase; Li\|\|NCM811 | Pouch cell (plus Li plating/stripping tests) | Unknown | Unknown: not verifiable | Plating/stripping 850 h at 3 mA cm-2; full-cell cycle count Unknown | The 5 um is electrolyte thickness, not Li thickness; no pressure or full-cell cycle life in abstract; Wh/kg basis unknown. |
| pap_syz5muzcja4q [1] | General all-solid-state Li-metal systems | Review | Unknown | No value in abstract; stack-pressure evolution and regulated stack pressure are discussed | Unknown | Abstract gives no pressure value, so the 5 MPa limit cannot be checked from this record. |
| pap_v8awq60eb9x6 [12] | Li metal anode designs, solid electrolytes, cathode matching | Review | Unknown | Unknown: not verifiable | Unknown | General review, no quantitative data in abstract; covers liquid and solid systems. |
| pap_fvulfh9nz724 [13] | Doped oxide solid electrolytes (computational screening) | Review | Unknown | Unknown: not verifiable | Unknown | No quantitative data in abstract; doping effects are system-dependent. |
| pap_bfgtya5q90j6 [14] | Li metal anodes; garnet, sulfide, halide electrolytes; alloy anodes and interlayers | Review (liquid, solid-state, anode-free) | Unknown | Unknown: not verifiable | Unknown | No quantitative data in abstract; mixed liquid and solid scope. |
| pap_8rti710q9eaj [15] | Polypyrrole-regulated solid polymer electrolyte (PPyPL), LiTFSI | Li\|\|Li and Li\|\|LFP / Li\|\|NCM811 full cells (format not stated) | Unknown | Unknown: not verifiable | Li plating/stripping >8000 h; full-cell cycle count Unknown (abstract says 'durable cycling') | No full-cell cycle numbers, pressure, Li thickness or current density in abstract. |
| pap_uif68y0b7rvf [16] | Cyanoacrylate-based (non-ether) polymer electrolyte; Li\|\|NCM811 | Li\|\|NCM811 cells (format not stated) | Unknown | Unknown: not verifiable | 88.2% after 500 cycles (4.3 V, 3C); 80.1% after 350 cycles (4.5 V, 1C) | Pressure, Li thickness and temperature not reported in abstract. |
| pap_mq9kzgn4jj35 [3] | Polymer electrolyte with proton-doped polyaniline; Li\|\|NCM811 | Li\|\|NCM811 cells (format not stated) | Unknown | Unknown: not verifiable | >13000 cycles at 1800 mA/g, -40 to 45 C range | Capacity retention at 13000 cycles, temperature of that test, pressure and Li thickness not given in abstract. |
| pap_3qnvrzp8nufe [17] | PEO/LiTFSI-Mg(1-x)LixF2 composite electrolyte; LFP | Li\|\|Li and Li\|\|LFP cells (format not stated) | Unknown | Unknown: not verifiable | 98% retention after 300 cycles at 0 C; Li\|\|Li >2650 h at 0 C | Low conductivity; pressure, Li thickness and C-rate not given in abstract. |
| pap_04mwg9oon0m5 [7] | Ultrathin asymmetric PDOL/PVDF-HFP electrolyte (10 um); Li-rich Mn-based oxide cathode | Pouch cell | "Ultrathin" (no value) | Unknown: not verifiable | Unknown | Cycle life, pressure and Li thickness value not in abstract; energy density depends on those. |
| pap_4okicxspubhq [2] | Pebax-polyimide block copolymer SPE; LFP | Free-standing SPE; Li\|\|Li and Li\|\|LFP cells | Unknown | Unknown: not verifiable | ~83% retention after 300 cycles (0.5C); ~80 mAh/g after 200 cycles (1C); Li\|\|Li >400 h | The 19.40 MPa is electrolyte mechanical strength, not stack pressure. Stack pressure and Li thickness not reported. |
| pap_ffpwux4bw1zb [5] | PAN-LLZTO fibre skeleton with poly(ionic liquid)-in-salt; LFP | Li\|\|Li, Li\|\|LFP and flexible pouch cells; 40 um SPE | Unknown | Unknown: not verifiable | 86.8% after 1000 cycles (0.5C); Li\|\|Li 2500 h at 0.2 mA cm-2; operation at 130 C | Pouch-cell metrics, pressure and Li thickness not given in abstract; 40 um is electrolyte thickness. |
| pap_f21oexgu2zlg [18] | Inorganic, polymer and composite solid electrolytes | Review | Unknown | Unknown: not verifiable | Unknown | Title frames it as Li-ion; no quantitative data in abstract. |
| pap_psj1bgwg1ta7 [4] | PVDF-based CPE with 3D porous few-layer MoS2 filler (solvent-lean); NCM811 | NCM811\|\|Li cells (format not stated) and a 54 mAh pouch cell | Unknown | Unknown: not verifiable | 90.5% retention after 1500 cycles at 2C (NCM811\|\|Li) | Solvent-lean PVDF gel, so quasi-solid; pressure and Li thickness not reported. |
| pap_1je4ptjrffr1 [19] | In situ polymerized asymmetric bilayer CSE (TFEMA/VEC, LLZTO, SN, LiTFSI); NCM811 | Li\|\|Li and NCM811\|\|Li cells (format not stated) | Unknown | Unknown: not verifiable | 87.5% after 500 cycles (0.5C); Li\|\|Li >1600 h at 0.1 mA cm-2 | Contains succinonitrile; pressure, Li thickness and temperature details not in abstract. |

Outcome of the 5 MPa check: 0 of 19 verified as meeting it; 0 shown to exceed it; 19 undetermined.

## Gaps

- **Stack pressure:** not reported in any abstract. Full texts and supporting information are needed to extract it; the 5 MPa screen should be re-run then.
- **Lithium thickness:** no numeric value in any record; 'thin' or 'ultrathin' appear only qualitatively (pap_p2f5dagyg310, pap_04mwg9oon0m5).
- **Cycle life in practical formats:** pouch-cell cycle numbers are missing for pap_ryu2wiy8c1qt, pap_04mwg9oon0m5 and pap_psj1bgwg1ta7 and for the pouch cell in pap_ffpwux4bw1zb. Several records give Li||Li hours instead of full-cell cycles.
- **Chemistry coverage:** the experimental records are polymer or composite polymer systems. Sulfide, halide and garnet systems appear only in reviews (pap_fogxwzgngipc, pap_60wdpaw04tnb, pap_bfgtya5q90j6), where the pressure-sensitive interface problems are most acute.
- **Comparability:** temperature, C-rate, current density and retention basis differ across records. Two records (pap_psj1bgwg1ta7, pap_70peygvy7k1a) use solvent or plasticiser. Several reviews (pap_v8awq60eb9x6, pap_bfgtya5q90j6, pap_f21oexgu2zlg) include liquid or Li-ion scope.
- **Evidence base:** abstracts only; the pap_p2f5dagyg310 and pap_70peygvy7k1a abstracts were truncated in the retrieved record. No independent replication.

## Next steps

1. Pull full texts for the 11 experimental papers and extract stack pressure, Li foil thickness, N/P ratio, current density and temperature; then re-apply the 5 MPa screen.
2. Prioritise the three pouch-cell papers (pap_ryu2wiy8c1qt, pap_04mwg9oon0m5, pap_psj1bgwg1ta7) for a closer read of pouch cycle life and pressure.
3. Add sulfide, halide and garnet experimental papers with explicit pressure data to the set.

## Meeting question

Which of the pouch-cell results (573 Wh/kg, 521.6 Wh/kg, 54 mAh cell) were obtained with a stack pressure at or below 5 MPa and a stated lithium thickness, and if the full texts do not say, can we require both numbers before any result goes into our benchmark?

## Sources

[1] pap_syz5muzcja4q: Li 2026 (Batteries review), 2026, DOI https://doi.org/10.3390/batteries12100392
[2] pap_4okicxspubhq: Yin 2026, 2026, DOI https://doi.org/10.1016/j.mtener.2026.102410
[3] pap_mq9kzgn4jj35: An 2026, 2026, DOI https://doi.org/10.1038/s41467-026-77650-6
[4] pap_psj1bgwg1ta7: Yu 2026, 2026, DOI https://doi.org/10.1002/aenm.71556
[5] pap_ffpwux4bw1zb: Zhang 2026 (PIL-in-salt), 2026, DOI https://doi.org/10.1007/s42765-026-00775-2
[6] pap_ryu2wiy8c1qt: Lan 2026, 2026, DOI https://doi.org/10.1093/nsr/nwag511
[7] pap_04mwg9oon0m5: Hu 2026, 2026, DOI https://doi.org/10.1002/adfm.78110
[8] pap_p2f5dagyg310: Zhang 2026 (Account), 2026, DOI https://doi.org/10.1021/acs.accounts.6c00431
[9] pap_60wdpaw04tnb: LLZO review 2026, 2026, DOI https://doi.org/10.1002/asia.70899
[10] pap_70peygvy7k1a: Hsieh 2026, 2026, DOI https://doi.org/10.1016/j.est.2026.124336
[11] pap_fogxwzgngipc: Tron 2026 (mini-review), 2026, DOI https://doi.org/10.3389/fbael.2026.1844424
[12] pap_v8awq60eb9x6: Research progress 2026, 2026, DOI https://doi.org/10.54254/2755-2721/2026.36690
[13] pap_fvulfh9nz724: Xu 2026, 2026, DOI https://doi.org/10.1016/j.fub.2026.100208
[14] pap_bfgtya5q90j6: Wang 2026, 2026, DOI https://doi.org/10.1016/j.ensm.2026.105481
[15] pap_8rti710q9eaj: Sun 2026, 2026, DOI https://doi.org/10.1002/adma.75225
[16] pap_uif68y0b7rvf: Wu 2026, 2026, DOI https://doi.org/10.1002/ange.3609669
[17] pap_3qnvrzp8nufe: Luo 2026, 2026, DOI https://doi.org/10.1002/adfm.77651
[18] pap_f21oexgu2zlg: Polai 2026, 2026, DOI https://doi.org/10.1016/j.nxmate.2026.103193
[19] pap_1je4ptjrffr1: Sun 2026 (MVFS-CSE), 2026, DOI https://doi.org/10.1016/j.est.2026.125066
