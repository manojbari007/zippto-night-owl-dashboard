"""Zippto Night Owl — responsive Streamlit dashboard."""
from pathlib import Path
from html import escape
import json
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Zippto | Night Owl",page_icon="🌙",layout="wide")
def _native_theme_type():
    try:
        return getattr(st.context.theme,'type',None) or 'dark'
    except Exception:
        return 'dark'

native_theme=_native_theme_type()
if 'light_mode' not in st.session_state:
    st.session_state['light_mode']=(native_theme=='light')
is_light=bool(st.session_state['light_mode'])
mismatch_filter=('[data-testid="stDataFrame"]{filter:invert(0.92) hue-rotate(180deg);border-radius:10px;overflow:hidden}' if is_light!=(native_theme=='light') else '')

if is_light:
    LIME='#4D7C0F'; LIME_ON='#FFFFFF'; LAV='#6D28D9'; TEAL='#0F766E'; RED='#DC2626'
    INK='#111827'; MUTED='#475569'; GRID='#E2E8F0'; PANEL='#FFFFFF'
    ZERO='#94A3B8'; HLINE='#64748B'; TIP_BG='#FFFFFF'; TIP_INK='#0F172A'
    APP_BG='radial-gradient(ellipse at top right,#EAE6FD 0%,#F5F7FC 44%,#F5F7FC 100%)'
    HEADING='#0F172A'; SUB_TEXT='#475569'; LABEL_TEXT='#334155'; FOOTER_TEXT='#64748B'
    CARD_BORDER='#DCE3EF'; CTRL_BG='#FFFFFF'; CTRL_BORDER='#CBD5E1'; DIVIDER='#CBD5E1'
    KPI_BG='#FFFFFF'; KPI_BORDER='#DCE3EF'; KPI_LABEL='#475569'
    KPI_ACTIVE_BG='linear-gradient(120deg,#D2FC8A,#A7E967)'; KPI_ACTIVE_BORDER='#84CC16'
    KPI_ACTIVE_INK='#102321'; KPI_ACTIVE_LABEL='#253B24'; KPI_SHADOW='0 8px 20px rgba(77,124,15,.18)'
    KPI_FOCUS='#0F172A'; BRAND_ICON_BG='#C5F879'; BRAND_ICON_INK='#111827'; PANEL_ACCENT='#4D7C0F'
    INSIGHT_BG='#F1EEFE'; INSIGHT_BORDER='#D6CCF9'; CODE_BG='#F1F5F9'; CODE_INK='#0F172A'
else:
    LIME='#C5F879'; LIME_ON='#102321'; LAV='#A796F7'; TEAL='#56CFCA'; RED='#FF8C85'
    INK='#E9EBF6'; MUTED='#A2A9C0'; GRID='#273044'; PANEL='#131B2D'
    ZERO='#52607C'; HLINE='#6A7894'; TIP_BG='#202942'; TIP_INK='#E9EBF6'
    APP_BG='radial-gradient(ellipse at top right,#242044 0%,#0D1020 38%,#0D1020 100%)'
    HEADING='#F4F5FB'; SUB_TEXT='#AEB5CF'; LABEL_TEXT='#AAB3CA'; FOOTER_TEXT='#919AB2'
    CARD_BORDER='#273044'; CTRL_BG='#171F32'; CTRL_BORDER='#364157'; DIVIDER='#3B4359'
    KPI_BG='#151D30'; KPI_BORDER='#242E44'; KPI_LABEL='#AAB3CA'
    KPI_ACTIVE_BG='linear-gradient(120deg,#D2FC8A,#A7E967)'; KPI_ACTIVE_BORDER='#C5F879'
    KPI_ACTIVE_INK='#102321'; KPI_ACTIVE_LABEL='#253B24'; KPI_SHADOW='0 8px 22px rgba(197,248,121,.2)'
    KPI_FOCUS='#F4F5FB'; BRAND_ICON_BG='#C5F879'; BRAND_ICON_INK='#111827'; PANEL_ACCENT='#C5F879'
    INSIGHT_BG='#262341'; INSIGHT_BORDER='#39345A'; CODE_BG='#171F32'; CODE_INK='#E9EBF6'

