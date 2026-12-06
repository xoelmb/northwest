import unittest
from acquire_open import check_url, CONFIG, SafeRedirect
from urllib.request import Request

class AcquisitionURLTests(unittest.TestCase):
    def test_registered_urls(self):
        for provider in CONFIG["datasets"]:
            check_url(provider["url"])
            for target in provider["redirect_urls"]:
                check_url(target)
                self.assertEqual(SafeRedirect().redirect_request(
                    Request(provider["url"]), None, 302, "Found", {}, target
                ).full_url, target)
    def test_rejected_urls(self):
        for url in [
            "http://ficheiros-web.xunta.gal/patrimonio/bic/relacion_bics.ods",
            "https://ficheiros-web.xunta.gal/unknown.ods",
            "https://abertos.xunta.gal.evil.example/file.ods",
            "https://example.com/file.ods",
            "https://user@ficheiros-web.xunta.gal/patrimonio/bic/relacion_bics.ods",
        ]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                check_url(url)

if __name__ == "__main__":
    unittest.main()
