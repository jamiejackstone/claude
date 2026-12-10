"""Hero Hub single-site P&L, 5 years, three cases (Worst / Likely / Best).

Builds a formula-driven workbook: every figure on the P&L and Summary sheets
comes from the Assumptions sheet, so Jamie can change any input.
"""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

OUT = sys.argv[1] if len(sys.argv) > 1 else 'Hero Hub single-site PnL v0.1 DRAFT.xlsx'

NAVY, GOLD = '14264E', 'FBA91A'
f_h = Font(name='Arial', size=14, bold=True, color=NAVY)
f_b = Font(name='Arial', size=10, bold=True)
f_n = Font(name='Arial', size=10)
f_i = Font(name='Arial', size=9, italic=True, color='555555')
f_w = Font(name='Arial', size=10, bold=True, color='FFFFFF')
f_in = Font(name='Arial', size=10, color='0000FF')  # blue = input
fill_h = PatternFill('solid', fgColor=NAVY)
fill_in = PatternFill('solid', fgColor='FFF7E0')
fill_tot = PatternFill('solid', fgColor='EEF2F7')
thin = Side(style='thin', color='B0B7C3')
top = Border(top=thin)
GBP = '£#,##0;[Red]-£#,##0'
NUM = '#,##0'
PCT = '0%'
CASES = ['Worst', 'Likely', 'Best']
CC = ['C', 'D', 'E']           # case columns on Assumptions
YC = ['C', 'D', 'E', 'F', 'G']  # year columns on P&L
YEARS = ['Year 1', 'Year 2', 'Year 3', 'Year 4', 'Year 5']

wb = Workbook()
S = wb.active; S.title = 'Summary'
A = wb.create_sheet('Assumptions')
P = wb.create_sheet('P&L')
T = wb.create_sheet('Today (Xero)')

# ---------------------------------------------------------------- Today
T['A1'] = 'Today: Hoop Heroes across hired halls (Xero, Sep to Nov 2026)'; T['A1'].font = f_h
T['A2'] = 'Read-only pull from Xero P&L, accrual basis, 1 Sep to 30 Nov 2026 (3 months), about 350 to 400 members. Used as the base for central costs.'
T['A2'].font = f_i
rows = [
    ('Income', None, None),
    ('Membership (gross)', 36151.37, 'Hoop Heroes Membership'),
    ('Joining fees', 4987.50, 'Joining Fees'),
    ('Discounts and refunds', -3003.64, 'Discounts & Refunds (8.3% of membership)'),
    ('Events', 840.00, 'Event Registrations less discounts'),
    ('Total income', 'SUM', ''),
    ('Direct costs', None, None),
    ('Coaching wages', 10806.25, 'Direct Wages'),
    ('Hall hire', 9994.75, 'Hire of Facilities (goes away in a Dome)'),
    ('Kit', 3211.67, 'Kit'),
    ('Card fees', 1340.68, 'Stripe Fees (3.4% of income)'),
    ('Trophies and equipment', 1391.44, 'Trophies + Equipment'),
    ('Central costs', None, None),
    ('Director pay (net of NI credit)', 12104.40, "Directors' Remuneration less Employers NI credit"),
    ('Finance and HR support', 2735.00, 'Consulting (Jess and Jacob)'),
    ('HQ admin', 1913.26, 'Operational Salaries'),
    ('Marketing', 4750.53, 'Advertising & Marketing'),
    ('Software and subscriptions', 2614.90, 'IT Software + Subscriptions'),
    ('Insurance, legal, phone, travel, sundries', 1680.39, 'Insurance, Legal, Telephone, Travel, Sundries, Entertainment, Printing, Tide, Postage, General'),
    ('Total central costs', 'CENTRAL', ''),
    ('Net profit (all costs, Xero)', -8675.57, 'Xero net profit, Sep to Nov 2026 (after the Flat Rate VAT line)'),
]
T['A4'], T['B4'], T['C4'], T['D4'], T['E4'] = 'Line', '3 months', 'Per month', 'Per year', 'Xero account(s)'
for c in 'ABCDE':
    T[f'{c}4'].font = f_w; T[f'{c}4'].fill = fill_h
