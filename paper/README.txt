IEEE conference draft (14 Dec 2026, evening update)
"A Demand-Adaptive Two-Level Buffer Reservation Scheduler for Router Bypassing in Mesh NoCs"
Karthik Bhat Y, Ritika Kumari, Sowmya K B - Dept. of ECE, RV College of Engineering

Files
  main.tex                 the paper (IEEEtran class, conference mode); Fig. 2 is drawn in TikZ inside it
  refs.bib                 the references (BibTeX); main.bbl is the processed list
  figs/*.pdf               the other five figures (vector PDF)
  IEEEtran.cls, .bst       IEEE class and bibliography style (TeX Live 2023 copies)
  main.pdf                 the compiled draft: 7 pages including references

Build
  pdflatex main ; bibtex main ; pdflatex main ; pdflatex main
  Overleaf: New Project > Upload Project > this zip; compiler pdfLaTeX; main document main.tex.

Still to fill (shown in red as [TBD] in the PDF)
  - e-mail addresses of the second and third authors; acknowledgment

Updated 14 Dec evening
  - Table III power column, Section V (power method) and Section VI-G filled from the Genus run
    with recorded switching activity (SAIF of tile (3,3)); abstract and conclusion now say
    "+1.7 % power". Source: results/E11/E11_power.csv, E11_power_blocks.csv.
  - Table III 1 ns area and f_max now come from the RTL that was simulated (D64, Genus run
    R-1204-04). The morning draft used the 1 ns runs from before D64: D vs B is +2.5 % area at
    1 ns and -1.2 % f_max (65.0 against 65.8 MHz), not +1.2 % and -0.2 %. Abstract, Section VI-G
    and the conclusion follow. Source: results/E11/E11_summary.csv, results/E11/README.md.
  - Fig. 4: duplicate y-axis labels on the narrow log-scale panels fixed; Fig. 5: legend moved
    above the bars (it covered the 4x4 shuffle bars).

Notes for editing
  - Every number comes from the results/ folder of the project repository
    (github.com/bhat-karthik/noc_bypass, see results/Results_Summary.html); keep numbers and
    their conditions together when rewording.
  - Length: most IEEE conferences allow 6 pages (+1-2 paid). Candidates to cut: Fig. 5 (warm-up
    comparison), Section VII, or the PROP/SQRT details in Section VI-D.
  - Check the target conference's template (A4 or letter, page limit, keywords) before submission.