st.markdown(f"""<style>
.stApp {{background:{APP_BG};color:{INK}}}
[data-testid="stHeader"] {{background:transparent;height:0}}
[data-testid="stToolbar"] {{display:none}}
.block-container {{max-width:1600px;padding:1.25rem 1.6rem 2rem}}
h1,h2,h3 {{color:{HEADING};letter-spacing:-.025em}}
[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,[data-testid="stWidgetLabel"] p,[data-testid="stToggle"] label,[data-testid="stTabs"] button {{color:{INK}}}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p {{color:{MUTED}}}
[data-testid="stVerticalBlockBorderWrapper"] {{border-color:{CARD_BORDER};background:{PANEL};border-radius:14px}}
[data-testid="stSelectbox"] label,[data-testid="stTextInput"] label {{font-size:.82rem;color:{LABEL_TEXT}}}
[data-testid="stSelectbox"] [data-baseweb="select"]>div,[data-testid="stTextInput"] input {{background:{CTRL_BG};border-color:{CTRL_BORDER};color:{INK};border-radius:8px}}
[data-testid="stSelectbox"] [data-baseweb="select"] * {{color:{INK}}}
[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"] {{background:{PANEL}!important;color:{INK}!important;border-color:{CTRL_BORDER}!important}}
[role="option"]:hover,[role="option"][aria-selected="true"] {{background:{INSIGHT_BG}!important;color:{INK}!important}}
[data-testid="stRadio"] label {{font-size:.88rem;color:{INK}}}
[data-testid="stRadio"] [role="radiogroup"] {{gap:.6rem;flex-wrap:wrap}}
[data-testid="stExpander"] {{border-color:{CARD_BORDER};background:{PANEL};border-radius:12px}}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary span {{color:{INK}}}
[data-testid="stCode"] pre,[data-testid="stCode"] code {{background:{CODE_BG}!important;color:{CODE_INK}!important}}
[data-testid="stJson"] {{background:{CODE_BG};border:1px solid {CARD_BORDER};border-radius:10px;padding:8px}}
[data-testid="stDownloadButton"] button {{background:{CTRL_BG};color:{INK};border-color:{CTRL_BORDER}}}
[data-testid="stDownloadButton"] button:hover {{border-color:{PANEL_ACCENT};color:{PANEL_ACCENT}}}
[data-testid="stTabs"] [aria-selected="true"] {{color:{PANEL_ACCENT};border-bottom-color:{PANEL_ACCENT}}}
{mismatch_filter}
.brand {{display:flex;align-items:center;gap:10px;margin:.3rem 0 .8rem}}
.brand-icon {{display:flex;align-items:center;justify-content:center;background:{BRAND_ICON_BG};color:{BRAND_ICON_INK};border-radius:12px;width:39px;height:39px;font-size:22px}}
.brand-name {{font-size:1.6rem;letter-spacing:-.055em;font-weight:800;color:{HEADING}}}
.brand-sub {{border-left:1px solid {DIVIDER};padding-left:12px;color:{SUB_TEXT};font-size:1rem;white-space:nowrap}}
.date {{padding:8px 12px;background:{CTRL_BG};border:1px solid {CTRL_BORDER};border-radius:12px;text-align:center;font-size:.82rem;color:{INK};white-space:nowrap}}
.heading {{margin:8px 0 4px;font-size:1.65rem;line-height:1.2;font-weight:750;color:{HEADING}}}
.subheading {{color:{MUTED};font-size:.86rem;margin-bottom:10px}}
.kpi {{min-height:104px;padding:15px 13px;background:{KPI_BG};border:1px solid {KPI_BORDER};color:{INK};border-radius:15px;box-sizing:border-box;cursor:pointer;user-select:none;transition:background .18s ease,border-color .18s ease,color .18s ease,transform .18s ease,box-shadow .18s ease}}
.kpi.primary,.kpi:hover,.kpi:focus-visible {{background:{KPI_ACTIVE_BG};border-color:{KPI_ACTIVE_BORDER};color:{KPI_ACTIVE_INK};box-shadow:{KPI_SHADOW};transform:translateY(-2px)}}
.kpi-label {{font-size:.85rem;color:{KPI_LABEL};display:flex;align-items:center;gap:8px;white-space:normal;font-weight:600;transition:color .18s ease}}
.kpi.primary .kpi-label,.kpi:hover .kpi-label,.kpi:focus-visible .kpi-label {{color:{KPI_ACTIVE_LABEL}}}
.kpi:focus-visible {{outline:2px solid {KPI_FOCUS};outline-offset:2px}}
[data-testid="stHorizontalBlock"]:has(.kpi:hover) .kpi.primary:not(:hover) {{background:{KPI_BG};border-color:{KPI_BORDER};color:{INK};box-shadow:none;transform:none}}
[data-testid="stHorizontalBlock"]:has(.kpi:hover) .kpi.primary:not(:hover) .kpi-label {{color:{KPI_LABEL}}}
.kpi-value {{font-size:clamp(1.2rem,2.0vw,1.85rem);font-weight:750;letter-spacing:-.04em;white-space:nowrap;text-align:center;margin-top:10px}}
.panel-title {{font-size:1.06rem;font-weight:700;color:{HEADING};border-left:3px solid {PANEL_ACCENT};padding-left:9px;margin:.15rem 0 .45rem}}
.panel-note {{font-size:.79rem;color:{MUTED}}}
.insight {{background:{INSIGHT_BG};border:1px solid {INSIGHT_BORDER};border-radius:12px;padding:16px;line-height:1.55;color:{INK}}}
.footer {{color:{FOOTER_TEXT};border-top:1px solid {CARD_BORDER};padding-top:12px;font-size:.78rem;margin-top:15px}}
@media(max-width:1000px){{.block-container{{padding:1rem .9rem}}.kpi-value{{font-size:1.35rem}}}}
@media(max-width:700px){{.brand-sub{{font-size:.9rem}}.kpi{{min-height:90px}}.kpi-value{{font-size:1.5rem}}.block-container{{padding:.75rem}}}}
</style>""",unsafe_allow_html=True)

@st.cache_data
def load():
    orders=pd.read_parquet(ROOT/'data/orders_post.parquet')
    users=pd.read_parquet(ROOT/'data/assignments.parquet')
    calendar=pd.read_csv(ROOT/'data/store_nights.csv')
    read=lambda name:json.loads((ROOT/'outputs'/name).read_text())
    return orders,users,calendar,read('answers.json'),read('quality.json'),read('experiment.json')
orders,users,calendar,answers,quality,original_exp=load()
GROUPS={'control':'Control','free_delivery':'Free delivery'}
COLORS={'Control':LAV,'Free delivery':LIME}
CITIES=sorted(orders.city.unique())
WEEKS=list(range(9,17))
BANDS={'Night':'Night','Day':'Day','All':'All','00–04 Night':'00–04 Night','04–06':'04–06','06–12':'06–12','12–18':'12–18','18–22':'18–22','22–24':'22–24'}

def money(v,dec=2):
    if not np.isfinite(v):return '—'
    return ('-' if v<0 else '')+'₹'+f'{abs(v):,.{dec}f}'
def num(v,dec=0):
    return '—' if not np.isfinite(v) else f'{v:,.{dec}f}'
def pct(v):
    return '—' if not np.isfinite(v) else f'{v*100:.2f}%'
def mean(x):
    return x.mean() if len(x) else np.nan
def ratio(n,d):
    return n/d if d else np.nan
def compact(v):
    return ('-' if v<0 else '')+'₹'+(f'{abs(v)/1e6:.2f}m' if abs(v)>=1e6 else f'{abs(v):,.0f}')
def metric_cards(labels,group_key=None):
    gkey=group_key or globals().get('page','default')
    cols=st.columns(len(labels),gap='small')
    for i,(label,value,symbol) in enumerate(labels):
        with cols[i]:
            st.markdown(f'<div class="kpi {"primary" if i==0 else ""}" role="button" tabindex="0" aria-pressed="{"true" if i==0 else "false"}" data-kpi-page="{escape(gkey)}" data-kpi-idx="{i}"><div class="kpi-label"><span>{escape(symbol)}</span>{escape(label)}</div><div class="kpi-value">{escape(str(value))}</div></div>',unsafe_allow_html=True)
    st.html("""<script>
(() => {
  const KEY_PREFIX = 'zippto_kpi_active:';
  const getSaved = (page) => {
    try { const v = sessionStorage.getItem(KEY_PREFIX + page); return v === null ? '0' : v; }
    catch { return '0'; }
  };
  const setSaved = (page, idx) => {
    try { sessionStorage.setItem(KEY_PREFIX + page, String(idx)); } catch {}
  };
  const applyRow = (page, activeIdx) => {
    const cards = document.querySelectorAll('.kpi[data-kpi-page="' + CSS.escape(page) + '"]');
    if (!cards.length) return;
    let found = false;
    cards.forEach((c) => {
      if (c.dataset.kpiIdx === String(activeIdx)) found = true;
    });
    const target = found ? String(activeIdx) : '0';
    cards.forEach((c) => {
      const on = c.dataset.kpiIdx === target;
      if (c.classList.contains('primary') !== on) c.classList.toggle('primary', on);
      const ap = on ? 'true' : 'false';
      if (c.getAttribute('aria-pressed') !== ap) c.setAttribute('aria-pressed', ap);
    });
  };
  const syncAll = () => {
    const pages = new Set();
    document.querySelectorAll('.kpi[data-kpi-page]').forEach((c) => pages.add(c.dataset.kpiPage));
    pages.forEach((p) => applyRow(p, getSaved(p)));
  };
  if (!window.__zipptoKpiBound) {
    window.__zipptoKpiBound = true;
    const select = (card) => {
      const page = card.dataset.kpiPage;
      const idx = card.dataset.kpiIdx;
      if (!page || idx === undefined) return;
      setSaved(page, idx);
      applyRow(page, idx);
    };
    document.addEventListener('click', (e) => {
      const card = e.target.closest('.kpi[data-kpi-page]');
      if (card) select(card);
    });
    document.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      const card = e.target.closest('.kpi[data-kpi-page]');
      if (!card) return;
      e.preventDefault();
      select(card);
    });
    new MutationObserver(syncAll).observe(document.body, { childList: true, subtree: true });
  }
  syncAll();
})();
</script>""",unsafe_allow_javascript=True)
def title(t,note=None):
    st.markdown(f'<div class="panel-title">{escape(t)}</div>',unsafe_allow_html=True)
    if note:st.caption(note)