r = 5; inc_rows = []; cen_rows = []; section = None; trow = {}
for label, val, src in rows:
    if val is None:
        T[f'A{r}'] = label; T[f'A{r}'].font = f_b; section = label; r += 1; continue
    T[f'A{r}'] = label; T[f'E{r}'] = src; T[f'E{r}'].font = f_i
    if val == 'SUM':
        T[f'B{r}'] = '=' + '+'.join(f'B{x}' for x in inc_rows); T[f'A{r}'].font = f_b
    elif val == 'CENTRAL':
        T[f'B{r}'] = '=' + '+'.join(f'B{x}' for x in cen_rows); T[f'A{r}'].font = f_b
        trow['central'] = r
    else:
        T[f'B{r}'] = val
        (inc_rows if section == 'Income' else cen_rows if section == 'Central costs' else []).append(r)
    T[f'C{r}'] = f'=B{r}/3'; T[f'D{r}'] = f'=B{r}*4'
    for c in 'BCD':
        T[f'{c}{r}'].number_format = GBP
    r += 1
T[f'A{r+1}'] = ('Not used in the Hub model: Flat Rate VAT (modelled at 8.5% of income instead) and the hall hire line, '
               'which a Dome replaces with its own finance and running costs.')
T[f'A{r+1}'].font = f_i
T.column_dimensions['A'].width = 42
for c, w in zip('BCDE', [13, 13, 13, 70]):
    T.column_dimensions[c].width = w

# ---------------------------------------------------------------- Assumptions
A['A1'] = 'Assumptions: change the blue cells'; A['A1'].font = f_h
A['A2'] = 'Today\'s prices, no inflation. Year 1 is the first 12 months the Hub is open. Worst / Likely / Best are your three cases.'
A['A2'].font = f_i
for c, t in zip('ABCDEFG', ['Key', 'Assumption', 'Worst', 'Likely', 'Best', 'Unit', 'Source']):
    A[f'{c}4'] = t; A[f'{c}4'].font = f_w; A[f'{c}4'].fill = fill_h
R = {}
ar = [5]


def sec(title):
    ar[0] += 1
    A[f'B{ar[0]}'] = title; A[f'B{ar[0]}'].font = Font(name='Arial', size=11, bold=True, color=NAVY)
    ar[0] += 1


def p(key, label, unit, vals, src, fmt=NUM, formula=False):
    r = ar[0]; R[key] = r
    A[f'A{r}'] = key; A[f'A{r}'].font = Font(name='Arial', size=8, color='999999')
    A[f'B{r}'] = label; A[f'F{r}'] = unit; A[f'G{r}'] = src; A[f'G{r}'].font = f_i
    vals = vals if isinstance(vals, list) else [vals] * 3
    for c, v in zip(CC, vals):
        A[f'{c}{r}'] = v; A[f'{c}{r}'].number_format = fmt
        if not formula:
            A[f'{c}{r}'].font = f_in; A[f'{c}{r}'].fill = fill_in
    ar[0] += 1


sec('Members')
p('m0', 'Members who move in at opening (local members)', 'children', 100, 'Aylesbury and Wendover today: about 100 (your answer: local members only, then grow)')
for i, vals in enumerate([[110, 150, 190], [160, 240, 320], [210, 330, 420], [250, 400, 480], [280, 440, 500]]):
    p(f'm{i+1}', f'Average members, Year {i+1}', 'children', vals, 'Desk estimate; capped by class slots (see P&L)')
p('mix2', 'Share on 2 sessions a week', '%', [0.05, 0.16, 0.22], 'Desk estimate; more sessions on site makes upgrades easier', PCT)
p('mix3', 'Share on 3 sessions a week', '%', [0.0, 0.04, 0.08], 'Desk estimate', PCT)
p('churn', 'Members who leave each year', '% of members', [0.36, 0.30, 0.24], 'Existing model: 2.5% a month (= 30% a year)', PCT)

sec('Prices')
p('fee1', 'Membership, 1 session a week', '£/month', [31, 35, 35], 'Worst = today\'s Xero yield (about £32 gross per member a month); Likely and Best = £35 list fee', GBP)
p('fee2', 'Membership, 2 sessions a week', '£/month', 60, 'Existing model: 2nd session +£25', GBP)
p('fee3', 'Membership, 3 sessions a week', '£/month', 75, 'Existing model: 3 a week +£40', GBP)
p('disc', 'Discounts and refunds', '% of membership', 0.08, 'Actual: 8.3% in Xero, Sep to Nov 2026', PCT)
p('join', 'Joining fee', '£ per new member', 45, 'Actual: current joining fee', GBP)

