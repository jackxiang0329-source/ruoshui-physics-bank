.PHONY: pdf check check-legacy check-all clean

pdf: check-all
	xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex
	xelatex -interaction=nonstopmode -halt-on-error -file-line-error main.tex
	python3 scripts/qc_pdf_prepress.py

check:
	python3 scripts/check_sources.py
	python3 scripts/qc_original_ch01_integrals.py
	python3 scripts/qc_original_ch01_2d.py
	python3 scripts/qc_original_ch01_analytic.py
	python3 scripts/qc_original_ch02_pole_limits.py
	python3 scripts/qc_original_ch02_residue_branch.py
	python3 scripts/qc_original_ch02_mixed_three_cases.py
	python3 scripts/qc_original_ch02_problems.py
	python3 scripts/qc_original_ch03_keyhole_intro.py
	python3 scripts/qc_original_ch03_batch_pp70_89.py
	python3 scripts/qc_original_ch03_batch_pp90_118.py
	python3 scripts/qc_original_ch03_problems_batch.py
	python3 scripts/qc_original_ch04_batch_pp119_152.py
	python3 scripts/qc_original_ch05_batch_pp153_195.py
	python3 scripts/qc_original_ch05_batch_pp196_220.py
	python3 scripts/qc_original_ch06_batch_pp221_232.py
	python3 scripts/qc_original_ch06_batch_pp233_255.py

check-all: check check-legacy

check-legacy:
	python3 scripts/qc_original_ch01_sequences.py
	python3 scripts/qc_original_figure_endpoints.py
	python3 scripts/qc_prepress_ch06_gamma_figures.py
	python3 scripts/qc_second_cycle_round7_math.py
	python3 scripts/qc_six_fixes_round1_figures.py
	python3 scripts/qc_six_fixes_round2_figures.py
	python3 scripts/qc_six_fixes_round3_math.py
	python3 scripts/qc_six_fixes_round4_math.py
	python3 scripts/qc_six_fixes_round5_math.py
	python3 scripts/qc_six_fixes_round6_ch02_ex21_ex24.py
	python3 scripts/qc_six_fixes_round6_ch02_geometry.py
	python3 scripts/qc_six_fixes_round6_domains.py
	python3 scripts/qc_six_fixes_round6_erf_bound.py
	python3 scripts/qc_six_fixes_round6_ex311_coth.py
	python3 scripts/qc_six_fixes_round6_ex312.py
	python3 scripts/qc_six_fixes_round6_ex31ab_polynomials.py
	python3 scripts/qc_six_fixes_round6_ex31c_mellin.py
	python3 scripts/qc_six_fixes_round6_ex32_arc.py
	python3 scripts/qc_six_fixes_round6_ex36.py
	python3 scripts/qc_six_fixes_round6_ex37.py
	python3 scripts/qc_six_fixes_round6_ex38_strip.py
	python3 scripts/qc_six_fixes_round6_ex39a.py
	python3 scripts/qc_six_fixes_round6_harmonic.py

clean:
	rm -f main.aux main.log main.out main.toc main.synctex.gz