def draw(fig,height=280,alt=None,key=None,**kwargs):
    legend=kwargs.pop('legend',dict(orientation='h',y=1.08,x=0,font=dict(size=11)))
    margin=kwargs.pop('margin',dict(l=12,r=20,t=22,b=16))
    fig.update_layout(height=height,paper_bgcolor=PANEL,plot_bgcolor=PANEL,font=dict(color=MUTED,size=12,family='Arial'),margin=margin,legend=legend,hoverlabel=dict(bgcolor=TIP_BG,font_color=TIP_INK,bordercolor=CARD_BORDER),**kwargs)
    fig.update_xaxes(showgrid=False,zeroline=False,automargin=True)
    fig.update_yaxes(gridcolor=GRID,zerolinecolor=ZERO,automargin=True)
    st.plotly_chart(fig,width='stretch',config={'displayModeBar':False,'responsive':True},alt=alt,key=key)
def repeat(x):
    c=x.groupby('customer_id').size()
    return c.ge(2).mean() if len(c) else np.nan
def stats_rows(x,group):
    res=[]
    for name,z in x.groupby(group,sort=True):
        res.append({group:name,'Orders':len(z),'Buyers':z.customer_id.nunique(),'AOV':z.gmv.mean(),'Repeat':repeat(z),'On time':z.on_time.mean(),'Refund':ratio(z.refund_amount.sum(),z.gmv.sum()),'Margin':z.contribution.mean()})
    return pd.DataFrame(res)
def safe_df(df,formats):
    st.dataframe(df,hide_index=True,width='stretch',column_config=formats)
def costs(x,cal):
    # Include full observed allocated cost and unallocated idle store-night cost
    # when the selection covers both groups. There are no idle nights in source.
    fixed=x.allocated_store_cost.sum()+cal.empty_night_cost.sum()
    return fixed
def scope(city,band,week,group):
    z=orders
    if city!='All':z=z[z.city.eq(city)]
    if band in ['Night','Day']:z=z[z.period.eq(band)]
    elif band!='All':z=z[z.hour_band.eq(band)]
    if week!='All':z=z[z.week.eq(int(week))]
    if group!='All':z=z[z.experiment_group.eq(group)]
    cal=calendar
    if city!='All':cal=cal[cal.city.eq(city)]
    if week!='All':cal=cal[cal.week.eq(int(week))]
    if band not in ['Night','All','00–04 Night'] or group!='All':cal=cal.iloc[:0]
    return z,cal

