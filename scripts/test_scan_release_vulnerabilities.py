import unittest

from scan_release_vulnerabilities import decode_stream, findings, release_toolchain

CONFIG = {"config": {"scanner_name": "govulncheck"}}


def finding(osv, fixed="v1.2.4", **frame):
    result = {"osv": osv, "trace": [{"module": "stdlib", "version": "v1.2.3", **frame}]}
    if fixed:
        result["fixed_version"] = fixed
    return {"finding": result}


class ReleaseVulnerabilityScanTests(unittest.TestCase):
    def test_toolchain_directive_wins_over_go_directive(self):
        self.assertEqual(release_toolchain({"Go": "1.26.0", "Toolchain": "go1.26.12"}), "go1.26.12")
        self.assertEqual(release_toolchain({"Go": "1.26.0"}), "go1.26.0")

    def test_only_symbols_in_the_binary_count(self):
        found = findings([CONFIG, finding("GO-1"), finding("GO-2", package="net"), finding("GO-3", package="net", function="Dial")])
        self.assertEqual(found, {"GO-3": ("stdlib", "v1.2.3", "v1.2.4")})

    def test_unfixed_vulnerability_has_no_fixed_version(self):
        found = findings([CONFIG, finding("GO-1", fixed="", function="Dial")])
        self.assertEqual(found["GO-1"][2], "")

    def test_empty_scan_is_an_error_not_a_pass(self):
        with self.assertRaises(ValueError):
            findings(decode_stream(""))

    def test_decodes_concatenated_messages(self):
        self.assertEqual(list(decode_stream('{"a": 1}\n{\n "b": 2}\n')), [{"a": 1}, {"b": 2}])


if __name__ == "__main__":
    unittest.main()
