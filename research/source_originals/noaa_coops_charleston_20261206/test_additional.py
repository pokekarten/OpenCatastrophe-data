# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Negative and positive shape tests; synthetic observations only."""
import json,unittest,datetime as dt
from validate import validate
class Additional(unittest.TestCase):
 def sample(self):
  return {'metadata':{'id':'8665530','lat':'32.7808','lon':'-79.9236'},'data':[{'t':(dt.datetime(2024,9,27)+dt.timedelta(minutes=6*i)).strftime('%Y-%m-%d %H:%M'),'v':'1.234','q':'v','f':'0,0,0,0'} for i in range(240)]}
 def check_rejected(self,fn):
  d=self.sample();fn(d)
  with self.assertRaises((AssertionError,ValueError,KeyError,TypeError)):validate(json.dumps(d).encode(),None)
 def test_wrong_station(self):self.check_rejected(lambda d:d['metadata'].update(id='8665531'))
 def test_duplicate_time(self):self.check_rejected(lambda d:d['data'][1].update(t=d['data'][0]['t']))
 def test_nan(self):self.check_rejected(lambda d:d['data'][5].update(v='NaN'))
 def test_out_of_bounds(self):self.check_rejected(lambda d:d['data'][5].update(v='999'))
 def test_missing_quality(self):self.check_rejected(lambda d:d['data'][5].pop('q'))
 def test_wrong_coordinates(self):self.check_rejected(lambda d:d['metadata'].update(lat='33.0'))
 def test_valid(self):self.assertEqual(validate(json.dumps(self.sample()).encode(),None)['rows'],240)
if __name__=='__main__':unittest.main()