def render_q_chart(q_num,prefix,height=None):
    """Render the business-insight chart for question q_num (1-12) using verified artifacts."""
    if q_num==1:
        total=int(answers[0]['rows'][0]['delivered_orders']);post=len(orders);pre=total-post
        fig=go.Figure()
        for label,val,col in [('Pre-launch (W1–W8)',pre,LAV),('Post-launch (W9–W16)',post,TEAL)]:
            share=val/total*100
            fig.add_bar(y=['All 16 weeks'],x=[val],name=label,orientation='h',marker_color=col,text=[f'{val:,} ({share:.1f}%)'],textposition='inside',insidetextanchor='middle',hovertemplate=f'{label}<br>%{{x:,}} orders ({share:.1f}%)<extra></extra>')
        fig.update_layout(barmode='stack')
        fig.update_xaxes(range=[0,total*1.04],tickformat=',')
        draw(fig,height=height or 160,alt=f'316,981 delivered orders across 16 weeks: {pre:,} pre-launch (45.2%) and {post:,} post-launch (54.8%)',key=f'{prefix}_q1')
        st.caption(f'Total: **{total:,}** delivered orders. Only aggregate pre-launch count is stored locally; post-launch W9–W16 holds {post:,} order-level rows.')
    elif q_num==2:
        df=pd.DataFrame(answers[1]['rows']).sort_values('net_gmv',ascending=True)
        total=df.net_gmv.sum()
        fig=go.Figure(go.Bar(y=[f'#{int(r.rank)} {r.city}' for r in df.itertuples()],x=df.net_gmv/1e6,orientation='h',marker_color=[LIME if r.rank==1 else TEAL if r.rank==2 else LAV for r in df.itertuples()],text=[f'₹{r.net_gmv/1e6:.2f}m ({r.net_gmv/total*100:.1f}%)' for r in df.itertuples()],textposition='outside',cliponaxis=False,hovertemplate='%{y}<br>₹%{x:.2f}m Net GMV<extra></extra>'))
        fig.update_xaxes(tickprefix='₹',ticksuffix='m',range=[0,df.net_gmv.max()/1e6*1.32])
        draw(fig,height=height or 245,alt='Post-launch net GMV by city: Bengaluru #1 (₹32.12m) and Mumbai #2 (₹29.16m) generate 64.4% of total',key=f'{prefix}_q2',showlegend=False)
        top2=df.sort_values('rank').head(2).net_gmv.sum()/total*100
        st.caption(f'Top 2 cities (Bengaluru & Mumbai) drive **{top2:.1f}%** of post-launch Net GMV (₹{total/1e6:.2f}m total).')
    elif q_num==3:
        g=orders.groupby('period').agg(orders=('order_id','size'),gmv=('gmv','sum'),net_rev=('net_revenue','sum'),cm=('contribution','sum'))
        labels=['Net revenue','Gross GMV','Orders'];cols=['net_rev','gmv','orders']
        day_pct=[g.loc['Day',c]/g[c].sum()*100 for c in cols]
        night_pct=[g.loc['Night',c]/g[c].sum()*100 for c in cols]
        fig=go.Figure()
        fig.add_bar(y=labels,x=day_pct,name='Day (04:00–23:59)',orientation='h',marker_color=LAV,text=[f'{v:.1f}%' for v in day_pct],textposition='inside',insidetextanchor='middle',insidetextfont=dict(color='#FFFFFF'),hovertemplate='%{y} · Day<br>%{x:.2f}%<extra></extra>')
        fig.add_bar(y=labels,x=night_pct,name='Night (00:00–03:59)',orientation='h',marker_color=LIME,text=[f'{v:.1f}%' for v in night_pct],textposition='inside',insidetextanchor='middle',insidetextfont=dict(color=LIME_ON),hovertemplate='%{y} · Night<br>%{x:.2f}%<extra></extra>')
        fig.update_layout(barmode='stack')
        fig.update_xaxes(range=[0,100],ticksuffix='%')
        draw(fig,height=height or 245,alt='Night accounts for 16.9% of orders, 14.4% of gross GMV, and 14.3% of net revenue post-launch',key=f'{prefix}_q3')
        st.caption(f'Contribution total (not shown as %): Day **{compact(g.loc["Day","cm"])}** vs Night **{compact(g.loc["Night","cm"])}** — Night loses money despite ~1 in 6 orders.')
    elif q_num==4:
        df=pd.DataFrame(answers[3]['rows']).set_index('period').loc[['Day','Night']].reset_index()
        gap=df.loc[1,'aov']-df.loc[0,'aov'];gap_pct=gap/df.loc[0,'aov']*100
        fig=go.Figure(go.Bar(x=df.period,y=df.aov,marker_color=[LAV,RED],text=[money(v) for v in df.aov],textposition='outside',cliponaxis=False,hovertemplate='%{x}<br>AOV: ₹%{y:.2f}<extra></extra>'))
        fig.update_yaxes(tickprefix='₹',range=[0,df.aov.max()*1.22])
        draw(fig,height=height or 230,alt=f'Night AOV (₹475.08) is ₹100.22 ({gap_pct:.1f}%) lower than Day AOV (₹575.30)',key=f'{prefix}_q4',showlegend=False)
        st.caption(f'Night baskets are **{money(abs(gap))}** smaller ({gap_pct:.1f}%) than Day baskets.')
    elif q_num==5:
        df=pd.DataFrame(answers[4]['rows']).set_index('period').loc[['Day','Night']].reset_index()
        gap=df.loc[1,'on_time_pct']-df.loc[0,'on_time_pct']
        fig=go.Figure(go.Bar(x=df.period,y=df.on_time_pct,marker_color=[LAV,TEAL],text=[f'{v:.2f}%' for v in df.on_time_pct],textposition='outside',cliponaxis=False,hovertemplate='%{x}<br>On-time: %{y:.2f}%<extra></extra>'))
        fig.update_yaxes(ticksuffix='%',range=[0,100])
        draw(fig,height=height or 230,alt=f'Night on-time delivery (80.31%) beats Day (66.58%) by {gap:.2f} percentage points',key=f'{prefix}_q5',showlegend=False)
        st.caption(f'Night SLA beats Day by **+{gap:.2f} pp** — higher speed does not yet offset unit economics.')
    elif q_num==6:
        parts=[]
        for per in ['Day','Night']:
            z=orders[orders.period.eq(per)];n=len(z)
            rev=z.net_revenue.sum()/n
            rider=-z.rider_cost_per_order.sum()/n
            pack=-z.packaging_cost.sum()/n
            store=-(calendar.fixed_cost.sum()/n if per=='Night' else 0.0)
            cm=rev+rider+pack+store
            parts.append((per,[rev,rider,pack,store,cm],z.refund_adjusted_contribution.mean()))
        cats=['Net revenue','Rider cost','Packaging','Night store','Contribution']
        fig=go.Figure()
        for per,vals,col in [(parts[0][0],parts[0][1],LAV),(parts[1][0],parts[1][1],RED)]:
            fig.add_bar(name=per,x=cats,y=vals,marker_color=col,text=[money(v) for v in vals],textposition='outside',cliponaxis=False,hovertemplate=f'{per} · %{{x}}<br>₹%{{y:.2f}} / order<extra></extra>')
        fig.add_hline(y=0,line_color=HLINE,line_width=1.2)
        all_vals=parts[0][1]+parts[1][1]
        fig.update_yaxes(tickprefix='₹',range=[min(all_vals)*1.28,max(all_vals)*1.22])
        draw(fig,height=height or 290,barmode='group',alt='Per-order contribution swings from +₹97.17 by Day to -₹21.52 at Night, driven by ₹58 rider cost and ₹70.23 store cost',key=f'{prefix}_q6')
        st.caption(f'Swing: **−₹{parts[0][1][4]-parts[1][1][4]:.2f}/order**. Refund-adjusted sensitivity: Day **+{money(parts[0][2])}** vs Night **{money(parts[1][2])}** / order.')
    elif q_num==7:
        night=orders[orders.period.eq('Night')]
        cc=night.groupby('city').agg(actual=('order_id','size'),var_cm=('variable_margin','sum')).reset_index()
        cc['fixed']=cc.city.map(calendar.groupby('city').fixed_cost.sum())
        cc['var_per_order']=cc.var_cm/cc.actual
        cc['breakeven']=cc.fixed/cc.var_per_order
        cc['margin']=(cc.var_cm-cc.fixed)/cc.actual
        cc['gap_pct']=(cc.breakeven/cc.actual-1)*100
        cc=cc.sort_values('margin',ascending=True)
        labels=[f'{r.city} ({money(r.margin)})' for r in cc.itertuples()]
        fig=go.Figure()
        fig.add_bar(name='Actual night orders',y=labels,x=cc.actual,orientation='h',marker_color=TEAL,text=[f'{int(v):,}' for v in cc.actual],textposition='outside',cliponaxis=False,hovertemplate='%{y}<br>Actual: %{x:,} orders<extra></extra>')
        fig.add_bar(name='Break-even orders needed',y=labels,x=cc.breakeven,orientation='h',marker_color=RED,text=[f'{v:,.0f} (+{g:.0f}%)' for v,g in zip(cc.breakeven,cc.gap_pct)],textposition='outside',cliponaxis=False,hovertemplate='%{y}<br>Break-even: %{x:,.0f} orders<extra></extra>')
        fig.update_xaxes(range=[0,cc.breakeven.max()*1.32],tickformat=',')
        draw(fig,height=height or 290,barmode='group',alt='City night orders vs break-even volume: Bengaluru needs 4% more orders (-₹1.77/order), Hyderabad needs 105% more (-₹52.14/order)',key=f'{prefix}_q7')
        st.caption('Every city shares identical **₹515,200** night store cost (4 stores × 56 nights × ₹2,300). Volume explains the gap.')
    elif q_num==8:
        night=orders[orders.period.eq('Night')]
        cnt=night.groupby('customer_id').size()
        bins=cnt.clip(upper=6).value_counts().sort_index()
        xlabels=['1 (One-time)','2','3','4','5','6+']
        vals=[int(bins.get(i,0)) for i in range(1,7)]
        total_u=len(cnt);rep_pct=cnt.ge(2).mean()*100
        fig=go.Figure(go.Bar(x=xlabels,y=vals,marker_color=[LAV]+[TEAL]*5,text=[f'{v:,} ({v/total_u*100:.1f}%)' for v in vals],textposition='outside',cliponaxis=False,hovertemplate='%{x} night orders<br>%{y:,} customers<extra></extra>'))
        fig.update_xaxes(title='Night orders per customer (W9–W16)')
        fig.update_yaxes(range=[0,max(vals)*1.24],tickformat=',')
        draw(fig,height=height or 285,alt=f'Night order frequency: {rep_pct:.2f}% ({int(cnt.ge(2).sum()):,} of {total_u:,}) placed 2 or more orders; median is {int(cnt.median())} orders',key=f'{prefix}_q8',showlegend=False)
        exp_rep=night.groupby('experiment_group').apply(lambda z:z.groupby('customer_id').size().ge(2).mean()*100,include_groups=False)
        st.caption(f'**{rep_pct:.2f}%** repeat ({int(cnt.ge(2).sum()):,} / {total_u:,}; median **{int(cnt.median())}**, max **{int(cnt.max())}** orders). Descriptive only — Control **{exp_rep.get("control",np.nan):.1f}%** vs Free delivery **{exp_rep.get("free_delivery",np.nan):.1f}%**.')
    elif q_num==9:
        df=pd.DataFrame(answers[8]['rows']).set_index('period').loc[['Day','Night']].reset_index()
        ratio_x=df.loc[1,'refund_rate_pct']/df.loc[0,'refund_rate_pct']
        gap_pp=df.loc[1,'refund_rate_pct']-df.loc[0,'refund_rate_pct']
        fig=go.Figure(go.Bar(x=df.period,y=df.refund_rate_pct,marker_color=[LAV,RED],text=[f'{v:.2f}%' for v in df.refund_rate_pct],textposition='outside',cliponaxis=False,customdata=np.column_stack([df.refunded_gmv,df.gmv]),hovertemplate='%{x}<br>Refund rate: %{y:.2f}%<br>Refunded: ₹%{customdata[0]:,.0f} of ₹%{customdata[1]:,.0f}<extra></extra>'))
        fig.update_yaxes(ticksuffix='%',range=[0,df.refund_rate_pct.max()*1.28])
        draw(fig,height=height or 230,alt=f'Night refund rate (2.72% of GMV) is {ratio_x:.2f} times Day (1.81%)',key=f'{prefix}_q9',showlegend=False)
        st.caption(f'Night refund share is **+{gap_pp:.2f} pp** (**{ratio_x:.2f}×** Day rate), eroding margin further.')
    elif q_num==10:
        exact=quality['raw_exact_duplicate_rows'];norm=quality['duplicates_removed'];extra=norm-exact
        fig=go.Figure(go.Bar(x=['Exact-row duplicates','Normalized order_id duplicates'],y=[exact,norm],marker_color=[LAV,RED],text=[f'{exact:,}',f'{norm:,} (+{extra:,})'],textposition='outside',cliponaxis=False,hovertemplate='%{x}<br>%{y:,} duplicate rows<extra></extra>'))
        fig.update_yaxes(range=[0,norm*1.28],tickformat=',')
        draw(fig,height=height or 235,alt=f'Exact-row deduplication catches {exact:,} duplicates vs {norm:,} after normalizing timestamps and city names',key=f'{prefix}_q10',showlegend=False)
        st.caption(f'Normalizing UTC/IST and city aliases before deduplicating catches **+{extra:,}** hidden cross-format duplicates.')
    elif q_num==11:
        utc_n=quality['raw_utc'];ist_n=quality['raw_ist'];tot=utc_n+ist_n
        fig=go.Figure(go.Bar(x=['IST (app)','UTC (legacy_pos)'],y=[ist_n,utc_n],marker_color=[TEAL,LIME],text=[f'{ist_n:,} ({ist_n/tot*100:.1f}%)',f'{utc_n:,} ({utc_n/tot*100:.1f}%)'],textposition='outside',cliponaxis=False,hovertemplate='%{x}<br>%{y:,} raw rows<extra></extra>'))
        fig.update_yaxes(range=[0,ist_n*1.25],tickformat=',')
        draw(fig,height=height or 235,alt=f'{utc_n:,} raw rows ({utc_n/tot*100:.1f}%) arrive in UTC and require +05:30 IST shift before night classification',key=f'{prefix}_q11',showlegend=False)
        st.caption('Without shifting UTC rows by +05:30, midnight–04:00 IST orders are misclassified into the wrong hour or launch window.')
    elif q_num==12:
        wk_df=pd.DataFrame(original_exp['weekly'])
        overall_lift=answers[11]['rows'][1]['lift_pct']
        xs=[f'W{int(w)-8}' for w in wk_df.week]
        ys=wk_df.lift_pct
        fig=go.Figure()
        fig.add_scatter(x=xs,y=ys,name='Weekly lift (%)',mode='lines+markers+text',line=dict(color=LIME,width=3),marker=dict(size=8,color=[TEAL if v>=0 else RED for v in ys]),text=[f'{v:+.2f}%' if abs(v)<1 else f'{v:+.1f}%' for v in ys],textposition='top center',cliponaxis=False,customdata=np.column_stack([wk_df.free_delivery,wk_df.control]),hovertemplate='%{x}<br>Lift: %{y:+.2f}%<br>Free: %{customdata[0]:.4f} · Control: %{customdata[1]:.4f}<extra></extra>')
        fig.add_hline(y=0,line_color=HLINE,line_width=1.2)
        fig.add_hline(y=overall_lift,line_dash='dash',line_color=LAV,annotation_text=f'8-wk overall: +{overall_lift:.2f}%',annotation_position='top right',annotation_font_color=LAV)
        fig.update_yaxes(ticksuffix='%',range=[min(-6,ys.min()-6),ys.max()+10])
        draw(fig,height=height or 285,alt=f'Free-delivery order lift fades from +36.57% in week 1 to -0.03% in week 8 (8-week overall +{overall_lift:.2f}%)',key=f'{prefix}_q12',showlegend=False)
        nov=original_exp['novelty']
        st.caption(f'Fading novelty effect: late 4 weeks minus early 4 weeks = **{nov["difference_in_weekly_effect_late_minus_early"]:+.4f}** orders/user/wk (**p={nov["p_value"]:.2e}**).')

