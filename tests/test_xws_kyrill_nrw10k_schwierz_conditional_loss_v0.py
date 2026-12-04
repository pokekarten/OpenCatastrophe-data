# SPDX-FileCopyrightText: 2026 OpenCatastrophe contributors
# SPDX-License-Identifier: Apache-2.0
"""Offline independent arithmetic and source-provenance negative controls."""
from __future__ import annotations

from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch
import sys
import tempfile
import tomllib
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"research_runners"))
import xws_kyrill_nrw10k_schwierz_conditional_loss_v0 as m


def three_site_fixture():
    counties=("05111","05362","05974")
    sites={}
    winds=[]
    for i,ags in enumerate(counties,1):
        k=f"SYN-NRW-{ags}-01-{i:06d}"
        sites[k]=(i*1000,ags)
        winds.append({
            "FictionalLocNumber":k,"KreisAGS2022":ags,
            "KyrillLower95GustMS":"19.000000",
            "KyrillRecalMeanGustMS":"30.000000",
            "KyrillUpper95GustMS":"42.000000",
            "KyrillRawUncontaminatedGustMS":"25.000000",
            "IsActualRVInsuredSite":"false",
            "WindVulnerabilityCalibrated":"false",
        })
    return winds,sites


class SchwierzConditionalTests(unittest.TestCase):
    def test_published_paa_and_mdd_are_interpolated_separately(self):
        self.assertEqual(len(m.KNOTS),12)
        self.assertEqual(m.impact_parts(Decimal("0")),(Decimal(0),Decimal(0)))
        self.assertEqual(m.impact_parts(Decimal("20")),(Decimal(0),Decimal(0)))
        self.assertEqual(m.impact_parts(Decimal("25")),(Decimal("0.001"),Decimal("0.001")))
        self.assertEqual(m.impact_parts(Decimal("30")),(Decimal("0.00676"),Decimal("0.00177515")))
        self.assertEqual(m.impact_parts(Decimal("27.5")),(Decimal("0.00388"),Decimal("0.001387575")))
        self.assertEqual(m.impact_parts(Decimal("100")),(Decimal("1"),Decimal("0.037253")))
        self.assertEqual(m.impact_parts(Decimal("149")),(Decimal("1"),Decimal("0.037253")))

    def test_conditional_one_site_loss_arithmetic_and_uncertainty_factor(self):
        # At 30 m/s: E[D]/TIV = 0.00676 * 0.00177515.
        raw=Decimal("100000000")*Decimal("0.00676")*Decimal("0.00177515")
        self.assertEqual(m.site_loss_cents(Decimal("30"),100000000,Decimal("1")),
                         int((raw*100).to_integral_value()))
        self.assertEqual(m.site_loss_cents(Decimal("30"),100000000,Decimal("0.5")),
                         int((raw*50).to_integral_value()))
        self.assertEqual(m.site_loss_cents(Decimal("30"),100000000,Decimal("2")),
                         int((raw*200).to_integral_value()))
        self.assertEqual(m.site_loss_cents(Decimal("20"),100000000,Decimal("1")),0)

    def test_fails_on_undeclared_multipliers_and_nonphysical_wind(self):
        with self.assertRaisesRegex(m.SensitivityBlocked,"undocumented"):
            m.site_loss_cents(Decimal("30"),1000,Decimal("10"))
        for gust in (Decimal("NaN"),Decimal("-2"),Decimal("151")):
            with self.subTest(gust=gust),self.assertRaises(m.SensitivityBlocked):
                m.impact_parts(gust)
        with self.assertRaises(m.SensitivityBlocked):
            m.site_loss_cents(Decimal("30"),-1,Decimal("1"))

    def test_three_site_county_conservation_all_twelve_counterfactuals(self):
        winds,sites=three_site_fixture()
        with patch.object(m,"EXPECTED_N",3),patch.object(m,"EXPECTED_COUNTIES",3),patch.object(m,"EXPECTED_TIV",6000):
            result=m.simulate(winds,sites)
        self.assertEqual(len(result["results"]),12)
        self.assertEqual(len(result["county_rows"]),36)
        self.assertEqual(result["county_count"],3)
        self.assertTrue(result["conditional_expected_groundup_is_not_stochastic_sampled_GUL"])
        self.assertFalse(result["annual_event_frequency_justified"])
        self.assertFalse(result["gross_net_OEP_AEP_calibrated"])
        totals={(r["historical_wind_source_variant"],r["hypothetical_damage_sensitivity"]):
                 Decimal(r["conditional_expected_groundup_eur"]) for r in result["results"]}
        for scenario in m.STRENGTHS:
            self.assertEqual(totals["recalibrated_lower95",scenario],Decimal("0.00"))
            self.assertGreater(totals["recalibrated_upper95",scenario],
                               totals["recalibrated_mean",scenario])
        for pair,national in totals.items():
            subset=[r for r in result["county_rows"] if
                    (r["HistoricalWindField"],r["SyntheticDamageSensitivity"])==pair]
            self.assertEqual(sum(Decimal(r["ConditionalExpectedGroundupEUR"]) for r in subset),national)

    def test_wrong_site_identity_or_wind_quantile_fails_closed(self):
        base,sites=three_site_fixture()
        bad=deepcopy(base);bad[0]["IsActualRVInsuredSite"]="true"
        wrong=deepcopy(base);wrong[1]["KyrillLower95GustMS"]="43"
        duplicate=deepcopy(base);duplicate[2]["FictionalLocNumber"]=duplicate[0]["FictionalLocNumber"]
        for item in (bad,wrong,duplicate):
            with self.subTest(kind=item),patch.object(m,"EXPECTED_N",3),patch.object(m,"EXPECTED_COUNTIES",3),patch.object(m,"EXPECTED_TIV",6000):
                with self.assertRaises(m.SensitivityBlocked):m.simulate(item,sites)

    def test_wrong_original_hazard_sha_rejected_before_zip_decode(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"bad.zip"
            p.write_bytes(b"hello unauthorized archive")
            with self.assertRaisesRegex(m.SensitivityBlocked,"SHA-256 mismatch"):
                m._zip(p,m.XWS_ZIP_SHA,{"any"},5000000)

    def test_zip_duplicate_and_oversized_members_fail_before_decompression(self):
        import hashlib
        import io
        import warnings
        import zipfile
        for kind in ("duplicate", "oversized"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as td:
                p=Path(td)/"test.zip"
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_DEFLATED) as z:
                        z.writestr("source.csv",b"ok")
                        if kind=="duplicate":
                            z.writestr("source.csv",b"again")
                if kind=="oversized":
                    raw=bytearray(p.read_bytes())
                    with zipfile.ZipFile(io.BytesIO(raw)) as z:
                        offset=z.infolist()[0].header_offset
                    # Patch local and central uncompressed size without inflating.
                    import struct
                    struct.pack_into("<I",raw,offset+22,16_000_001)
                    central=raw.find(b"PK\x01\x02")
                    self.assertGreaterEqual(central,0)
                    struct.pack_into("<I",raw,central+24,16_000_001)
                    p.write_bytes(raw)
                digest=hashlib.sha256(p.read_bytes()).hexdigest()
                with self.assertRaisesRegex(m.SensitivityBlocked,"unsafe, duplicate or oversized"):
                    m._zip(p,digest,{"source.csv"},5_000_000)

    def test_replay_file_bounds_and_symlinks(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"source"; q=Path(td)/"link"
            p.write_bytes(b"1234")
            self.assertEqual(m._bounded_replay_file(p,4),b"1234")
            with self.assertRaises(m.SensitivityBlocked):m._bounded_replay_file(p,3)
            q.symlink_to(p)
            with self.assertRaises(m.SensitivityBlocked):m._bounded_replay_file(q,4)
            p.write_bytes(b"")
            with self.assertRaises(m.SensitivityBlocked):m._bounded_replay_file(p,4)

    def test_replay_requires_exact_source_and_rebuilt_geocoded_oed(self):
        import hashlib
        import json
        raw=b"FictionalLocNumber\nSYN-ONLY\n"
        digest=hashlib.sha256(raw).hexdigest()
        receipt={
            "status":"HISTORICAL_SOURCE_GUST_SITE_CROSSWALK_NOT_GERMANY_CAT_LOSS",
            "historical_physical_storm_count":1,
            "fictional_geocoded_source_physical_site_count":m.EXPECTED_N,
            "fictional_Kreis_count":m.EXPECTED_COUNTIES,
            "fictional_TIV_eur_conserved_not_real_RV":m.EXPECTED_TIV,
            "fictional_OED_zip_SHA256":m.REPLAY_OED_ZIP_SHA,
            "fictional_OED_manifest_SHA256":m.OED_MANIFEST_SHA,
            "source_original_2022_HU_SHA256":m.HU22_SHA,
            "site_hazard_csv_SHA256":digest,
            "source_xws_original_NetCDF_SHA256":dict(m.ORIGINAL_SHA256),
            "actual_RV_insured_site_identity_or_tiv_observed":False,
            "annual_Gross_Net_OEP_AEP_authorized":False,
            "native_Oasis_GUL_IL_RI_ran_for_Kyrill":False,
        }
        with tempfile.TemporaryDirectory() as td,patch.object(m,"XWS_CSV_SHA",digest):
            p=Path(td)/"wind.csv"; q=Path(td)/"receipt.json"; o=Path(td)/"oed.zip"
            p.write_bytes(raw); q.write_text(json.dumps(receipt),encoding="utf-8")
            # Verify source/provenance routing independently of the unchanged OED validator.
            with patch.object(m,"_validated_oed",return_value="validated") as validator:
                self.assertEqual(m.replay_pair(p,q,o),"validated")
                validator.assert_called_once_with(o,m.REPLAY_OED_ZIP_SHA,[{"FictionalLocNumber":"SYN-ONLY"}],receipt)
            for key,bad in (("fictional_OED_zip_SHA256",m.OED_ZIP_SHA),
                            ("source_xws_original_NetCDF_SHA256",{}),
                            ("annual_Gross_Net_OEP_AEP_authorized",True)):
                altered={**receipt,key:bad}
                q.write_text(json.dumps(altered),encoding="utf-8")
                with self.subTest(key=key),self.assertRaises(m.SensitivityBlocked):
                    m.replay_pair(p,q,o)
            q.write_text(json.dumps(receipt),encoding="utf-8")
            p.write_bytes(raw+b"changed")
            with self.assertRaisesRegex(m.SensitivityBlocked,"site gust CSV SHA"):
                m.replay_pair(p,q,o)

    def test_no_site_level_hazard_republished_in_research_summary(self):
        wind,site=three_site_fixture()
        with tempfile.TemporaryDirectory() as td:
            o=Path(td)/"s.json";c=Path(td)/"county.csv"
            with patch.object(m,"EXPECTED_N",3),patch.object(m,"EXPECTED_COUNTIES",3),patch.object(m,"EXPECTED_TIV",6000):
                report=m.simulate(wind,site)
            m.write(o,c,report)
            self.assertTrue(o.exists() and c.exists())
            body=o.read_text()
            self.assertNotIn("FictionalLocNumber",body)
            self.assertNotIn("SYN-NRW-",body)
            self.assertIn('"site_level_original_hazard_and_policy_positions_published": false',body)
            with self.assertRaisesRegex(m.SensitivityBlocked,"fresh"):
                m.write(o,c,m.simulate(wind,site) if False else report)


    def test_original_10k_pinned_source_receipt_and_conditional_amounts(self):
        path=ROOT/"research/observations/xws_kyrill_2007_nrw10k_schwierz_one_event_sensitivity_v0.toml"
        receipt=tomllib.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(receipt["fictional_NRW_site_count"],10000)
        self.assertEqual(receipt["fictional_NRW_Kreis_count"],53)
        self.assertEqual(receipt["fictional_total_TIV_eur"],4826029500)
        self.assertEqual(receipt["county_output_row_count"],636)
        self.assertEqual(receipt["original_source_XWS_10k_hazard_zip_sha256"],m.XWS_ZIP_SHA)
        self.assertEqual(receipt["source_fictional_NRW_10k_oed_zip_sha256"],m.OED_ZIP_SHA)
        self.assertEqual(receipt["results_per_county_csv_sha256"],
                         "d106dac99d6981cd0c4cb3c30839b97f40c5df75aef4076f6b3b3fe01b96c40b")
        expected={
            "recalibrated_lower95":("4.84","13.13","27.25"),
            "recalibrated_mean":("26845.16","53686.91","107374.62"),
            "recalibrated_upper95":("5518768.68","11037541.04","22075083.03"),
            "uncontaminated_raw":("5689.49","11384.17","22763.46"),
        }
        rows=receipt["wind_scenario"]
        self.assertEqual(len(rows),4)
        for row in rows:
            self.assertEqual(tuple(row[key] for key in
                ("loss_reference_0_5_eur","loss_reference_1_0_eur","loss_reference_2_0_eur")),
                expected[row["name"]])
        for marker in (
            "source_annual_event_frequency_established",
            "insured_contract_terms_deductibles_limits_applied",
            "real_RV_assets_tiv_or_loss_observed",
            "Oasis_or_NextGen_native_Kyrill_GUL_IL_RI_executed",
            "annual_gross_net_OEP_AEP_authorized",
            "German_residential_wind_vulnerability_calibrated",
        ):
            self.assertIs(receipt[marker],False)


if __name__=="__main__":
    unittest.main()
