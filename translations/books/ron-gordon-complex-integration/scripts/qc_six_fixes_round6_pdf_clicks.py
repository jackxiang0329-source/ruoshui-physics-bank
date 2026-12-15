#!/usr/bin/env python3
"""Regression: an equation hyperlink must point to the correct formula page."""
from pdf_formula_links import check_clickable_equations

aux = (r'\newlabel{eq:1.1}{{{1.1}}{2}{Chapter One}{AMS.2}{}}' "\n"
       r'\newlabel{eq:1.2}{{{1.2}}{3}{Chapter One}{AMS.3}{}}')
report = (
    'Page  Destination                 Name\n'
    '   4 [ XYZ  100  250 null ] "AMS.2"\n'
    '   5 [ XYZ  100  250 null ] "AMS.3"\n'
)
xml = (
    "<pdf2xml><page number='2'>"
    '<text><a href="book.html#4">1.1</a></text>'
    '<text><a href="book.html#5">1.2</a></text>'
    '<text><a href="book.html#4">1.1</a></text>'
    '</page></pdf2xml>'
)
source = ['1.1', '1.2', '1.1']
errors, count = check_clickable_equations(source, aux, report, xml)
assert not errors and count == 3, (errors, count)

# Keep annotation count unchanged but direct one click to the wrong page.
wrong_page = xml.replace('book.html#4">1.1', 'book.html#5">1.1', 1)
errors, count = check_clickable_equations(source, aux, report, wrong_page)
assert errors and count == 2, (errors, count)

# Keep annotation count unchanged but change the visible equation number.
wrong_number = xml.replace('>1.2</a>', '>1.1</a>', 1)
errors, count = check_clickable_equations(source, aux, report, wrong_number)
assert errors and count == 2, (errors, count)

# A source label may compile but point to an absent PDF named destination.
wrong_aux = aux.replace('AMS.3', 'AMS.300')
errors, count = check_clickable_equations(source, wrong_aux, report, xml)
assert errors and count == 2, (errors, count)

# Having the named destination does not substitute for a clickable annotation.
missing_link = xml.replace('<text><a href="book.html#5">1.2</a></text>', '')
errors, count = check_clickable_equations(source, aux, report, missing_link)
assert errors and count == 2, (errors, count)

errors, count = check_clickable_equations(source, aux, report, "<broken")
assert errors and "malformed" in errors[0] and count == 0

print("PASS QC6: actual PDF click checks reject wrong page, number, aux, missing link, malformed XML")