def render_quality_charts():
    l,r=st.columns([1.3,1],gap='medium')
    with l:
        with st.container(border=True):
            title('Row reconciliation waterfall (Q10)','From raw export to delivered order fact')
            vals=[quality['raw_rows'],-quality['duplicates_removed'],-quality['test_rows_removed'],-quality['refund_rows'],-quality['cancelled_rows'],0]
            labels=[f"{quality['raw_rows']:,}",f"-{quality['duplicates_removed']:,}",f"-{quality['test_rows_removed']:,}",f"-{quality['refund_rows']:,}",f"-{quality['cancelled_rows']:,}",f"{quality['delivered_rows']:,}"]
            fig=go.Figure(go.Waterfall(x=['Raw rows','Duplicate IDs','Test orders','Refund rows','Cancelled','Delivered'],y=vals,measure=['absolute','relative','relative','relative','relative','total'],increasing={'marker':{'color':TEAL}},decreasing={'marker':{'color':RED}},totals={'marker':{'color':LIME}},text=labels,textposition='outside',cliponaxis=False,connector={'line':{'color':GRID}}))
            fig.update_yaxes(range=[0,quality['raw_rows']*1.18],tickformat=',')
            draw(fig,height=285,alt=f'Reconciliation from {quality["raw_rows"]:,} raw rows to {quality["delivered_rows"]:,} delivered orders after removing duplicates, tests, refunds, and cancellations',key='dq_recon',showlegend=False)
    with r:
        with st.container(border=True):
            title('Raw data hygiene flags (Q10 & Q11)',f'Rows affected out of {quality["raw_rows"]:,} raw records')
            raw_tot=quality['raw_rows']
            items=[('Test rows',quality['raw_test_rows'],LAV),('Exact duplicates',quality['raw_exact_duplicate_rows'],LAV),('Normalized ID duplicates',quality['duplicates_removed'],RED),('UTC timestamps (Q11)',quality['raw_utc'],LIME),('City name aliases',quality['raw_city_alias_rows'],TEAL)]
            fig=go.Figure(go.Bar(y=[x[0] for x in items],x=[x[1] for x in items],orientation='h',marker_color=[x[2] for x in items],text=[f'{x[1]:,} ({x[1]/raw_tot*100:.1f}%)' for x in items],textposition='outside',cliponaxis=False,hovertemplate='%{y}<br>%{x:,} rows<extra></extra>'))
            fig.update_xaxes(range=[0,max(x[1] for x in items)*1.38],tickformat=',')
            draw(fig,height=285,alt='Raw data hygiene issues: city aliases (102,359), UTC timestamps (102,224), normalized ID duplicates (3,702), exact duplicates (1,133), and test rows (917)',key='dq_hygiene',showlegend=False)

