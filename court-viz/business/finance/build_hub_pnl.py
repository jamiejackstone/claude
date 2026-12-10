"""Hero Hub single-site P&L, 10 years, three cases (Worst / Likely / Best).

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
CASES = ['Hub 1 worst', 'Hub 1 likely', 'Hub 1 best', 'Dome 2 Bicester']
CC = ['C', 'D', 'E', 'F']      # case columns on Assumptions
# Dome 2 (Bicester, CIC, grant funded): values that differ from Hub 1 likely
D2 = {'m0': 110, 'm1': 250, 'm2': 350, 'm3': 410, 'm4': 430, 'm5': 430, 'm6': 430, 'm7': 430, 'm8': 430, 'm9': 430, 'm10': 430,
      'mix2': 0.25, 'mix3': 0.10, 'mixA': 0.10, 'churn': 0.24, 'disc': 0.10, 'cwk': 12, 'ckid': 35, 'party': 3, 'ppatt': 28,
      'let': 0.35, 'fin': 0, 'grant': 0.75}
YC = ['C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L']  # year columns on P&L
YEARS = [f'Year {i}' for i in range(1, 11)]
TOT = ['M', 'N']  # Years 1-5, Years 1-10
TOTN = ['Years 1-5', '10 years']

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
A['A2'] = ('Today\'s prices, no inflation. Year 1 is the first 12 months a Dome is open. Hub 1 (Haddenham) is financed by Hoop Heroes over 5 years, in three cases. '
           'Dome 2 (Bicester) is funded through a CIC with grants, opens with an established member base and runs the proven timetable.')
A['A2'].font = f_i
for c, t in zip('ABCDEFGH', ['Key', 'Assumption', 'Hub 1 worst', 'Hub 1 likely', 'Hub 1 best', 'Dome 2 Bicester', 'Unit', 'Source']):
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
    A[f'B{r}'] = label; A[f'G{r}'] = unit; A[f'H{r}'] = src; A[f'H{r}'].font = f_i
    vals = list(vals) if isinstance(vals, list) else [vals] * 3
    if len(vals) == 3:
        vals.append(D2.get(key, vals[1]))
    for c, v in zip(CC, vals):
        A[f'{c}{r}'] = v; A[f'{c}{r}'].number_format = fmt
        if not formula:
            A[f'{c}{r}'].font = f_in; A[f'{c}{r}'].fill = fill_in
    ar[0] += 1


sec('Members')
p('m0', 'Members who move in at opening (local members)', 'children', 100, 'TeamUp 10 Dec 2026: Wendover 67 + Aylesbury 33 (your answer: local members only, then grow)')
for i, vals in enumerate([[110, 150, 190], [160, 240, 300], [210, 320, 380], [250, 380, 420], [280, 420, 430]] + [[280, 420, 430]] * 5):
    p(f'm{i+1}', f'Average members, Year {i+1}', 'children', vals, 'Desk estimate; capped by class slots (see P&L)' if i < 5 else 'Held at Year 5: the Hub is near full')
p('mix2', 'Share on 2 sessions a week', '%', [0.12, 0.22, 0.25], 'Desk estimate; more sessions on site makes upgrades easier', PCT)
p('mix3', 'Share on 3 sessions a week', '%', [0.03, 0.08, 0.10], 'Desk estimate', PCT)
p('mixA', 'Share on All-in (3 a week + leagues)', '%', [0.0, 0.05, 0.10], 'Desk estimate', PCT)
p('churn', 'Members who leave each year', '% of members', [0.36, 0.30, 0.24], 'Existing model: 2.5% a month (= 30% a year)', PCT)

sec('Prices')
p('fee1', 'Membership, 1 session a week (incl. VAT)', '£/month', 41, 'List price (Jamie, 10 Dec 2026)', GBP)
p('fee2', 'Membership, 2 sessions a week (incl. VAT)', '£/month', 70, 'Today: +£29 for an extra class (Jamie)', GBP)
p('fee3', 'Membership, 3 sessions a week (incl. VAT)', '£/month', 100, 'Proposed (Jamie, 10 Dec 2026)', GBP)
p('feeA', 'All-in: 3 a week + leagues (incl. VAT)', '£/month', 130, 'Proposed (Jamie, 10 Dec 2026)', GBP)
p('disc', 'Discounts, siblings, pre-pay, pauses and refunds', '% below list price', [0.25, 0.15, 0.10], 'Xero Sep to Nov 2026: about £30 a member a month against the £41 list price, about 25% below. Worst = today', PCT)
p('join', 'Joining fee', '£ per new member', 45, 'Actual: current joining fee', GBP)

sec('Other income')
p('lg', 'Members paying separately for weekend mini leagues', '% of non-All-in members', [0.15, 0.15, 0.15], 'Desk estimate; All-in members play leagues at no extra cost', PCT)
p('lfee', 'League fee', '£ per player per term', 60, 'Existing model', GBP)
p('cwk', 'Holiday camp weeks', 'weeks a year', [8, 10, 12], 'About 12 usable holiday weeks', NUM)
p('ckid', 'Children per camp day', 'children', [15, 25, 35], 'Desk estimate', NUM)
p('cfee', 'Camp fee', '£ per child per day', 35, 'Existing model (9 to 3)', GBP)
p('party', 'Hero Parties', 'per week', [1, 2, 3], 'Saturday afternoons; desk estimate', NUM)
p('pfee', 'Party price', '£ per party', 225, 'Existing model', GBP)
p('ppsess', 'Pay-and-play sessions (Family Fun Night, over-40s, pickup)', 'per week', 3, 'Example timetable', NUM)
p('ppatt', 'People per pay-and-play session', 'people', [12, 20, 28], 'Desk estimate', NUM)
p('ppfee', 'Pay-and-play price', '£ per person', 6, 'Desk estimate', GBP)
p('hours', 'Court hours a week in term (after school, evenings, weekends)', 'hours', 45, 'Weekdays 3:30 to 8:30pm (25) + weekends 9am to 7pm (20)', NUM)
p('phrs', 'Court hours per party', 'hours', 2.5, 'Desk estimate', '0.0')
p('let', 'Share of spare term-time hours let to clubs and groups', '%', [0.15, 0.25, 0.35], 'Spare = hours not used by our classes, leagues, family nights and parties', PCT)
p('hfee', 'Court hire rate', '£ per hour', 40, 'Desk estimate', GBP)
p('hwk', 'Usable school holiday weeks', 'weeks', 12, 'About 13 weeks, less Christmas', NUM)
p('hlet', 'Holiday weeks without our camp that are let to another provider', '%', [0.25, 0.5, 0.5], 'Desk estimate', PCT)
p('hday', 'Holiday hire rate to another provider', '£ per day', 250, 'Desk estimate: whole Dome, 9 to 5', GBP)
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
p('frs', 'Flat Rate VAT', '% of income', 0.075, 'Current rate (Jamie, 10 Dec 2026). HMRC: leave the scheme once total company income passes £230k incl. VAT; confirm with Jess', '0.0%')

sec('Dome (medium, 14 × 18.3 m)')
p('fin', 'Supplier finance (Zappshelter), 5 years', '£/month', 2600, 'Existing model: £2,000 on the 17 m quote + 30%; awaiting Peter\'s 14 m price', GBP)
p('finm', 'Finance term', 'years', 5, 'Indicative', NUM)
p('run', 'Running: insurance, power, maintenance, fabric fund', '£/month', [1300, 1300, 975], 'Existing model + 30%', GBP)
p('heat', 'Heating per winter', '£/year', [12350, 9815, 9815], 'Existing model + 30%', GBP)
p('build', 'Total build cost, medium Dome (incl. 10% contingency)', '£', 210000, 'Existing model: £192k to £227k; mid-point', GBP)
p('grant', 'Share of the build covered by grants', '%', [0, 0, 0], 'Dome 2: guess of 75% grants, 25% match funding from the CIC. To test with funders', PCT)
p('capex', 'Build cost paid up front (not financed or grant funded)', '£', [109000, 94000, 79000, f"=F{ar[0]-2}*(1-F{ar[0]-1})"], 'Hub 1: existing model, £79k to £109k to find. Dome 2: build x (1 - grant share)', GBP)
p('life', 'Write the up-front cost off over', 'years', 10, 'Accounting convention; confirm with the accountant', NUM)

sec('Central costs')
p('central', 'Central costs today (Xero run-rate)', '£/year', [f"='Today (Xero)'!D{trow['central']}"] * 3,
  'Formula: Today (Xero) sheet, Sep to Nov 2026 x 4', GBP, formula=True)
p('others', 'Members at the locations that keep running', 'children', 295, 'TeamUp 10 Dec 2026: 395 members less the 100 moving to the Hub. The Hub pays central costs in proportion to its share of all members', NUM)

A.column_dimensions['A'].width = 8
A.column_dimensions['B'].width = 52
for c in 'CDEF':
    A.column_dimensions[c].width = 12
A.column_dimensions['G'].width = 20
A.column_dimensions['H'].width = 70
A.freeze_panes = 'C5'


def a(key, case):
    return f"Assumptions!${CC[case]}${R[key]}"


# ---------------------------------------------------------------- P&L
P['A1'] = 'Hero Hub: single-site P&L, 10 years'; P['A1'].font = f_h
P['A2'] = 'Every figure is a formula from the Assumptions sheet. Today\'s prices, no inflation. Draft for discussion, not a forecast.'
P['A2'].font = f_i
P.column_dimensions['A'].width = 4
P.column_dimensions['B'].width = 50
for c in YC + TOT:
    P.column_dimensions[c].width = 13
PR = {}  # (case, key) -> row

lines = [
    # key, label, kind, formula(y, case, col)  kind: h=heading, v=value, t=total, k=kpi
    ('h', 'Members and classes'),
    ('mem', 'Average members', 'k', lambda y, k, c: f"={a(f'm{y+1}', k)}"),
    ('sess', 'Sessions a week per member (average)', 'k2', lambda y, k, c: f"=1+{a('mix2', k)}+2*{a('mix3', k)}+2*{a('mixA', k)}"),
    ('cls', 'Member classes a week', 'k', lambda y, k, c: f"=ROUNDUP({c}{{mem}}*{c}{{sess}}/{a('csize', k)},0)"),
    ('use', 'Share of class slots used', 'p', lambda y, k, c: f"={c}{{cls}}/{a('slots', k)}"),
    ('yld', 'Membership income per member a month (after discounts)', 'g', lambda y, k, c: (f"=((1-{a('mix2', k)}-{a('mix3', k)}-{a('mixA', k)})*{a('fee1', k)}+{a('mix2', k)}*{a('fee2', k)}"
                                                                       f"+{a('mix3', k)}*{a('fee3', k)}+{a('mixA', k)}*{a('feeA', k)})*(1-{a('disc', k)})")),
    ('spare', 'Spare court hours a week in term', 'k', lambda y, k, c: f"=MAX(0,{a('hours', k)}-{c}{{cls}}-{a('proghrs', k)}-{a('party', k)}*{a('phrs', k)})"),
    ('joiners', 'New members joining', 'k', lambda y, k, c: (f"=MAX(0,{c}{{mem}}-{a('m0', k)})+{c}{{mem}}*{a('churn', k)}" if y == 0 else
                                                     f"=MAX(0,{c}{{mem}}-{YC[y-1]}{{mem}})+{c}{{mem}}*{a('churn', k)}")),
    ('h', 'Income'),
    ('i_mem', 'Memberships (1, 2, 3 a week and All-in)', 'v', lambda y, k, c: (f"={c}{{mem}}*12*((1-{a('mix2', k)}-{a('mix3', k)}-{a('mixA', k)})*{a('fee1', k)}"
                                                               f"+{a('mix2', k)}*{a('fee2', k)}+{a('mix3', k)}*{a('fee3', k)}+{a('mixA', k)}*{a('feeA', k)})*(1-{a('disc', k)})")),
    ('i_join', 'Joining fees', 'v', lambda y, k, c: f"={c}{{joiners}}*{a('join', k)}"),
    ('i_lg', 'Weekend mini leagues', 'v', lambda y, k, c: f"={c}{{mem}}*(1-{a('mixA', k)})*{a('lg', k)}*{a('lfee', k)}*3"),
    ('i_camp', 'Holiday camps', 'v', lambda y, k, c: f"={a('cwk', k)}*5*{a('ckid', k)}*{a('cfee', k)}"),
    ('i_hlet', 'Holiday weeks let to other camp providers', 'v', lambda y, k, c: f"=MAX(0,{a('hwk', k)}-{a('cwk', k)})*5*{a('hlet', k)}*{a('hday', k)}"),
    ('i_party', 'Hero Parties', 'v', lambda y, k, c: f"={a('party', k)}*{a('wks', k)}*{a('pfee', k)}"),
    ('i_pp', 'Family Fun Night, over-40s and pay-and-play', 'v', lambda y, k, c: f"={a('ppsess', k)}*{a('ppatt', k)}*{a('ppfee', k)}*{a('wks', k)}"),
    ('i_hire', 'Court hire: spare term-time hours let', 'v', lambda y, k, c: f"={c}{{spare}}*{a('let', k)}*{a('hfee', k)}*{a('twk', k)}"),
    ('inc', 'Total income', 't', lambda y, k, c: f"=SUM({c}{{i_mem}}:{c}{{i_hire}})"),
    ('h', 'Direct costs'),
    ('c_coach', 'Coaching: member classes (head + assistant)', 'v', lambda y, k, c: f"={c}{{cls}}*{a('chrs', k)}*({a('head', k)}+{a('asst', k)})*(1+{a('oncost', k)})*{a('twk', k)}"),
    ('c_camp', 'Camp staff', 'v', lambda y, k, c: f"={a('cwk', k)}*5*MAX(2,ROUNDUP({a('ckid', k)}/{a('ratio', k)},0))*{a('camphrs', k)}*{a('camprate', k)}*(1+{a('oncost', k)})"),
    ('c_party', 'Party staff and extras', 'v', lambda y, k, c: f"={a('party', k)}*{a('wks', k)}*{a('pcost', k)}"),
    ('c_prog', 'Programme staff (leagues, family nights, pay-and-play)', 'v', lambda y, k, c: f"={a('proghrs', k)}*{a('prograte', k)}*(1+{a('oncost', k)})*{a('wks', k)}"),
    ('c_desk', 'Front desk and opening up', 'v', lambda y, k, c: f"={a('deskhrs', k)}*{a('deskrate', k)}*(1+{a('oncost', k)})*{a('wks', k)}"),
    ('c_kit', 'Kit, trophies and equipment', 'v', lambda y, k, c: f"={c}{{joiners}}*{a('kitj', k)}+{c}{{mem}}*((1-{a('mixA', k)})*{a('lg', k)}+{a('mixA', k)})*3*{a('troph', k)}+{a('equip', k)}"),
    ('c_card', 'Card and payment fees', 'v', lambda y, k, c: f"={c}{{inc}}*{a('card', k)}"),
    ('c_frs', 'Flat Rate VAT', 'v', lambda y, k, c: f"={c}{{inc}}*{a('frs', k)}"),
    ('dir', 'Total direct costs', 't', lambda y, k, c: f"=SUM({c}{{c_coach}}:{c}{{c_frs}})"),
    ('gp', 'Gross profit', 't', lambda y, k, c: f"={c}{{inc}}-{c}{{dir}}"),
    ('h', 'Dome costs (no rent: school site)'),
    ('d_fin', 'Supplier finance', 'v', lambda y, k, c: f"=IF({y+1}<={a('finm', k)},{a('fin', k)}*12,0)"),
    ('d_run', 'Running: insurance, power, maintenance', 'v', lambda y, k, c: f"={a('run', k)}*12"),
    ('d_heat', 'Heating', 'v', lambda y, k, c: f"={a('heat', k)}"),
    ('d_dep', 'Up-front build cost, written off', 'v', lambda y, k, c: f"=IF({y+1}<={a('life', k)},{a('capex', k)}/{a('life', k)},0)"),
    ('dome', 'Total Dome costs', 't', lambda y, k, c: f"=SUM({c}{{d_fin}}:{c}{{d_dep}})"),
    ('site', 'Site profit (before central costs)', 'T', lambda y, k, c: f"={c}{{gp}}-{c}{{dome}}"),
    ('cshare', 'Hub share of all members (sets its share of central costs)', 'p', lambda y, k, c: f"={c}{{mem}}/({c}{{mem}}+{a('others', k)})"),
    ('cen', 'Share of central costs (director pay, finance, admin, marketing, software)', 'v', lambda y, k, c: f"={a('central', k)}*{c}{{cshare}}"),
    ('net', 'Net profit', 'T', lambda y, k, c: f"={c}{{site}}-{c}{{cen}}"),
    ('cum', 'Cumulative net profit', 'v', lambda y, k, c: (f"={c}{{net}}" if y == 0 else f"={YC[y-1]}{{cum}}+{c}{{net}}")),
]

r = 4
for k, case in enumerate(CASES):
    P[f'B{r}'] = f'{case} case'
    for c in ['B'] + YC + TOT:
        P[f'{c}{r}'].fill = fill_h; P[f'{c}{r}'].font = f_w
    for c, t in zip(YC + TOT, YEARS + TOTN):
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
            P[f'{c}{r}'].number_format = PCT if kind == 'p' else ('0.00' if kind == 'k2' else (NUM if kind == 'k' else ('£#,##0.00' if kind == 'g' else GBP)))
            P[f'{c}{r}'].font = f_n
        if kind in ('v', 't', 'T') and key != 'cum':
            P[f'M{r}'] = f'=SUM(C{r}:G{r})'; P[f'N{r}'] = f'=SUM(C{r}:L{r})'; P[f'M{r}'].number_format = GBP; P[f'N{r}'].number_format = GBP
        if kind in ('t', 'T'):
            for c in ['B'] + YC + TOT:
                P[f'{c}{r}'].font = f_b; P[f'{c}{r}'].border = top
                if kind == 'T':
                    P[f'{c}{r}'].fill = fill_tot
        r += 1
    r += 2
P.freeze_panes = 'C4'

# ---------------------------------------------------------------- Summary
S['A1'] = 'Hero Hub: single-site P&L, 10-year summary (DRAFT v0.3)'; S['A1'].font = f_h
S['A2'] = ('Hub 1 (Haddenham): financed by Hoop Heroes over 5 years, starting with about 100 local members. Dome 2 (Bicester): CIC and grant funded, opening with about 110 members. Classes of 24 with a head coach and assistant. '
           'The Hub pays a share of today\'s central costs (Xero, Sep to Nov 2026) in line with its share of all members; the other locations carry the rest. Today\'s prices, no inflation.')
S['A2'].font = f_i
S.column_dimensions['A'].width = 4
S.column_dimensions['B'].width = 40
for c in YC + TOT:
    S.column_dimensions[c].width = 13
sr = 4
for k, case in enumerate(CASES):
    S[f'B{sr}'] = f'{case} case'
    for c in ['B'] + YC + TOT:
        S[f'{c}{sr}'].fill = fill_h; S[f'{c}{sr}'].font = f_w
    for c, t in zip(YC + TOT, YEARS + TOTN):
        S[f'{c}{sr}'] = t; S[f'{c}{sr}'].alignment = Alignment(horizontal='right')
    sr += 1
    for key, label, fmt, tot in [('mem', 'Average members', NUM, False), ('cls', 'Member classes a week', NUM, False),
                                 ('use', 'Share of class slots used', PCT, False), ('inc', 'Income', GBP, True),
                                 ('dir', 'Direct costs', GBP, True), ('dome', 'Dome costs', GBP, True),
                                 ('site', 'Site profit (before central costs)', GBP, True), ('cen', 'Share of central costs', GBP, True),
                                 ('net', 'Net profit', GBP, True), ('cum', 'Cumulative net profit', GBP, False)]:
        S[f'B{sr}'] = label
        for c in YC:
            S[f'{c}{sr}'] = f"='P&L'!{c}{PR[(k, key)]}"; S[f'{c}{sr}'].number_format = fmt
        if tot:
            S[f'M{sr}'] = f'=SUM(C{sr}:G{sr})'; S[f'N{sr}'] = f'=SUM(C{sr}:L{sr})'; S[f'M{sr}'].number_format = GBP; S[f'N{sr}'].number_format = GBP
        if key in ('site', 'net'):
            for c in ['B'] + YC + TOT:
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

# ---------------------------------------------------------------- Compare (Hero OS basis)
C = wb.create_sheet('Hub vs locations', 1)
C['A1'] = 'The Hub against today\'s locations, on the Hero OS basis'; C['A1'].font = f_h
C['A2'] = ('Contribution = income net of VAT, less venue costs and coaching/staff pay. Before kit, card fees, the Flat Rate VAT benefit and central costs, '
           'as on the Hero OS Finance Launchpad. Hub = Likely case.')
C['A2'].font = f_i
C.column_dimensions['A'].width = 4; C.column_dimensions['B'].width = 40
for c in 'CDEFGHIJ':
    C.column_dimensions[c].width = 15
C['B4'] = 'Locations today: Hero OS Finance Launchpad, November 2026 (Jess\'s management accounts, site split is a management estimate); members from TeamUp, 10 Dec 2026'
C['B4'].font = f_b
hd = ['Location', 'Members', 'Revenue / month', 'Venue hire', 'Coach pay', 'Contribution / month', 'Margin', 'Contribution / year', 'Per member / year']
for c, t in zip('BCDEFGHIJ', hd):
    C[f'{c}5'] = t; C[f'{c}5'].font = f_w; C[f'{c}5'].fill = fill_h; C[f'{c}5'].alignment = Alignment(wrap_text=True, horizontal='left' if c == 'B' else 'right')
C.row_dimensions[5].height = 30
SITES = [  # name, members, contribution, venue hire, coach pay (Hero OS, Nov 2026)
    ('Bicester', 61, 1066.52, 454.00, 442.75), ('Wendover', 67, 968.31, 629.00, 514.27), ('Marlow', 50, 920.71, 328.00, 405.00),
    ('Holmer Green', 39, 704.96, 318.00, 304.42), ('Aylesbury', 33, 654.94, 273.00, 300.00), ('Great Missenden', 29, 403.95, 302.00, 289.50),
    ('Oxford', 35, 361.39, 500.00, 360.00), ('Tring', 42, 255.45, 540.00, 644.82), ('Sandhurst', 11, -132.25, 375.00, 157.50)]
r = 6; srow = {}
for name, mem, con, hire, coach in SITES:
    srow[name] = r
    C[f'B{r}'] = name; C[f'C{r}'] = mem
    C[f'E{r}'] = hire; C[f'F{r}'] = coach; C[f'G{r}'] = con
    C[f'D{r}'] = f'=G{r}+E{r}+F{r}'
    C[f'H{r}'] = f'=G{r}/D{r}'; C[f'I{r}'] = f'=G{r}*12'; C[f'J{r}'] = f'=I{r}/C{r}'
    for c in 'CEFG':
        C[f'{c}{r}'].font = f_in; C[f'{c}{r}'].fill = fill_in
    r += 1
s0, s1 = 6, r - 1
tot = r
C[f'B{r}'] = 'All nine locations'
for c in 'CDEFGI':
    C[f'{c}{r}'] = f'=SUM({c}{s0}:{c}{s1})'
C[f'H{r}'] = f'=G{r}/D{r}'; C[f'J{r}'] = f'=I{r}/C{r}'
r += 1; avg = r
C[f'B{r}'] = 'Average location'
for c in 'CDEFGI':
    C[f'{c}{r}'] = f'={c}{tot}/9'
C[f'H{r}'] = f'=G{r}/D{r}'; C[f'J{r}'] = f'=I{r}/C{r}'
for rr in range(s0, avg + 1):
    C[f'C{rr}'].number_format = NUM
    for c in 'DEFGIJ':
        C[f'{c}{rr}'].number_format = GBP
    C[f'H{rr}'].number_format = PCT
for rr in (tot, avg):
    for c in 'BCDEFGHIJ':
        C[f'{c}{rr}'].font = f_b; C[f'{c}{rr}'].fill = fill_tot
r += 2
C[f'B{r}'] = 'VAT inside Hub prices'; C[f'C{r}'] = 0.2; C[f'C{r}'].number_format = PCT; C[f'C{r}'].font = f_in; C[f'C{r}'].fill = fill_in
C[f'D{r}'] = 'Hub income is shown net of VAT, as Hero OS shows site revenue'; C[f'D{r}'].font = f_i
vat = f'$C${r}'
r += 2
C[f'B{r}'] = 'Comparison, a year'; C[f'B{r}'].font = f_b; r += 1
ch = ['', 'Average location', 'Wendover + Aylesbury (the Hub replaces them)', 'All nine locations', 'Hub, Year 1', 'Hub, Year 5', 'Hub, Year 6 (finance paid off)']
for c, t in zip('BCDEFGH', ch):
    C[f'{c}{r}'] = t; C[f'{c}{r}'].font = f_w; C[f'{c}{r}'].fill = fill_h; C[f'{c}{r}'].alignment = Alignment(wrap_text=True, horizontal='left' if c == 'B' else 'right')
C.row_dimensions[r].height = 45
r += 1
pl = lambda key, col: f"'P&L'!{col}{PR[(1, key)]}"
staff = lambda col: '+'.join(pl(k, col) for k in ['c_coach', 'c_camp', 'c_party', 'c_prog', 'c_desk'])
W, A_ = srow['Wendover'], srow['Aylesbury']
loc = {  # col: (members, income, venue, staff)
    'C': (f'=C{avg}', f'=D{avg}*12', f'=E{avg}*12', f'=F{avg}*12'),
    'D': (f'=C{W}+C{A_}', f'=(D{W}+D{A_})*12', f'=(E{W}+E{A_})*12', f'=(F{W}+F{A_})*12'),
    'E': (f'=C{tot}', f'=D{tot}*12', f'=E{tot}*12', f'=F{tot}*12'),
    'F': (f'={pl("mem", "C")}', f'={pl("inc", "C")}/(1+{vat})', f'={pl("dome", "C")}', f'={staff("C")}'),
    'G': (f'={pl("mem", "G")}', f'={pl("inc", "G")}/(1+{vat})', f'={pl("dome", "G")}', f'={staff("G")}'),
    'H': (f'={pl("mem", "H")}', f'={pl("inc", "H")}/(1+{vat})', f'={pl("dome", "H")}', f'={staff("H")}'),
}
labels = ['Members', 'Income (net of VAT)', 'Venue: hall hire, or Dome finance, running, heating, write-off', 'Coaching and other staff',
          'Contribution', 'Margin', 'Contribution per member a year', 'Contribution vs Wendover + Aylesbury today']
cr = {lab: r + i for i, lab in enumerate(labels)}
for lab in labels:
    C[f'B{cr[lab]}'] = lab
for col, (m, inc, ven, stf) in loc.items():
    C[f'{col}{cr["Members"]}'] = m
    C[f'{col}{cr["Income (net of VAT)"]}'] = inc
    C[f'{col}{cr[labels[2]]}'] = ven
    C[f'{col}{cr["Coaching and other staff"]}'] = stf
    C[f'{col}{cr["Contribution"]}'] = f'={col}{cr[labels[1]]}-{col}{cr[labels[2]]}-{col}{cr[labels[3]]}'
    C[f'{col}{cr["Margin"]}'] = f'={col}{cr["Contribution"]}/{col}{cr[labels[1]]}'
    C[f'{col}{cr[labels[6]]}'] = f'={col}{cr["Contribution"]}/{col}{cr["Members"]}'
    if col in 'FGH':
        C[f'{col}{cr[labels[7]]}'] = f'={col}{cr["Contribution"]}-$D${cr["Contribution"]}'
    for lab in labels:
        C[f'{col}{cr[lab]}'].number_format = NUM if lab == 'Members' else (PCT if lab == 'Margin' else GBP)
for c in 'BCDEFGH':
    C[f'{c}{cr["Contribution"]}'].font = f_b; C[f'{c}{cr["Contribution"]}'].fill = fill_tot; C[f'{c}{cr["Contribution"]}'].border = top
r = cr[labels[-1]] + 2
for note in ['Locations: one month (November 2026) x 12. Site revenue is Jess\'s allocation; 26 pre-paid members are not allocated to a site.',
             'Hub income includes camps, parties, pay-and-play and letting that most locations do not run today; Hub staff includes camp, party, programme and front-desk pay.',
             'The Flat Rate VAT benefit is left out of both sides, as on Hero OS.']:
    C[f'B{r}'] = note; C[f'B{r}'].font = f_i; r += 1

# ---------------------------------------------------------------- Dome 2 split: Hoop Heroes and the CIC
X = wb.create_sheet('Dome 2 HH and CIC', 2)
X['A1'] = 'Dome 2, Bicester: who gets what, Hoop Heroes and the CIC'; X['A1'].font = f_h
X['A2'] = ('The CIC gets the grants, owns the Dome and pays its running costs. Hoop Heroes runs everything in it, keeps the programme income '
           'and pays the CIC a facility fee. The fee should be a fair market rate under a lease or licence; take advice before applying for grants.')
X['A2'].font = f_i
X.column_dimensions['A'].width = 4; X.column_dimensions['B'].width = 48
for c in YC + ['M']:
    X.column_dimensions[c].width = 12
X['B4'] = 'Facility fee Hoop Heroes pays the CIC'; X['C4'] = 50000; X['D4'] = '£ a year'
X['B5'] = 'Other CIC income (community hire, sponsorship)'; X['C5'] = 0; X['D5'] = '£ a year'
X['B6'] = 'Match funding the CIC needs for the next Dome'; X['C6'] = f'=Assumptions!$F${R["capex"]}'; X['D6'] = '£ (same as Dome 2)'
for rr in (4, 5):
    X[f'C{rr}'].font = f_in; X[f'C{rr}'].fill = fill_in
for rr in (4, 5, 6):
    X[f'C{rr}'].number_format = GBP
d2 = lambda key, c: f"'P&L'!{c}{PR[(3, key)]}"
blocks = [
    ('Hoop Heroes (commercial partner: coaching, sessions, management)', [
        ('hinc', 'Programme income (members, camps, parties, leagues, hire)', lambda c: f'={d2("inc", c)}', 'v'),
        ('hdir', 'Coaching, staff, kit, card fees, Flat Rate VAT', lambda c: f'={d2("dir", c)}', 'v'),
        ('hfee', 'Facility fee to the CIC', lambda c: '=$C$4', 'v'),
        ('hcon', 'Profit before central costs', lambda c: f'={c}{{hinc}}-{c}{{hdir}}-{c}{{hfee}}', 't'),
        ('hcen', 'Share of central costs', lambda c: f'={d2("cen", c)}', 'v'),
        ('hnet', 'Hoop Heroes net profit', lambda c: f'={c}{{hcon}}-{c}{{hcen}}', 'T'),
    ]),
    ('The CIC (facility owner)', [
        ('cfee', 'Facility fee from Hoop Heroes', lambda c: '=$C$4', 'v'),
        ('coth', 'Other income', lambda c: '=$C$5', 'v'),
        ('crun', 'Running: insurance, power, maintenance, fabric fund', lambda c: f'={d2("d_run", c)}', 'v'),
        ('cheat', 'Heating', lambda c: f'={d2("d_heat", c)}', 'v'),
        ('cdep', 'Match funding, written off', lambda c: f'={d2("d_dep", c)}', 'v'),
        ('csur', 'CIC surplus', lambda c: f'={c}{{cfee}}+{c}{{coth}}-{c}{{crun}}-{c}{{cheat}}-{c}{{cdep}}', 'T'),
        ('ccum', 'CIC surplus built up (towards the next Dome\'s match funding)', lambda c: (f'={c}{{csur}}' if c == 'C' else f'={YC[YC.index(c)-1]}{{ccum}}+{c}{{csur}}'), 'v'),
    ]),
    ('Check', [
        ('both', 'Hoop Heroes + CIC (= Dome 2 net profit + other CIC income)', lambda c: f'={c}{{hnet}}+{c}{{csur}}', 'v'),
    ]),
]
r = 8
X[f'B{r}'] = ''
for c, t in zip(YC + ['M'], YEARS + ['10 years']):
    X[f'{c}{r}'] = t; X[f'{c}{r}'].font = f_w; X[f'{c}{r}'].fill = fill_h; X[f'{c}{r}'].alignment = Alignment(horizontal='right')
X[f'B{r}'].fill = fill_h
r += 1
xrow = {}
rr = r
for title, rows_ in blocks:
    rr += 1
    for key, *_ in rows_:
        xrow[key] = rr; rr += 1
    rr += 1
for title, rows_ in blocks:
    X[f'B{r}'] = title; X[f'B{r}'].font = Font(name='Arial', size=10, bold=True, color=NAVY); r += 1
    for key, label, fn, kind in rows_:
        X[f'B{r}'] = label
        for c in YC:
            X[f'{c}{r}'] = fn(c).format(**xrow); X[f'{c}{r}'].number_format = GBP
        if key != 'ccum':
            X[f'M{r}'] = f'=SUM(C{r}:L{r})'; X[f'M{r}'].number_format = GBP
        if kind in ('t', 'T'):
            for c in ['B'] + YC + ['M']:
                X[f'{c}{r}'].font = f_b; X[f'{c}{r}'].border = top
                if kind == 'T':
                    X[f'{c}{r}'].fill = fill_tot
        r += 1
    r += 1
X[f'B{r}'] = ('Not included: grants the CIC could get for community sessions (it could commission Hoop Heroes to run them), '
              'and how the CIC finds its first match funding (for example a loan from Hoop Heroes or local fundraising).')
X[f'B{r}'].font = f_i

wb.save(OUT)
print('saved', OUT)
