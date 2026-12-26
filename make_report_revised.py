"""Build the submission report from computed artifacts."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Preformatted,KeepTogether
from xml.sax.saxutils import escape
ROOT=Path(__file__).resolve().parent
o=ROOT/'outputs'; q=json.loads((o/'quality.json').read_text()); a=json.loads((o/'answers.json').read_text()); e=json.loads((o/'experiment.json').read_text())
d=pd.read_parquet(ROOT/'data/orders_post.parquet')
NAVY=colors.HexColor('#152335'); GRAY=colors.HexColor('#536578'); PURPLE=colors.HexColor('#177A70'); PALE=colors.HexColor('#F0F5F4'); GREEN=colors.HexColor('#136B5D'); RED=colors.HexColor('#A43C49')
ss=getSampleStyleSheet()
ss.add(ParagraphStyle(name='Head',fontName='Helvetica-Bold',fontSize=23,leading=27,textColor=NAVY,spaceAfter=12))
ss.add(ParagraphStyle(name='Sub',fontName='Helvetica-Bold',fontSize=13,leading=16,textColor=PURPLE,spaceBefore=8,spaceAfter=6))
ss.add(ParagraphStyle(name='BodyZ',fontName='Helvetica',fontSize=10.7,leading=15,textColor=NAVY,spaceAfter=7))
ss.add(ParagraphStyle(name='SmallZ',fontName='Helvetica',fontSize=8.5,leading=11.5,textColor=GRAY,spaceAfter=5))
ss.add(ParagraphStyle(name='CellZ',fontName='Helvetica',fontSize=8.2,leading=10.7,textColor=NAVY))
ss.add(ParagraphStyle(name='CellHead',fontName='Helvetica-Bold',fontSize=8.2,leading=10.7,textColor=colors.white))
ss.add(ParagraphStyle(name='SQLZ',fontName='Courier',fontSize=7.4,leading=9.2,textColor=NAVY,backColor=colors.HexColor('#F1F4F8'),borderPadding=7,spaceAfter=8))
ss.add(ParagraphStyle(name='Kicker',fontName='Helvetica-Bold',fontSize=9,leading=11,textColor=PURPLE,spaceAfter=7))
doc=SimpleDocTemplate(str(o/'Zippto_Night_Owl_Final_Report.pdf'),pagesize=A4,title='Zippto Night Owl | Decision Analysis',author='Manoj Bari',rightMargin=42,leftMargin=42,topMargin=56,bottomMargin=43)
story=[]
def p(x,style='BodyZ'):return Paragraph(x,ss[style])
def add(x,style='BodyZ'):story.append(p(x,style))
def head(k,t):
    add(k,'Kicker');add(t,'Head')
def sub(t):add(t,'Sub')
def tab(headers,rows,widths=None):
    values=[[p(escape(str(v)),'CellHead') for v in headers]]+[[p(escape(str(v)),'CellZ') for v in row] for row in rows]
    t=Table(values,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,PALE]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.5,colors.white)]))
    story.extend([t,Spacer(1,9)])
def page():story.append(PageBreak())
def fmt(x,digits=2):return f'{x:,.{digits}f}'
def rupee(x):return 'INR '+fmt(x)
def sig(x):return f'{x:.3g}'
def draw(c,doc):
    w,h=A4;c.setFillColor(NAVY);c.rect(0,h-32,w,32,fill=1,stroke=0);c.setFillColor(colors.white);c.setFont('Helvetica-Bold',9);c.drawString(42,h-21,'ZIPPTO NIGHT OWL  |  BUSINESS ANALYSIS')
    c.setFillColor(GRAY);c.setFont('Helvetica',8);c.drawString(42,25,'India AI Open  |  Data Analyst (Gen AI)  |  Manoj Bari');c.drawRightString(w-42,25,str(doc.page))
head('EXECUTIVE SUMMARY  |  CFO MEMO','Zippto Night Owl: is late-night delivery worth the cost?')
add('Prepared for the CFO and Growth Team  |  Manoj Bari  |  26 December 2026','SmallZ')
add('Zippto introduced midnight-to-4 AM grocery delivery to build customer habits. The question is whether that additional demand pays for the service. The analysis finds that customers do use it, but the current operating model is losing money. <b>Recommendation:</b> end the blanket delivery-fee waiver and run a smaller, carefully measured pilot in Bengaluru and Mumbai before expanding.')
tab(['Evidence','What it means'],[
['Financial performance','Night contribution is INR -21.52/order versus +97.17/day. Night orders lost INR 631,513 in eight weeks after the specified INR 2,060,800 fixed night-store cost. All four cities are negative.'],
['Impact of free delivery','Free delivery produces 0.7467 versus 0.6501 night orders per assigned user (+14.85%; 95% CI of difference +0.0670 to +0.1262). Week 9 lift is +36.57%; week 16 is effectively zero.'],
['Customer behaviour','85.72% of night customers repeat within 8 weeks, and night on-time delivery is 80.31%. But night conversion lift is not significant (p=0.377); daytime orders/user show no detectable lift (p=0.275).']], [125,386])
sub('What would it take to break even?')
add('At observed mix, night variable contribution is INR 48.71/order before fixed store cost. Break-even requires about 42,308 night orders over eight weeks (+44.2% vs 29,343), or a 30.6% reduction in night fixed cost, holding volume and unit economics constant. Bengaluru is closest to break-even (INR -1.77/order); Hyderabad is worst (INR -52.14/order).')
sub('Risks and next steps')
add('Cost reductions may harm availability and SLA; discount removal could shrink volume. Shared-store costs are not independently randomized, and the experiment does not prove service launch caused retention. Refund-adjusted margin is even lower (INR -24.36/night order). Run a new store-level pilot with pre-registered margin and 30-day repeat targets, compare against controls, and require sustained positive fully loaded contribution before expansion.')
add('Source: official Zippto Night Owl v1.1 dataset, 03 Aug-22 Nov 2026. Launch period: 28 Sep-22 Nov 2026 inclusive, local IST. All figures use deduplicated, non-test delivered orders.','SmallZ')
page()
head('PROJECT OVERVIEW','From messy data to a business decision')
add('This project examines whether Zippto\'s Night Owl service is financially sustainable and whether the delivery-fee experiment changes how customers order. The aim is to give the CFO a recommendation backed by the actual data, not just a dashboard.')
sub('Scope and definitions')
tab(['Item','Definition'],[
['Observation window','03 Aug to 22 Nov 2026 (16 weeks)'],
['Post-launch window','28 Sep to 22 Nov 2026 (8 weeks)'],
['Night order','Placed from 00:00 to before 04:00 IST'],
['Day order','Any other local order time'],
['Analysis population','Cleaned, non-test, delivered orders; refunds linked separately'],
['Experiment population','All 42,000 assigned users, including users who placed no orders']], [150,361])
sub('How the project works')
tab(['Stage','Tool and approach'],[
['Data preparation','Python and Pandas: inspect raw CSV files, standardize values, remove duplicates and build a clean order-level fact table.'],
['Business questions','SQLite: joins, aggregation, CTEs and window functions to calculate the twelve required answers.'],
['Experiment analysis','NumPy and SciPy: compare randomized groups, confidence intervals, significance and weekly impact.'],
['Interactive reporting','Streamlit and Plotly: filter by city, hour band, week, experiment group and store; drill down to grouped performance details.'],
['Validation','Automated checks reconcile the raw and cleaned row counts, refund links, date conversions, cost calendar and dashboard KPIs.']], [150,361])
add('The report is organized around the main decision, data quality, economics, the experiment, all twelve SQL answers and additional analyses. Source: official Zippto Night Owl v1.1 dataset and accompanying cost sheet.', 'SmallZ')
page()
head('DATA PREPARATION  |  M1','Getting the data ready for analysis')
add('The original file contains 340,249 rows, but not every row represents a real delivered order. The analysis first standardizes timestamps and cities, then removes duplicate IDs and test orders. Refunds are kept separately and linked to their original orders so that net GMV is accurate.')
tab(['Issue / scope','Affected rows','Treatment and verification'],[
['Mixed timestamp formats (raw)','102,224 UTC; 238,025 IST','Legacy POS timestamps end Z; add 5:30 for IST. App timestamps already IST. All duplicate timestamps agree after conversion.'],
['City aliases (raw)',fmt(q['raw_city_alias_rows'],0),'Trim/casefold; map BLR/Bangalore to Bengaluru, Bombay to Mumbai, Gurgaon to Gurugram, Hyd to Hyderabad. Match store dimension.'],
['Duplicate IDs','3,702 (1,133 exact)','After normalization, confirm each duplicate agrees on business fields. Keep one order_id, preserving refund IDs.'],
['Test orders','917 raw; 900 unique','Exclude is_test=True after deduplication.'],
['Refund records','10,005 unique','Strip -R suffix, sum absolute negative GMV by parent order_id, left join to original delivered order. Zero orphan refunds.'],
['Cancelled orders','8,661 unique','Exclude; missing delivered_minutes is expected for non-deliveries.'],
['Missing promo codes','280,899 raw','Valid no-promotion rows. No imputation.']], [115,104,292])
sub('Row count reconciliation')
tab(['Stage','Rows','Change'],[['Raw',fmt(q['raw_rows'],0),'Starting point'],['Unique order IDs',fmt(q['after_dedup'],0),'-3,702'],['Non-test records',fmt(q['after_tests'],0),'-900'],['Delivered fact',fmt(q['delivered_rows'],0),'-10,005 refunds; -8,661 cancelled']], [190,130,191])
add('Dimension checks: 42,000 customers/assignments, 28 stores, 240 riders. All delivered foreign keys resolve; city agrees with store, no refund exceeds original GMV beyond rounding tolerance, and all delivered timestamps are within the 16-week observation window. Night delivered orders all use enabled stores.','SmallZ')
page()
head('UNIT ECONOMICS  |  M2','Why late-night orders lose money')
add('GMV tells us how much customers spend, not how much Zippto earns. The supplied cost sheet defines: <b>net revenue = 22% x (GMV - discount) + delivery fee</b>. Contribution = net revenue - rider cost by local hour - INR 7 packaging/order - night fixed store cost. Net GMV and refund rate separately deduct linked refunds.')
tab(['Per-order bridge (INR)','Day','Night'],[
['Gross order value','575.30','475.08'],
['Net revenue',fmt(a[5]['rows'][0]['net_revenue']/144383),fmt(a[5]['rows'][1]['net_revenue']/29343)],
['Rider cost',fmt(5026270/144383),'58.00'],['Packaging cost','7.00','7.00'],
['Store cost','0.00',fmt(2060800/29343)],['Contribution','97.17','-21.52'],
['Refund-adjusted sensitivity','94.88','-24.36']], [225,143,143])
add('The biggest night-specific expense is store operation: 16 enabled stores x 56 nights = 896 store-nights, at INR 2,300 each. There are 0 zero-order store-nights in the observed data; nevertheless the calculation includes them. Day orders incur no night store cost.')
sub('Contribution per order by city and IST hour band (INR)')
heat=d.groupby(['city','hour_band']).contribution.mean().unstack()
bands=['00–04 Night','04–06','06–12','12–18','18–22','22–24']
rows=[]
for city,row in heat.iterrows():
    rows.append([city]+[fmt(row[b]) if b in heat and pd.notna(row[b]) else 'No orders' for b in bands])
tab(['City','00-04','04-06','06-12','12-18','18-22','22-24'],rows,[92,70,70,70,70,70,69])
add('City differences are driven largely by fixed cost per order, because all four cities have four enabled stores. The same INR 515,200 cost is spread across 10,070 night orders in Bengaluru, but only 5,061 in Hyderabad. The 04:00-06:00 band has no orders; this is not a zero margin.','SmallZ')
sub('Refund sensitivity')
add('The primary calculation uses the provided cost-sheet formula. As a more conservative scenario, deduct 22% of refunded GMV from contribution; this assumes lost gross margin but no recovery of rider, package, or fixed cost. The decision does not change.')
page()
head('A/B TEST  |  M4','Did free delivery make a difference?')
add('To compare the offer fairly, the experiment is analysed at the user level: 21,098 free-delivery and 20,902 control users. Every assigned customer is included, even those who never ordered at night. This avoids overstating the impact by comparing only active customers. The observation window is weeks 9-16.')
tab(['Randomization diagnostic','Result','Interpretation'],[['50:50 sample ratio (chi-square)',f'p={e["srm_p"]:.3f}','No detected sample ratio mismatch'],['City balance (chi-square)',f'p={e["city_balance_p"]:.3f}','No detected city imbalance'],['Pre-launch orders/user','3.408 vs 3.414; SMD -0.002','Very small standardized imbalance'],['Pre-launch GMV/user','1,961.78 vs 1,972.91; SMD -0.006','Very small standardized imbalance']],[180,150,181])
sub('Treatment effects (free delivery minus control)')
rows=[]
for i,m in enumerate(e['comparisons']):
    factor=100 if i==0 else 1
    name=['Night conversion (%)','Night orders/user','Night AOV (INR)','Night margin/order (INR)','Night margin/user (INR)','Day orders/user'][i]
    rows.append([name,fmt(m['free_delivery']*factor,3),fmt(m['control']*factor,3),fmt(m['difference']*factor,3),f'{m["ci_low"]*factor:.3f} to {m["ci_high"]*factor:.3f}',sig(m['p_value'])])
tab(['Metric','Free','Control','Diff.','95% CI (diff.)','p'],rows,[139,63,63,61,121,64])
add('Night frequency lift is 14.85%. Conversion means at least one delivered night order; we cannot measure visit-to-order conversion without sessions. AOV and margin per order are ratios of arm totals, not averages of users\' individual ratios.')
add('Statistical method: differences in user-level means and the delta method for ratios, with two-sided tests and 95% confidence intervals. Margin inference uses realized proportional store-night allocation; shared fixed cost can induce dependence, so these are descriptive allocation-based intervals, not a causal test of independently randomized store costs. No multiple-testing correction; frequency is the main demand endpoint.','SmallZ')
page()
head('CUSTOMER BEHAVIOUR  |  M4','The early excitement does not last')
weekly=e['weekly']
rows=[[w['week'],fmt(w['free_delivery'],4),fmt(w['control'],4),fmt(w['lift_pct'],2)+'%'] for w in weekly]
tab(['Week','Free: orders/user','Control: orders/user','Lift'],rows,[90,140,145,136])
# Show the weekly change rather than leaving readers to infer it from the table.
g=Drawing(511,118)
xs=[32+i*63 for i in range(8)]
ys=[19+(w['lift_pct']+2)*2.0 for w in weekly]
g.add(String(3,106,'Free-delivery frequency lift (%)',fontName='Helvetica-Bold',fontSize=9,fillColor=NAVY))
for level in [0,10,20,30,40]:
    yy=19+(level+2)*2
    g.add(Line(32,yy,477,yy,strokeColor=colors.HexColor('#D6E2DF'),strokeWidth=.5))
    g.add(String(4,yy-3,str(level),fontSize=7,fillColor=GRAY))
for i in range(7):
    g.add(Line(xs[i],ys[i],xs[i+1],ys[i+1],strokeColor=PURPLE,strokeWidth=2))
for i,w in enumerate(weekly):
    g.add(Circle(xs[i],ys[i],3,fillColor=PURPLE,strokeColor=colors.white))
    g.add(String(xs[i],5,str(w['week']),fontSize=8,textAnchor='middle',fillColor=GRAY))
g.add(String(xs[0]+8,ys[0]+2,'36.57%',fontSize=8,fillColor=PURPLE))
g.add(String(xs[-1]-5,ys[-1]+7,'-0.03%',fontSize=8,textAnchor='end',fillColor=PURPLE))
story.append(g)
sub('Comparing the first and last four weeks')
n=e['novelty']
add(f'For each assigned user, calculate mean weekly night orders in weeks 9-12 and 13-16; take late minus early, then compare arms. Difference in changes = {n["difference_in_weekly_effect_late_minus_early"]:.4f} weekly orders per user; 95% CI [{n["ci_low"]:.4f}, {n["ci_high"]:.4f}], p={sig(n["p_value"])}. This supports a fading treatment effect rather than evidence of a sustained gain.')
sub('What the experiment cannot tell us')
add('Randomization checks are diagnostics, not proof of independence. Users in the same household/store can influence each other; fee waivers may shift orders between times or affect store congestion. Only eight weeks are observed. Assignment balance cannot rule out unmeasured interference, compliance issues, or changing demand conditions. AOV is conditional on orders and may reflect composition changes.')
add('Guardrails: monitor service reliability, discounts, refund rate, margin, incremental day demand, and repeat behavior in a new, longer store-level randomized pilot. Avoid interpreting the high repeat rate as proof of causal habit formation.')
page()
def answer_summary(ans):
    rows=ans['rows']
    return ' | '.join(', '.join(f'{key.replace("_"," ")}: {fmt(v,4).rstrip("0").rstrip(".") if isinstance(v,float) else f"{v:,}" if isinstance(v,int) else v}' for key,v in row.items() if v is not None) for row in rows)
def qa(ans):
    add(ans['question'],'Sub')
    # Use compact result table keyed by exact output column.
    r=ans['rows'];headers=list(r[0]);wr=[511/len(headers)]*len(headers)
    values=[[fmt(v,6).rstrip('0').rstrip('.') if isinstance(v,float) else f'{v:,}' if isinstance(v,int) else '-' if v is None else v for v in row.values()] for row in r]
    tab([k.replace('_',' ') for k in headers],values,wr)
    story.append(Preformatted(ans['query'],ss['SQLZ'],maxLineLength=109))
    comments=['This is the clean baseline across all sixteen weeks.','Bengaluru leads in net GMV, followed by Mumbai.','Around one in six post-launch orders was placed at night.','Night baskets are smaller by INR 100.22 on average.','Night orders are more often on time, despite weaker profitability.','The night operating cost turns positive variable contribution into a loss.','Hyderabad has the weakest margin per night order; Bengaluru is closest to break-even.','A high repeat rate describes observed behaviour; it does not establish a causal habit effect.','Night orders have a higher refunded share of GMV.','Duplicate keys, not just exact rows, determine the removal count.','Raw UTC timestamps must be converted before defining the night window.','The offer increases order frequency by 14.855%, using all assigned users as the denominator.']
    idx=int(ans['question'].split('.')[0])-1
    add(comments[idx],'SmallZ')
head('BUSINESS QUESTIONS  |  SQL APPENDIX','Questions 1-3')
add('Every query runs using the SQLite tables created by analysis.py. orders is the clean delivered fact (all 16 weeks); store_nights is the full cost calendar; assignments retains all users; quality is the audit record; raw_orders preserves the raw identifiers and timestamp fields.','SmallZ')
for i in range(3):qa(a[i])
page()
head('BUSINESS QUESTIONS  |  SQL APPENDIX','Questions 4-5')
for i in range(3,5):qa(a[i])
sub('Why delivery rates differ')
add('Night on-time percentage is about 13.73 percentage points higher than day, despite greater rider costs and lower basket size. This may reflect differences in traffic, promises or order mix; it is not evidence that the launch caused operational improvement.')
page()
head('BUSINESS QUESTIONS  |  SQL APPENDIX','Questions 6-7')
for i in range(5,7):qa(a[i])
page()
head('BUSINESS QUESTIONS  |  SQL APPENDIX','Questions 8-10')
for i in range(7,10):qa(a[i])
page()
head('BUSINESS QUESTIONS  |  SQL APPENDIX','Questions 11-12')
for i in range(10,12):qa(a[i])
add('Interpretation: group frequency is calculated using assigned users, including non-orderers, rather than only users with orders. Division by active customers would bias this metric.','SmallZ')
page()
head('ADDITIONAL ANALYSIS  |  M7','What else can we learn from the data?')
sub('Do night users order more during the day?')
tab(['Post-launch cohort','Users','Day orders/user','Pre-launch all orders/user'],[[('Night user' if x['converted'] else 'No night order'),f'{x["users"]:,}',fmt(x['day_orders_per_user'],3),fmt(x['pre_orders_per_user'],3)] for x in e['spillover']],[145,90,135,141])
add('Day frequency is nearly identical. This is a descriptive comparison, not causal. Randomized free-delivery assignment has day-order lift +0.033 orders/user (95% CI -0.026 to +0.091; p=0.275). No detectable day spillover.')
sub('4-week night demand forecast')
tab(['Week','Forecast','Illustrative 95% interval'],[[r['week'],f'{r["forecast"]:,.0f}',f'{r["low"]:,.0f} to {r["high"]:,.0f}'] for r in e['forecast']],[131,175,205])
add('The forecast uses the average of the most recent four weeks. Testing against a two-week holdout produced an average absolute error of 79 orders. Intervals use a t-based one-period prediction interval under stable independent demand. There are only eight observations: trend, seasonality and intervention changes cannot be reliably estimated.')
sub('AI assistance and judgment')
add('ChatGPT was used to assist with the Python cleaning pipeline, SQL queries, statistical analysis, Streamlit dashboard and report. Its outputs were checked against the supplied data and cost sheet. A first exact-row deduplication check found only 1,133 duplicates; this was incomplete because some copies use differing city spellings and timezone formats. Corrected by canonicalizing city/time and deduplicating order_id after asserting normalized records agree. Final count: 3,702 duplicate rows. The pipeline asserts row reconciliation, refund links, dimension keys, and full fixed-cost allocation; the dashboard is tested against SQL totals. Candidate should rerun and independently review these checks before submission and disclose AI assistance honestly.')
add('Ask-the-data feature: deterministic lookup of the 12 verified queries by number or keyword, not a generative chatbot. No external API key is required.','SmallZ')
doc.build(story,onFirstPage=draw,onLaterPages=draw)
print(doc.filename)