# All panels are positioned by Streamlit's own layout engine, not fixed coordinates.
h1,h2,h3=st.columns([1.15,1.75,1.5],vertical_alignment='center')
with h1:
    st.markdown('<div class="brand"><span class="brand-icon">🦉</span><span class="brand-name">zippto</span><span class="brand-sub">Night Owl</span></div>',unsafe_allow_html=True)
with h2:
    page=st.radio('Dashboard view',['Overview','Unit economics','Fee experiment','Report & audit'],horizontal=True,label_visibility='collapsed',key='page')
with h3:
    dcol,tcol=st.columns([1.45,0.95],vertical_alignment='center',gap='small')
    with dcol:
        st.markdown('<div class="date">28 Sep - 22 Nov 2026 · IST</div>',unsafe_allow_html=True)
    with tcol:
        st.toggle(':material/light_mode: Light mode',key='light_mode')

if page in ['Overview','Unit economics']:
    heading='Delivery overview' if page=='Overview' else 'Unit economics'
    subtitle='Delivered orders / Night runs from 00:00 to 03:59 IST' if page=='Overview' else 'INR per delivery / Includes scheduled night store shifts'
    st.markdown(f'<div class="heading">{heading}</div><div class="subheading">{subtitle}</div>',unsafe_allow_html=True)
    f=st.columns(4,gap='small')
    city=f[0].selectbox('City',['All']+CITIES,key='city')
    band=f[1].selectbox('Hour band',list(BANDS),key='band')
    week=f[2].selectbox('Launch week',['All']+WEEKS,format_func=lambda w:'All' if w=='All' else f'W{w-8} (week {w})',key='week')
    group=f[3].selectbox('Experiment group',['All','free_delivery','control'],format_func=lambda g:GROUPS.get(g,g),key='group')
    x,cal=scope(city,band,week,group)
    count=len(x); fixed=costs(x,cal); margin=ratio(x.variable_margin.sum()-fixed,count)
    if not count:st.info('No delivered orders match these filters. Choose another hour band or city.')
    if page=='Overview':
        metric_cards([('Margin / order',money(margin),'◎'),('Orders',num(count),'▣'),('Gross GMV',compact(x.gmv.sum()),'₹'),('Avg. basket',money(mean(x.gmv)),'▤'),('Repeat rate',pct(repeat(x)),'↻'),('On time',pct(mean(x.on_time)),'◷')])
        l,r=st.columns([1.4,1],gap='medium')
        with l:
            with st.container(border=True):
                title('Weekly orders','By delivery fee group')
                fig=go.Figure()
                for raw,label in GROUPS.items():
                    y=x[x.experiment_group.eq(raw)].groupby('week').size()
                    ww=[week] if week!='All' else WEEKS
                    fig.add_scatter(x=[f'W{int(w)-8}' for w in ww],y=[int(y.get(w,0)) for w in ww],name=label,mode='lines+markers',line=dict(color=COLORS[label],width=3),marker=dict(size=7))
                draw(fig)
        with r:
            with st.container(border=True):
                title('Margin per order','Drill from city to store')
                drill=st.radio('Margin breakdown',['City','Store'],horizontal=True,label_visibility='collapsed',key='drill')
                key='city' if drill=='City' else 'store_id'
                m=x.groupby(key).agg(n=('order_id','size'),cm=('contribution','sum')).reset_index()
                if len(cal):m=m.merge(cal.groupby(key).empty_night_cost.sum().rename('idle'),on=key,how='left').fillna({'idle':0});m.cm-=m.idle
                m['margin']=m.cm/m.n;m=m.sort_values('margin')
                fig=go.Figure(go.Bar(y=m[key],x=m.margin,orientation='h',marker_color=[RED if v<0 else TEAL for v in m.margin],text=[money(v) for v in m.margin],textposition='auto',hovertemplate='%{y}<br>₹%{x:.2f}<extra></extra>'))
                fig.update_xaxes(tickprefix='₹')
                draw(fig,height=245 if drill=='City' else max(245,22*len(m)))
        l,r=st.columns([.85,1.55],gap='medium')
        with l:
            with st.container(border=True):
                title('Orders by hour','IST')
                h=x.groupby('hour').size()
                fig=go.Figure(go.Bar(x=[f'{v:02d}:00' for v in h.index],y=h.values,marker_color=LAV,text=[f'{v:,}' for v in h.values],textposition='outside'))
                draw(fig,height=252)
        with r:
            with st.container(border=True):
                title('City performance','Delivered orders')
                t=stats_rows(x,'city')
                if not t.empty:
                    t=t.rename(columns={'city':'City'}).sort_values('Orders',ascending=False)
                    for k in ['AOV','Margin']:t[k]=t[k].map(money)
                    for k in ['Repeat','On time','Refund']:t[k]=t[k].map(pct)
                    safe_df(t,{} )
                else:st.caption('No matching rows.')
    else:
        rev=mean(x.net_revenue); rider=mean(x.rider_cost_per_order); pack=mean(x.packaging_cost);store=ratio(fixed,count);variable=mean(x.variable_margin)
        metric_cards([('Margin / order',money(margin),'◎'),('Net revenue',money(rev),'₹'),('Rider',money(rider),'♧'),('Packaging',money(pack),'◇'),('Store cost',money(store),'▣'),('CM before stores',money(variable),'↗')])
        l,r=st.columns([1.35,1],gap='medium')
        with l:
            with st.container(border=True):
                title('From goods to contribution','Per order · INR')
                goods=mean(x.net_revenue-x.delivery_fee);fee=mean(x.delivery_fee)
                vals=[goods,fee,-rider,-pack,-store,0]
                fig=go.Figure(go.Waterfall(x=['Goods','Delivery fee','Rider','Packaging','Store','Total'],y=vals,measure=['absolute','relative','relative','relative','relative','total'],increasing={'marker':{'color':TEAL}},decreasing={'marker':{'color':RED}},totals={'marker':{'color':LAV}},text=[money(v) for v in vals[:-1]]+[money(margin)],textposition='outside',connector={'line':{'color':GRID}}))
                draw(fig)
        with r:
            with st.container(border=True):
                title('Revenue and cost by city','Per order · INR')
                t=x.groupby('city').agg(n=('order_id','size'),revenue=('net_revenue','mean'),rider=('rider_cost_per_order','sum'),pack=('packaging_cost','sum'),store=('allocated_store_cost','sum')).reset_index()
                t['cost']=(t.rider+t.pack+t.store)/t.n
                if len(cal):t['cost']+=t.city.map(cal.groupby('city').empty_night_cost.sum()).fillna(0)/t.n
                fig=go.Figure()
                fig.add_bar(x=t.city,y=t.revenue,name='Revenue',marker_color=TEAL)
                fig.add_bar(x=t.city,y=t.cost,name='Cost',marker_color=LAV)
                draw(fig,barmode='group')
        with st.container(border=True):
            title('Store performance','Highest margin per order first')
            t=x.groupby(['store_id','city']).agg(Orders=('order_id','size'),AOV=('gmv','mean'),Discount=('discount','mean'),Fee=('delivery_fee','mean'),Revenue=('net_revenue','mean'),Rider=('rider_cost_per_order','mean'),Pack=('packaging_cost','mean'),Store_cost=('allocated_store_cost','sum'),Total_CM=('contribution','sum')).reset_index()
            if len(cal):t=t.merge(cal.groupby('store_id').empty_night_cost.sum().rename('idle'),on='store_id',how='left').fillna({'idle':0});t.Store_cost+=t.idle;t.Total_CM-=t.idle;t=t.drop(columns='idle')
            t['Store_cost']=t.Store_cost/t.Orders;t['CM / order']=t.Total_CM/t.Orders
            t=t.sort_values('CM / order',ascending=False).rename(columns={'store_id':'Store','city':'City','Store_cost':'Store cost','Total_CM':'Total CM'})
            for k in ['AOV','Discount','Fee','Revenue','Rider','Pack','Store cost','Total CM','CM / order']:t[k]=t[k].map(money)
            safe_df(t,{})
    st.markdown('<div class="footer">Goods contribution = 22% of GMV after discounts. Store costs use original store-night allocation; filters never redistribute those costs. Repeat rate describes the selected slice.</div>',unsafe_allow_html=True)

