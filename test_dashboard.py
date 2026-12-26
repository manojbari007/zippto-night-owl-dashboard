"""Verify the four responsive app views and filtering with Streamlit AppTest."""
from pathlib import Path
import json,pandas as pd,numpy as np
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parent
d=pd.read_parquet(ROOT/'data/orders_post.parquet')
a=pd.read_parquet(ROOT/'data/assignments.parquet')
q=json.loads((ROOT/'outputs/quality.json').read_text())
night=d[d.period.eq('Night')]
assert len(d)==173726 and len(night)==29343 and len(a)==42000
assert round(night.contribution.mean(),2)==-21.52
assert round(d[d.period.eq('Day')].contribution.mean(),2)==97.17
assert q['duplicates_removed']==3702
def verify(app,label):
    assert not app.exception, (label,[x.value for x in app.exception])
    print('PASS',label)
app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=60).run()
verify(app,'overview default')
assert any('29,343' in x.value for x in app.markdown)
assert any('-₹21.52' in x.value for x in app.markdown)
app.selectbox[0].set_value('Hyderabad').run();verify(app,'city filter')
assert any('5,061' in x.value for x in app.markdown)
app.selectbox[1].set_value('04–06').run();verify(app,'empty overview')
app.radio[0].set_value('Unit economics').run();verify(app,'empty unit economics')
app.selectbox[1].set_value('Night').run();verify(app,'night unit economics')
app.radio[0].set_value('Fee experiment').run();verify(app,'fee experiment')
assert any('+14.85%' in x.value for x in app.markdown)
app.selectbox[0].set_value('Mumbai').run();verify(app,'experiment city')
app.selectbox[1].set_value(16).run();verify(app,'experiment week')
app.radio[0].set_value('Report & audit').run();verify(app,'report and audit')