sec('Other income')
p('lg', 'Members playing in weekend mini leagues', '% of members', [0.15, 0.20, 0.25], 'Desk estimate', PCT)
p('lfee', 'League fee', '£ per player per term', 60, 'Existing model', GBP)
p('cwk', 'Holiday camp weeks', 'weeks a year', [8, 10, 12], 'About 12 usable holiday weeks', NUM)
p('ckid', 'Children per camp day', 'children', [15, 25, 35], 'Desk estimate', NUM)
p('cfee', 'Camp fee', '£ per child per day', 35, 'Existing model (9 to 3)', GBP)
p('party', 'Hero Parties', 'per week', [1, 2, 3], 'Saturday afternoons; desk estimate', NUM)
p('pfee', 'Party price', '£ per party', 225, 'Existing model', GBP)
p('ppsess', 'Pay-and-play sessions (Family Fun Night, over-40s, pickup)', 'per week', 3, 'Example timetable', NUM)
p('ppatt', 'People per pay-and-play session', 'people', [12, 20, 28], 'Desk estimate', NUM)
p('ppfee', 'Pay-and-play price', '£ per person', 6, 'Desk estimate', GBP)
p('hire', 'Court hire to clubs and groups', 'hours a week', [2, 4, 6], 'Spare evening and weekend hours', NUM)
p('hfee', 'Court hire rate', '£ per hour', 40, 'Desk estimate', GBP)
p('wks', 'Weeks a year the Hub runs evening and weekend activity', 'weeks', 48, 'Closed about 4 weeks (Christmas, bank holidays)', NUM)

sec('Coaching and staff')
p('csize', 'Children per class', 'children', 24, 'Your answer: 24, head coach + assistant (1:12)', NUM)
p('slots', 'Class slots a week for members', 'classes', 30, 'Example timetable: weekday after-school and weekend mornings', NUM)
p('twk', 'Term weeks (classes run)', 'weeks', 39, 'School year', NUM)
p('chrs', 'Paid hours per class (incl. set-up)', 'hours', 1.25, 'Existing model', '0.00')
p('head', 'Head coach rate', '£/hour', 25, 'Existing model', GBP)
p('asst', 'Assistant coach rate', '£/hour', 15, 'Existing model', GBP)
p('oncost', 'Employer on-costs (holiday pay, NI)', '% of pay', 0.10, 'Existing model; confirm with Finance', PCT)
p('camprate', 'Camp staff rate', '£/hour', 18, 'Blended head and assistant', GBP)
p('ratio', 'Camp ratio', 'children per staff', 12, 'Existing model (minimum 2 staff)', NUM)
p('camphrs', 'Camp staff hours per day', 'hours', 7, 'Existing model', NUM)
p('pcost', 'Party staff and extras', '£ per party', 100, '2 staff for 2.5 h + medals and cleaning', GBP)
p('proghrs', 'Programme staff: leagues, family nights, pay-and-play', 'hours a week', 10, 'Desk estimate', NUM)
p('prograte', 'Programme staff rate', '£/hour', 20, 'Desk estimate', GBP)
p('deskhrs', 'Front desk and opening up', 'hours a week', 20, 'Desk estimate; coaches cover the rest', NUM)
p('deskrate', 'Front desk rate', '£/hour', 13, 'Desk estimate', GBP)

sec('Kit and fees')
p('kitj', 'Kit pack per new member', '£', 30, 'Actual: Xero kit spend is about £29 per joiner', GBP)
p('troph', 'League trophies and medals', '£ per player per term', 5, 'Desk estimate', GBP)
p('equip', 'Equipment top-up', '£/year', 1500, 'Desk estimate', GBP)
p('card', 'Card and payment fees', '% of income', 0.03, 'Actual: Stripe 3.4% of income in Xero', PCT)
p('frs', 'Flat Rate VAT', '% of income', 0.085, 'Existing Hero Dome model; confirm with the accountant', '0.0%')

