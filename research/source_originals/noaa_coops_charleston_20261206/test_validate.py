# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json,unittest,datetime as dt
from validate import validate
class Test(unittest.TestCase):
 def sample(self):
  return json.dumps({'metadata':{'id':'8665530','lat':'32.7808','lon':'-79.9236'},'data':[{'t':(dt.datetime(2024,9,27)+dt.timedelta(minutes=6*i)).strftime('%Y-%m-%d %H:%M'),'v':'1.234','q':'v','f':'0,0,0,0'} for i in range(240)]}).encode()
 def test_valid(self): self.assertEqual(validate(self.sample(),None)['rows'],240)
 def test_duplicate_keys(self):
  raw=self.sample().replace(b'"v": "1.234"', b'"v": "1.234", "v": "999"', 1)
  with self.assertRaisesRegex(ValueError,'duplicate JSON key'):validate(raw,None)
 def test_hash(self):
  with self.assertRaises(ValueError):validate(self.sample())
 def test_flag(self):
  x=json.loads(self.sample());x['data'][4]['q']='p'
  with self.assertRaises(ValueError):validate(json.dumps(x).encode(),None)
 def test_missing(self):
  x=json.loads(self.sample());x['data'].pop()
  with self.assertRaises(ValueError):validate(json.dumps(x).encode(),None)
if __name__=='__main__':unittest.main()