elif page=='Fee experiment':
    st.markdown('<div class="heading">Free delivery experiment</div><div class="subheading">Night orders / Includes all assigned users with no purchases</div>',unsafe_allow_html=True)
    f=st.columns(2)
    city=f[0].selectbox('City',['All']+CITIES,key='exp_city')
    week=f[1].selectbox('Launch week',['All']+WEEKS,format_func=lambda w:'All' if w=='All' else f'W{w-8} (week {w})',key='exp_week')
    a=users if city=='All' else users[users.city.eq(city)]
    night=orders[orders.period.eq('Night') & orders.customer_id.isin(a.customer_id)]
    z=night if week=='All' else night[night.week.eq(week)]
    summary=z.groupby('customer_id').agg(orders=('order_id','size'),gmv=('gmv','sum'),variable=('variable_margin','sum'),cm=('contribution','sum')).reset_index()
    cohort=a.merge(summary,on='customer_id',how='left').fillna({'orders':0,'gmv':0,'variable':0,'cm':0})
    # Unobserved idle cost is zero in the supplied dataset. If present, full arm-level
    # idle-cost allocation would need an explicit allocation convention.
    rows=[]
    for raw,label in GROUPS.items():
        g=cohort[cohort.experiment_group.eq(raw)]
        rows.append({'Group':label,'Users':len(g),'Orders':int(g.orders.sum()),'Orders / user':g.orders.mean(),'Conversion':g.orders.gt(0).mean(),'2+ orders':g.orders.ge(2).mean(),'AOV':ratio(g.gmv.sum(),g.orders.sum()),'Variable / user':g.variable.mean(),'CM / user':g.cm.mean()})
    t=pd.DataFrame(rows).set_index('Group')
    control=t.loc['Control'];free=t.loc['Free delivery']
    lift=free['Orders / user']/control['Orders / user']-1
    conv=(free.Conversion-control.Conversion)*100
    var_delta=free['Variable / user']-control['Variable / user']
    # User-level log-rate-ratio interval with independent groups, delta method.
    g1=cohort[cohort.experiment_group.eq('free_delivery')].orders
    g0=cohort[cohort.experiment_group.eq('control')].orders
    se=np.sqrt(g1.var(ddof=1)/(len(g1)*g1.mean()**2)+g0.var(ddof=1)/(len(g0)*g0.mean()**2))
    low,high=np.exp(np.log(1+lift)+np.array([-1,1])*1.96*se)-1
    p=stats.ttest_ind(g1,g0,equal_var=False).pvalue
    metric_cards([('Order lift',f'{lift*100:+.2f}%','↗'),('Assigned users',num(len(a)),'♙'),('Free orders / user',num(free['Orders / user'],4),'▣'),('Control orders / user',num(control['Orders / user'],4),'▣'),('Conversion Δ',f'{conv:+.2f} pp','↻'),('Variable CM Δ / user',money(var_delta),'₹')])
    l,r=st.columns([1.35,1],gap='medium')
    with l:
        with st.container(border=True):
            title('Night orders per assigned user','Weekly')
            fig=go.Figure();wdata={}
            for raw,label in GROUPS.items():
                n=a.experiment_group.eq(raw).sum()
                y=night[night.experiment_group.eq(raw)].groupby('week').size().reindex(WEEKS,fill_value=0)/n
                wdata[raw]=y
                fig.add_scatter(x=[f'W{w-8}' for w in WEEKS],y=y,name=label,line=dict(color=COLORS[label],width=3),mode='lines+markers',marker=dict(size=7))
            draw(fig)
    with r:
        with st.container(border=True):
            title('Additional orders per 1,000 users','Weekly · free delivery minus control')
            diff=(wdata['free_delivery']-wdata['control'])*1000
            fig=go.Figure(go.Bar(x=[f'W{w-8}' for w in WEEKS],y=diff,marker_color=[TEAL if v>=0 else RED for v in diff],text=[f'{v:+.1f}' for v in diff],textposition='outside',cliponaxis=False))
            fig.update_yaxes(range=[min(-2,diff.min()-4),max(4,diff.max()+6)])
            draw(fig)
    with st.container(border=True):
        title('Weekly relative lift — novelty fade check (Q12)',f'{city} · free delivery vs control (%) · all eight launch weeks')
        ctrl_s=wdata['control'];free_s=wdata['free_delivery']
        lift_s=pd.Series(np.where(ctrl_s>0,(free_s/ctrl_s-1)*100,np.nan),index=WEEKS)
        valid=lift_s.dropna()
        fig=go.Figure(go.Scatter(x=[f'W{w-8}' for w in WEEKS],y=lift_s,name='Weekly lift (%)',mode='lines+markers+text',line=dict(color=LIME,width=3),marker=dict(size=8,color=[TEAL if (np.isfinite(v) and v>=0) else RED for v in lift_s]),text=[('—' if not np.isfinite(v) else (f'{v:+.2f}%' if abs(v)<1 else f'{v:+.1f}%')) for v in lift_s],textposition='top center',cliponaxis=False,hovertemplate='%{x}<br>Lift: %{y:+.2f}%<extra></extra>'))
        fig.add_hline(y=0,line_color=HLINE,line_width=1.2)
        if city=='All':
            all_lift=answers[11]['rows'][1]['lift_pct']
            fig.add_hline(y=all_lift,line_dash='dash',line_color=LAV,annotation_text=f'8-wk overall: +{all_lift:.2f}%',annotation_position='top right',annotation_font_color=LAV)
        if len(valid):
            fig.update_yaxes(ticksuffix='%',range=[min(-6,valid.min()-7),valid.max()+11])
        draw(fig,height=235,alt=f'Weekly free-delivery relative lift for {city}, showing whether demand uplift fades across weeks 1 to 8',key='exp_lift_pct',showlegend=False)
    with st.container(border=True):
        title('Experiment groups','Night orders only')
        disp=t.reset_index()
        for k in ['Conversion','2+ orders']:disp[k]=disp[k].map(pct)
        disp['Orders / user']=disp['Orders / user'].map(lambda x:num(x,4))
        for k in ['AOV','Variable / user','CM / user']:disp[k]=disp[k].map(money)
        safe_df(disp,{})
    st.markdown(f'<div class="insight"><b>{escape(city)} · {"All eight weeks" if week=="All" else "Week "+str(week-8)}</b><br>Orders rose {lift*100:+.2f}% (95% CI {low*100:+.2f}% to {high*100:+.2f}%; frequency difference p={p:.3g}). Variable margin changed by {money(var_delta)} per assigned user. Weekly charts show the selected city across all eight weeks, so the full trend remains visible.</div>',unsafe_allow_html=True)
    st.markdown('<div class="footer">Assignment was randomized at user level. The test evaluates fee waivers, not whether opening overnight causes long-term habits.</div>',unsafe_allow_html=True)
