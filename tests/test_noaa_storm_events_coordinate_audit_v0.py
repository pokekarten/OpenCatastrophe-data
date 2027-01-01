# SPDX-FileCopyrightText: 2027 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
import json,unittest
from research_runners import noaa_storm_events_relational_audit_v0 as a
from tests.test_noaa_storm_events_relational_audit_v0 import fixture,blobs_for,digest

class CoordinateAudit(unittest.TestCase):
    def test_domain_disposition(self):
        for lat,lon,status in [("","","missing_pair"),("1","","partial_pair"),("NaN","1","invalid_decimal_encoding"),("90.1","0","out_of_range"),("0","-0","zero_pair_review"),("-90","180","within_decimal_degree_domain")]:
            with self.subTest(lat=lat,lon=lon):
                self.assertEqual(a.coordinate_pair_status(lat,lon),status)
    def test_source_roles_and_no_geometry_admission(self):
        t=fixture();t.pop("fatalities")
        t["details"][0].update(BEGIN_LAT="40.1234",BEGIN_LON="-75.55",END_LAT="",END_LON="")
        t["locations"][0].update(LATITUDE="40.1",LONGITUDE="-75.5",LAT2="4000000",LON2="7550000")
        t["locations"][1].update(LATITUDE="90.01",LONGITUDE="15",LAT2="1")
        t["locations"][2].update(LATITUDE="0",LONGITUDE="0",EPISODE_ID="99")
        b=blobs_for(t);r=a.audit_coordinates(b,digest(b))
        self.assertEqual(r["decimal_coordinate_roles"]["location_primary"],{"within_decimal_degree_domain":1,"out_of_range":1,"zero_pair_review":1})
        self.assertEqual(r["location_parent_key_roles"],{"exact_source_keys":2,"episode_mismatch":1})
        self.assertEqual(r["separate_uninterpreted_lat2_lon2"],{"both_present":1,"partial":1,"both_missing":1})
        self.assertFalse(r["source_admission_granted"]);self.assertNotIn("4000000",json.dumps(r))
    def test_pins_and_duplicate_keys(self):
        t=fixture();t.pop("fatalities");b=blobs_for(t)
        with self.assertRaises(a.StormAuditError):a.audit_coordinates(b,{"details":"0"*64,"locations":digest(b)["locations"]})
        t["locations"].append(dict(t["locations"][0]));b=blobs_for(t)
        with self.assertRaises(a.StormAuditError):a.audit_coordinates(b,digest(b))
