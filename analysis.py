"""Reproducible Zippto analysis. Run python analysis.py [raw folder]."""
import sys, json, sqlite3, urllib.request, zipfile, io
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'outputs'; DATA=ROOT/'data'; OUT.mkdir(exist_ok=True); DATA.mkdir(exist_ok=True)
LAUNCH=pd.Timestamp('2026-09-28'); END=pd.Timestamp('2026-11-23')
URL='https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip'
def load(raw):
    return pd.read_csv(raw)
def source():
    if len(sys.argv)>1:return Path(sys.argv[1])
    raw=DATA/'raw';raw.mkdir(exist_ok=True)
    if not (raw/'orders.csv').exists():
        with urllib.request.urlopen(URL,timeout=120) as f:
            with zipfile.ZipFile(io.BytesIO(f.read())) as z:
                for name in ['orders.csv','customers.csv','stores.csv','riders.csv','experiment_assignment.csv','cost_rider_by_hour.csv','cost_sheet.json','questions.md','README.md']:
                    (raw/name).write_bytes(z.read(name))
    return raw
def clean(raw):
    o=load(raw/'orders.csv'); raw_n=len(o)
    stores=load(raw/'stores.csv'); customers=load(raw/'customers.csv'); riders=load(raw/'riders.csv'); a=load(raw/'experiment_assignment.csv')
    cost=json.loads((raw/'cost_sheet.json').read_text()); rider=load(raw/'cost_rider_by_hour.csv')
    utc=o.created_at.str.endswith('Z')
    assert utc.equals(o.source_system.eq('legacy_pos'))
    ts=pd.to_datetime(o.created_at,format='mixed',utc=True)
    # Naive input is already IST; UTC input must shift by +05:30.
    o['placed_at']=ts.dt.tz_localize(None)+pd.to_timedelta(utc.astype(int)*330,unit='m')
    mapping={'bangalore':'Bengaluru','blr':'Bengaluru','bengaluru':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai','gurgaon':'Gurugram','gurugram':'Gurugram','hyd':'Hyderabad','hyderabad':'Hyderabad'}
    normalized=o.city.str.strip().str.lower().map(mapping)
    assert normalized.notna().all()
    aliases=int(o.city.ne(normalized).sum()); o['city']=normalized
    exact=int(pd.read_csv(raw/'orders.csv').duplicated().sum())
    duplicates=int(o.duplicated('order_id').sum())
    # Verify all non-source attributes agree after normalizing timestamp and city.
    normalized_cols=[c for c in o.columns if c not in ['created_at','source_system']]
    assert len(o[normalized_cols].drop_duplicates())==o.order_id.nunique()
    o=o.drop_duplicates('order_id').copy(); dedup_n=len(o)
    test_n=int(o.is_test.sum()); o=o[~o.is_test].copy(); non_test_n=len(o)
    status=o.status.value_counts().to_dict()
    refund=o[o.status.eq('REFUNDED')].copy()
    refund['parent_id']=refund.order_id.str.replace(r'-R$','',regex=True)
    assert refund.order_id.str.endswith('-R').all() and refund.gmv.lt(0).all()
    refunds=refund.groupby('parent_id').gmv.sum().mul(-1).rename('refund_amount')
    d=o[o.status.eq('DELIVERED')].copy()
    orphan=int((~refund.parent_id.isin(d.order_id)).sum())
    assert orphan==0
    d=d.merge(refunds,left_on='order_id',right_index=True,how='left',validate='one_to_one')
    d['refund_amount']=d.refund_amount.fillna(0)
    assert d.refund_amount.le(d.gmv+0.01).all()
    assert d.placed_at.ge(pd.Timestamp('2026-08-03')).all() and d.placed_at.lt(END).all()
    d=d.merge(stores.rename(columns={'city':'store_city'}),on='store_id',validate='many_to_one')
    assert d.city.eq(d.store_city).all()
    d=d.merge(a[['customer_id','experiment_group']],on='customer_id',validate='many_to_one')
    assert d.customer_id.isin(customers.customer_id).all() and d.rider_id.isin(riders.rider_id).all()
    d['date']=d.placed_at.dt.strftime('%Y-%m-%d');d['hour']=d.placed_at.dt.hour
    d['period']=np.where(d.hour.lt(4),'Night','Day')
    d['hour_band']=pd.cut(d.hour,[-1,3,5,11,17,21,23],labels=['00–04 Night','04–06','06–12','12–18','18–22','22–24']).astype(str)
    d['week']=((d.placed_at.dt.normalize()-pd.Timestamp('2026-08-03')).dt.days//7+1).astype(int)
    d['since_launch']=d.placed_at.ge(LAUNCH)
    d['on_time']=d.delivered_minutes.le(d.promised_minutes).astype(int)
    d['net_gmv']=d.gmv-d.refund_amount
    d=d.merge(rider,on='hour',validate='many_to_one')
    g=cost['gross_margin_on_goods']; package=cost['packaging_cost_per_order']; fixed=cost['night_store_cost_per_store_per_night_inr']
    d['net_revenue']=g*(d.gmv-d.discount)+d.delivery_fee
    d['packaging_cost']=package
    d['variable_margin']=d.net_revenue-d.rider_cost_per_order-d.packaging_cost
    d['refund_adjusted_variable_margin']=d.variable_margin-g*d.refund_amount
    # Build complete enabled store × 56 nights calendar before order join.
    enabled=stores[stores.night_enabled][['store_id','city']]
    dates=pd.DataFrame({'date':pd.date_range(LAUNCH,END-pd.Timedelta(days=1)).strftime('%Y-%m-%d')})
    calendar=enabled.merge(dates,how='cross')
    night=d[d.since_launch & d.period.eq('Night')]
    n=night.groupby(['store_id','date']).size().rename('night_orders').reset_index()
    calendar=calendar.merge(n,on=['store_id','date'],how='left')
    calendar['night_orders']=calendar.night_orders.fillna(0).astype(int);calendar['fixed_cost']=fixed
    calendar['week']=((pd.to_datetime(calendar.date)-pd.Timestamp('2026-08-03')).dt.days//7+1).astype(int)
    calendar['empty_night_cost']=np.where(calendar.night_orders.eq(0),fixed,0)
    allocation=calendar[['store_id','date','night_orders']].copy()
    allocation['allocated_cost']=np.where(allocation.night_orders.gt(0),fixed/allocation.night_orders,0)
    d=d.merge(allocation[['store_id','date','allocated_cost']],on=['store_id','date'],how='left',validate='many_to_one')
    d['allocated_store_cost']=np.where(d.since_launch & d.period.eq('Night'),d.allocated_cost.fillna(0),0)
    d['contribution']=d.variable_margin-d.allocated_store_cost
    d['refund_adjusted_contribution']=d.refund_adjusted_variable_margin-d.allocated_store_cost
    assert np.isclose(d.allocated_store_cost.sum()+calendar.empty_night_cost.sum(),calendar.fixed_cost.sum())
    assert len(d)==d.order_id.nunique()
    quality=dict(raw_rows=raw_n,raw_utc=int(utc.sum()),raw_city_alias_rows=aliases,raw_exact_duplicate_rows=exact,duplicates_removed=duplicates,after_dedup=dedup_n,raw_test_rows=int(pd.read_csv(raw/'orders.csv').is_test.sum()),test_rows_removed=test_n,after_tests=non_test_n,refund_rows=int(status.get('REFUNDED',0)),cancelled_rows=int(status.get('CANCELLED',0)),delivered_rows=len(d),orphan_refunds=orphan,night_orders_disabled_stores=int((~night.night_enabled).sum()),enabled_store_nights=len(calendar),zero_order_store_nights=int(calendar.night_orders.eq(0).sum()),night_fixed_cost=float(calendar.fixed_cost.sum()),zero_order_cost=float(calendar.empty_night_cost.sum()),raw_ist=int((~utc).sum()))
    assert raw_n-duplicates-test_n-status['REFUNDED']-status['CANCELLED']==len(d)
    return d,calendar,a,customers,quality
def execute_sql(d,cal,a,q,raw):
    con=sqlite3.connect(':memory:')
    d.to_sql('orders',con,index=False); cal.to_sql('store_nights',con,index=False); a.to_sql('assignments',con,index=False)
    pd.DataFrame([q]).to_sql('quality',con,index=False)
    pd.read_csv(raw/'orders.csv',usecols=['order_id','source_system','created_at']).to_sql('raw_orders',con,index=False)
    queries=(ROOT/'answers.sql').read_text().split('-- Q')[1:]
    results=[]
    for chunk in queries:
        title,sql=chunk.split('\n',1)
        frame=pd.read_sql_query(sql,con)
        results.append(dict(question=title,query=sql.strip(),rows=json.loads(frame.to_json(orient='records'))))
    return results
def inference(d, cal, a, customers):
    """Intention-to-treat, user-level randomization. Ratio metrics use delta-method SE."""
    post=d[d.since_launch].copy(); night=post[post.period.eq('Night')].copy()
    cohort=a.merge(customers,on='customer_id',validate='one_to_one')
    pre=d[~d.since_launch].groupby('customer_id').agg(pre_orders=('order_id','size'),pre_gmv=('gmv','sum'))
    cohort=cohort.merge(pre,left_on='customer_id',right_index=True,how='left')
    totals=night.groupby('customer_id').agg(night_orders=('order_id','size'),gmv=('gmv','sum'),margin=('contribution','sum'))
    cohort=cohort.merge(totals,left_on='customer_id',right_index=True,how='left').fillna(0)
    day=post[post.period.eq('Day')].groupby('customer_id').size().rename('day_orders')
    cohort=cohort.merge(day,left_on='customer_id',right_index=True,how='left').fillna({'day_orders':0})
    cohort['converted']=cohort.night_orders.gt(0).astype(int)
    # Idle fixed costs have no order/customer owner; allocate evenly across assigned users for ITT fully loaded margin sensitivity.
    cohort['full_margin']=cohort.margin-cal.empty_night_cost.sum()/len(cohort)
    group=cohort.groupby('experiment_group')
    balance_counts=group.size()
    srm=stats.chisquare(balance_counts.values)
    city=pd.crosstab(cohort.city,cohort.experiment_group)
    citytest=stats.chi2_contingency(city)
    balance=[]
    for metric in ['pre_orders','pre_gmv']:
        x=group.get_group('free_delivery')[metric];y=group.get_group('control')[metric]
        sd=np.sqrt((x.var()+y.var())/2)
        balance.append({'metric':metric,'free_delivery':float(x.mean()),'control':float(y.mean()),'smd':float((x.mean()-y.mean())/sd),'p_value':float(stats.ttest_ind(x,y,equal_var=False).pvalue)})
    def comparison(metric,numerator,denominator=None):
        values=[]
        for name in ['free_delivery','control']:
            g=group.get_group(name); x=g[numerator].to_numpy(float); y=np.ones(len(x)) if denominator is None else g[denominator].to_numpy(float)
            ratio=x.mean()/y.mean(); influence=(x-ratio*y)/y.mean(); se2=influence.var(ddof=1)/len(x)
            values.append((ratio,se2))
        (t,ts),(c,cs)=values; diff=t-c;se=np.sqrt(ts+cs);z=diff/se if se else 0
        return dict(metric=metric,free_delivery=t,control=c,difference=diff,ci_low=diff-1.959964*se,ci_high=diff+1.959964*se,p_value=float(2*stats.norm.sf(abs(z))),lift_pct=(100*diff/c if c>0 else None))
    comparisons=[comparison('Conversion (night order ≥1)','converted'),comparison('Night orders / assigned user','night_orders'),comparison('GMV / night order (₹)','gmv','night_orders'),comparison('Margin / night order, active-store cost (₹)','margin','night_orders'),comparison('Margin / assigned user, full cost (₹)','full_margin'),comparison('Day orders / assigned user','day_orders')]
    weekly=[]
    for week in range(9,17):
        w=night[night.week.eq(week)].groupby('experiment_group').size()
        t=w.get('free_delivery',0)/balance_counts['free_delivery'];c=w.get('control',0)/balance_counts['control']
        weekly.append({'week':week,'free_delivery':t,'control':c,'lift_pct':100*(t/c-1) if c else None})
    # A descriptive early vs late comparison on paired per-user weekly averages.
    early=night[night.week.le(12)].groupby('customer_id').size()/4
    late=night[night.week.ge(13)].groupby('customer_id').size()/4
    cohort['change']=cohort.customer_id.map(late).fillna(0)-cohort.customer_id.map(early).fillna(0)
    t=cohort.loc[cohort.experiment_group.eq('free_delivery'),'change']; c=cohort.loc[cohort.experiment_group.eq('control'),'change']
    diff=t.mean()-c.mean(); se=np.sqrt(t.var()/len(t)+c.var()/len(c))
    novelty={'difference_in_weekly_effect_late_minus_early':float(diff),'ci_low':float(diff-1.96*se),'ci_high':float(diff+1.96*se),'p_value':float(stats.ttest_ind(t,c,equal_var=False).pvalue)}
    spill=cohort.groupby('converted').agg(users=('customer_id','size'),day_orders_per_user=('day_orders','mean'),pre_orders_per_user=('pre_orders','mean')).reset_index()
    # Forecast from eight observations; simple recent 4-week mean with empirical residual uncertainty, descriptive not causal.
    series=night.groupby('week').size().reindex(range(9,17),fill_value=0)
    training=series.iloc[:-2];prediction=float(training.tail(4).mean())
    holdout_mae=float(np.abs(series.iloc[-2:]-prediction).mean())
    mean=float(series.tail(4).mean());sd=float(series.tail(4).std(ddof=1));half=float(stats.t.ppf(.975,3)*sd*np.sqrt(1+1/4))
    forecast=[{'week':w,'forecast':mean,'low':max(0,mean-half),'high':mean+half} for w in range(17,21)]
    return dict(assigned_users=balance_counts.to_dict(),srm_p=float(srm.pvalue),city_balance_p=float(citytest.pvalue),city_balance=city.reset_index().to_dict('records'),pre_balance=balance,comparisons=comparisons,weekly=weekly,novelty=novelty,spillover=spill.to_dict('records'),forecast=forecast,forecast_holdout_mae=holdout_mae,weekly_actual={str(k):int(v) for k,v in series.items()})
def run():
    raw=source()
    d,cal,a,customers,q=clean(raw)
    results=execute_sql(d,cal,a,q,raw); experiment=inference(d,cal,a,customers)
    cols=['order_id','customer_id','store_id','city','date','hour','hour_band','period','week','experiment_group','gmv','discount','refund_amount','net_gmv','delivery_fee','net_revenue','rider_cost_per_order','packaging_cost','variable_margin','allocated_store_cost','contribution','refund_adjusted_contribution','on_time']
    d.loc[d.since_launch,cols].to_parquet(DATA/'orders_post.parquet',index=False)
    cal.to_csv(DATA/'store_nights.csv',index=False)
    a.merge(customers[['customer_id','city']],on='customer_id',validate='one_to_one')[['customer_id','experiment_group','city']].to_parquet(DATA/'assignments.parquet',index=False)
    (OUT/'answers.json').write_text(json.dumps(results,indent=2))
    (OUT/'quality.json').write_text(json.dumps(q,indent=2))
    (OUT/'experiment.json').write_text(json.dumps(experiment,indent=2))
    print(json.dumps(q,indent=2));print(json.dumps([{k:v for k,v in x.items() if k!='query'} for x in results],indent=2));print(json.dumps(experiment,indent=2))
if __name__=='__main__':run()