else:
    st.markdown('<div class="heading">Report & audit</div><div class="subheading">Competition deliverables and reproducible business answers</div>',unsafe_allow_html=True)
    st.download_button('Download final business report (PDF)',(ROOT/'outputs/Zippto_Night_Owl_Final_Report.pdf').read_bytes(),'Zippto_Night_Owl_Final_Report.pdf','application/pdf')
    metric_cards([('Cleaned delivered',f"{quality['delivered_rows']:,}",'✓'),('Duplicates removed',f"{quality['duplicates_removed']:,}",'▤'),('UTC raw rows',f"{quality['raw_utc']:,}",'◷'),('Store nights',f"{quality['enabled_store_nights']:,}",'▣')])
    tabs=st.tabs(['12 business answers','Data quality','Bonus analysis'])
    with tabs[0]:
        st.caption('**Priority visual insights across the 12 questions** — Q6, Q7, Q12, Q8, and Q9 carry the strongest CFO story and lacked dedicated visual comparisons elsewhere in the dashboard; Q10 & Q11 appear in **Data quality**.')
        c1,c2=st.columns(2,gap='medium')
        with c1:
            with st.container(border=True):
                title('Q6 · Day vs night unit economics','Priority #1 · INR per delivered order (incl. store-night cost)')
                render_q_chart(6,'top')
        with c2:
            with st.container(border=True):
                title('Q7 · Night orders vs break-even by city','Priority #2 · Actual orders vs volume needed to break even')
                render_q_chart(7,'top')
        c1,c2=st.columns(2,gap='medium')
        with c1:
            with st.container(border=True):
                title('Q8 · Night customer repeat & frequency','Priority #3 · Repeat rate & order count distribution (W9–W16)')
                render_q_chart(8,'top')
        with c2:
            with st.container(border=True):
                title('Q12 · Free-delivery weekly lift fade','Priority #4 · % lift decays from W1 (+36.6%) to W8 (−0.03%)')
                render_q_chart(12,'top')
        c1,c2,c3=st.columns(3,gap='medium')
        with c1:
            with st.container(border=True):
                title('Q4 · Average order value','Day vs Night gross basket (₹)')
                render_q_chart(4,'top')
        with c2:
            with st.container(border=True):
                title('Q5 · On-time delivery rate','Day vs Night SLA (%)')
                render_q_chart(5,'top')
        with c3:
            with st.container(border=True):
                title('Q9 · Refund rate (% of GMV)','Day vs Night refund leakage')
                render_q_chart(9,'top')
        c1,c2=st.columns(2,gap='medium')
        with c1:
            with st.container(border=True):
                title('Q3 · Night share vs day share','Share of orders, gross GMV, and net revenue (%)')
                render_q_chart(3,'top')
        with c2:
            with st.container(border=True):
                title('Q2 · Net GMV by city','Post-launch ranked Net GMV (₹ millions)')
                render_q_chart(2,'top')
        st.subheader('All 12 questions, charts & SQL')
        for idx,ans in enumerate(answers,start=1):
            with st.expander(ans['question']):
                render_q_chart(idx,'exp',height=210 if idx in (1,4,5,9,10,11) else 260)
                st.dataframe(pd.DataFrame(ans['rows']),hide_index=True,width='stretch')
                st.code(ans['query'],language='sql')
    with tabs[1]:
        render_quality_charts()
        st.json(quality)
        st.caption('Cleaned rows reconcile to all raw rows after deduplication, excluding test and cancelled orders and linking refunds.')
    with tabs[2]:
        st.subheader('Daytime spillover and four-week forecast')
        st.dataframe(pd.DataFrame(original_exp['spillover']),hide_index=True,width='stretch')
        st.dataframe(pd.DataFrame(original_exp['forecast']),hide_index=True,width='stretch')
        st.caption('Forecast is an illustrative recent four-week mean; the cohort comparison is descriptive.')
        q=st.text_input('Ask the data: enter a business question number (1–12)','12')
        if q.isdigit() and 1<=int(q)<=12:
            idx=int(q);ans=answers[idx-1];st.write(ans['question']);render_q_chart(idx,'ask');st.dataframe(pd.DataFrame(ans['rows']),hide_index=True,width='stretch');st.code(ans['query'],language='sql')