sec('Dome (medium, 14 × 18.3 m)')
p('fin', 'Supplier finance (Zappshelter), 5 years', '£/month', 2600, 'Existing model: £2,000 on the 17 m quote + 30%; awaiting Peter\'s 14 m price', GBP)
p('finm', 'Finance term', 'years', 5, 'Indicative', NUM)
p('run', 'Running: insurance, power, maintenance, fabric fund', '£/month', [1300, 1300, 975], 'Existing model + 30%', GBP)
p('heat', 'Heating per winter', '£/year', [12350, 9815, 9815], 'Existing model + 30%', GBP)
p('capex', 'Build cost not covered by finance (paid up front)', '£', [109000, 94000, 79000], 'Existing model: £79k to £109k to find', GBP)
p('life', 'Write the up-front cost off over', 'years', 10, 'Accounting convention; confirm with the accountant', NUM)

sec('Central costs')
p('central', 'Central costs today (Xero run-rate)', '£/year', [f"='Today (Xero)'!D{trow['central']}"] * 3,
  'Formula: Today (Xero) sheet, Sep to Nov 2026 x 4', GBP, formula=True)
p('calloc', 'Share of central costs this Hub carries', '%', 1.0, '100% = the Hub carries all of today\'s overhead (cautious)', PCT)

A.column_dimensions['A'].width = 8
A.column_dimensions['B'].width = 52
for c in 'CDE':
    A.column_dimensions[c].width = 11
A.column_dimensions['F'].width = 20
A.column_dimensions['G'].width = 70
A.freeze_panes = 'C5'


def a(key, case):
    return f"Assumptions!${CC[case]}${R[key]}"


# ---------------------------------------------------------------- P&L
P['A1'] = 'Hero Hub: single-site P&L, 5 years'; P['A1'].font = f_h
P['A2'] = 'Every figure is a formula from the Assumptions sheet. Today\'s prices, no inflation. Draft for discussion, not a forecast.'
P['A2'].font = f_i
P.column_dimensions['A'].width = 4
P.column_dimensions['B'].width = 50
for c in YC + ['H']:
    P.column_dimensions[c].width = 13
PR = {}  # (case, key) -> row

