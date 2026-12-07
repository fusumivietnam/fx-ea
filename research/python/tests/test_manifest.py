import unittest
from manifest import validate

class ManifestTest(unittest.TestCase):
    def fixture(self):
        return dict(experiment_id="synthetic", hypothesis_id="H-test", commit="test",
                    data_sha256="a"*64, preset_sha256="b"*64,
                    development_end="2020-01-01", validation_end="2021-01-01",
                    oos_end="2022-01-01")
    def test_valid(self):
        self.assertTrue(validate(self.fixture()))
    def test_overlap(self):
        r=self.fixture(); r["oos_end"]=r["validation_end"]
        with self.assertRaises(ValueError): validate(r)
    def test_missing(self):
        r=self.fixture(); del r["data_sha256"]
        with self.assertRaises(ValueError): validate(r)
    def test_bad_hash(self):
        r=self.fixture(); r["preset_sha256"]="bad"
        with self.assertRaises(ValueError): validate(r)