lines = [
    # key, label, kind, formula(y, case, col)  kind: h=heading, v=value, t=total, k=kpi
    ('h', 'Members and classes'),
    ('mem', 'Average members', 'k', lambda y, k, c: f"={a(f'm{y+1}', k)}"),
    ('sess', 'Sessions a week per member (average)', 'k2', lambda y, k, c: f"=1+{a('mix2', k)}+2*{a('mix3', k)}"),
    ('cls', 'Member classes a week', 'k', lambda y, k, c: f"=ROUNDUP({c}{{mem}}*{c}{{sess}}/{a('csize', k)},0)"),
    ('use', 'Share of class slots used', 'p', lambda y, k, c: f"={c}{{cls}}/{a('slots', k)}"),
    ('joiners', 'New members joining', 'k', lambda y, k, c: (f"=MAX(0,{c}{{mem}}-{a('m0', k)})+{c}{{mem}}*{a('churn', k)}" if y == 0 else
                                                     f"=MAX(0,{c}{{mem}}-{YC[y-1]}{{mem}})+{c}{{mem}}*{a('churn', k)}")),
    ('h', 'Income'),
    ('i_mem', 'Memberships (1, 2 and 3 a week)', 'v', lambda y, k, c: (f"={c}{{mem}}*12*((1-{a('mix2', k)}-{a('mix3', k)})*{a('fee1', k)}"
                                                               f"+{a('mix2', k)}*{a('fee2', k)}+{a('mix3', k)}*{a('fee3', k)})*(1-{a('disc', k)})")),
    ('i_join', 'Joining fees', 'v', lambda y, k, c: f"={c}{{joiners}}*{a('join', k)}"),
    ('i_lg', 'Weekend mini leagues', 'v', lambda y, k, c: f"={c}{{mem}}*{a('lg', k)}*{a('lfee', k)}*3"),
    ('i_camp', 'Holiday camps', 'v', lambda y, k, c: f"={a('cwk', k)}*5*{a('ckid', k)}*{a('cfee', k)}"),
    ('i_party', 'Hero Parties', 'v', lambda y, k, c: f"={a('party', k)}*{a('wks', k)}*{a('pfee', k)}"),
    ('i_pp', 'Family Fun Night, over-40s and pay-and-play', 'v', lambda y, k, c: f"={a('ppsess', k)}*{a('ppatt', k)}*{a('ppfee', k)}*{a('wks', k)}"),
    ('i_hire', 'Court hire', 'v', lambda y, k, c: f"={a('hire', k)}*{a('hfee', k)}*{a('wks', k)}"),
    ('inc', 'Total income', 't', lambda y, k, c: f"=SUM({c}{{i_mem}}:{c}{{i_hire}})"),
    ('h', 'Direct costs'),
    ('c_coach', 'Coaching: member classes (head + assistant)', 'v', lambda y, k, c: f"={c}{{cls}}*{a('chrs', k)}*({a('head', k)}+{a('asst', k)})*(1+{a('oncost', k)})*{a('twk', k)}"),
    ('c_camp', 'Camp staff', 'v', lambda y, k, c: f"={a('cwk', k)}*5*MAX(2,ROUNDUP({a('ckid', k)}/{a('ratio', k)},0))*{a('camphrs', k)}*{a('camprate', k)}*(1+{a('oncost', k)})"),
    ('c_party', 'Party staff and extras', 'v', lambda y, k, c: f"={a('party', k)}*{a('wks', k)}*{a('pcost', k)}"),
    ('c_prog', 'Programme staff (leagues, family nights, pay-and-play)', 'v', lambda y, k, c: f"={a('proghrs', k)}*{a('prograte', k)}*(1+{a('oncost', k)})*{a('wks', k)}"),
    ('c_desk', 'Front desk and opening up', 'v', lambda y, k, c: f"={a('deskhrs', k)}*{a('deskrate', k)}*(1+{a('oncost', k)})*{a('wks', k)}"),
    ('c_kit', 'Kit, trophies and equipment', 'v', lambda y, k, c: f"={c}{{joiners}}*{a('kitj', k)}+{c}{{mem}}*{a('lg', k)}*3*{a('troph', k)}+{a('equip', k)}"),
    ('c_card', 'Card and payment fees', 'v', lambda y, k, c: f"={c}{{inc}}*{a('card', k)}"),
    ('c_frs', 'Flat Rate VAT', 'v', lambda y, k, c: f"={c}{{inc}}*{a('frs', k)}"),
    ('dir', 'Total direct costs', 't', lambda y, k, c: f"=SUM({c}{{c_coach}}:{c}{{c_frs}})"),
    ('gp', 'Gross profit', 't', lambda y, k, c: f"={c}{{inc}}-{c}{{dir}}"),
    ('h', 'Dome costs (no rent: school site)'),
    ('d_fin', 'Supplier finance', 'v', lambda y, k, c: f"=IF({y+1}<={a('finm', k)},{a('fin', k)}*12,0)"),
    ('d_run', 'Running: insurance, power, maintenance', 'v', lambda y, k, c: f"={a('run', k)}*12"),
    ('d_heat', 'Heating', 'v', lambda y, k, c: f"={a('heat', k)}"),
    ('d_dep', 'Up-front build cost, written off', 'v', lambda y, k, c: f"={a('capex', k)}/{a('life', k)}"),
    ('dome', 'Total Dome costs', 't', lambda y, k, c: f"=SUM({c}{{d_fin}}:{c}{{d_dep}})"),
    ('site', 'Site profit (before central costs)', 'T', lambda y, k, c: f"={c}{{gp}}-{c}{{dome}}"),
    ('cen', 'Central costs (director pay, finance, admin, marketing, software)', 'v', lambda y, k, c: f"={a('central', k)}*{a('calloc', k)}"),
    ('net', 'Net profit', 'T', lambda y, k, c: f"={c}{{site}}-{c}{{cen}}"),
    ('cum', 'Cumulative net profit', 'v', lambda y, k, c: (f"={c}{{net}}" if y == 0 else f"={YC[y-1]}{{cum}}+{c}{{net}}")),
]

r = 4
for k, case in enumerate(CASES):
    P[f'B{r}'] = f'{case} case'
    for c in ['B'] + YC + ['H']:
        P[f'{c}{r}'].fill = fill_h; P[f'{c}{r}'].font = f_w
    for c, t in zip(YC + ['H'], YEARS + ['5 years']):
        P[f'{c}{r}'] = t; P[f'{c}{r}'].alignment = Alignment(horizontal='right')
    r += 1
    rowmap = {}
    # first pass: assign rows
    rr = r
    for ln in lines:
        if ln[0] != 'h':
            rowmap[ln[0]] = rr
        rr += 1
    for ln in lines:
        if ln[0] == 'h':
            P[f'B{r}'] = ln[1]; P[f'B{r}'].font = Font(name='Arial', size=10, bold=True, color=NAVY); r += 1; continue
        key, label, kind, fn = ln
        PR[(k, key)] = r
        P[f'B{r}'] = label
        for y, c in enumerate(YC):
            P[f'{c}{r}'] = fn(y, k, c).format(**rowmap)
            P[f'{c}{r}'].number_format = PCT if kind == 'p' else ('0.00' if kind == 'k2' else (NUM if kind == 'k' else GBP))
            P[f'{c}{r}'].font = f_n
        if kind in ('v', 't', 'T') and key != 'cum':
            P[f'H{r}'] = f'=SUM(C{r}:G{r})'; P[f'H{r}'].number_format = GBP
        if kind in ('t', 'T'):
            for c in ['B'] + YC + ['H']:
                P[f'{c}{r}'].font = f_b; P[f'{c}{r}'].border = top
                if kind == 'T':
                    P[f'{c}{r}'].fill = fill_tot
        r += 1
    r += 2
P.freeze_panes = 'C4'

# ---------------------------------------------------------------- Summary
S['A1'] = 'Hero Hub: single-site P&L, 5-year summary (DRAFT v0.1)'; S['A1'].font = f_h
S['A2'] = ('One Hero Dome on a school site, starting with about 100 local members and growing. Classes of 24 with a head coach and assistant. '
           'Central costs are today\'s Hoop Heroes overhead from Xero (Sep to Nov 2026). Today\'s prices, no inflation.')
S['A2'].font = f_i
S.column_dimensions['A'].width = 4
S.column_dimensions['B'].width = 40
for c in YC + ['H']:
    S.column_dimensions[c].width = 13
sr = 4
for k, case in enumerate(CASES):
    S[f'B{sr}'] = f'{case} case'
    for c in ['B'] + YC + ['H']:
        S[f'{c}{sr}'].fill = fill_h; S[f'{c}{sr}'].font = f_w
    for c, t in zip(YC + ['H'], YEARS + ['5 years']):
        S[f'{c}{sr}'] = t; S[f'{c}{sr}'].alignment = Alignment(horizontal='right')
    sr += 1
    for key, label, fmt, tot in [('mem', 'Average members', NUM, False), ('cls', 'Member classes a week', NUM, False),
                                 ('use', 'Share of class slots used', PCT, False), ('inc', 'Income', GBP, True),
                                 ('dir', 'Direct costs', GBP, True), ('dome', 'Dome costs', GBP, True),
                                 ('site', 'Site profit (before central costs)', GBP, True), ('cen', 'Central costs', GBP, True),
                                 ('net', 'Net profit', GBP, True), ('cum', 'Cumulative net profit', GBP, False)]:
        S[f'B{sr}'] = label
        for c in YC:
            S[f'{c}{sr}'] = f"='P&L'!{c}{PR[(k, key)]}"; S[f'{c}{sr}'].number_format = fmt
        if tot:
            S[f'H{sr}'] = f'=SUM(C{sr}:G{sr})'; S[f'H{sr}'].number_format = GBP
        if key in ('site', 'net'):
            for c in ['B'] + YC + ['H']:
                S[f'{c}{sr}'].font = f_b; S[f'{c}{sr}'].fill = fill_tot
        sr += 1
    sr += 1
S[f'B{sr}'] = 'Today, across hired halls (Xero, Sep to Nov 2026, x 4)'; S[f'B{sr}'].font = f_b; sr += 1
for label, ref in [('Income', 'D10'), ('Central costs', f"D{trow['central']}"), ('Net profit', f"D{trow['central']+1}")]:
    S[f'B{sr}'] = label; S[f'C{sr}'] = f"='Today (Xero)'!{ref}"; S[f'C{sr}'].number_format = GBP; sr += 1
sr += 1
for note in [
    'Not included: business rates, corporation tax, inflation, grants, HAF, Breakfast All Stars and school-day income.',
    'Dome finance is the indicative 17 m price + 30% until Zappshelter quotes the 14 m Dome.',
    'Draft for discussion, not a forecast or advice. VAT treatment and write-off period to confirm with the accountant.',
]:
    S[f'B{sr}'] = note; S[f'B{sr}'].font = f_i; sr += 1

wb.save(OUT)
print('saved', OUT)
