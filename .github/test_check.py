import unittest

from check import check


HOME = '<body><a href="privacy.html">Privacy policy</a></body>'
POLICY = (
    '<body>It requests the Google Drive scope <code>drive.file</code>. '
    'It writes client-side <b>encrypted</b> files. '
    'No data is sent\n to any third party. '
    '<a href="https://myaccount.google.com/permissions">Revoke</a></body>'
)


class SiteTest(unittest.TestCase):
    def test_passive_pages(self):
        for name, html in (("index.html", HOME), ("privacy.html", POLICY)):
            check(name, html)
            for fragment in (
                '<script src="https://example.org/a.js"></script>',
                '<script>document.cookie = "id=1"</script>',
                '<img src="https://example.org/pixel">',
                '<a ping="/track" href="#">click</a>',
                '<a href="java&#10;script:track()">click</a>',
                '<p onclick="track()">click</p>',
                '<style>p {background:url(//example.org/pixel)}</style>',
                '<meta http-equiv="set-cookie" content="id=1">',
            ):
                with self.subTest(page=name, fragment=fragment), self.assertRaises(ValueError):
                    check(name, html.replace("<body>", "<body>" + fragment))

    def test_disclosures(self):
        for old, new in (
            ("drive.file", "driveXfile"),
            ("drive.file", "drive.file.readonly"),
            ("drive.file", "<!--drive.file-->"),
            ("drive.file", '<span hidden>drive.file</span>'),
            ("requests", "does not request"),
            ("client-side", "server-side"),
            ("No data", "Data"),
        ):
            with self.subTest(change=new), self.assertRaises(ValueError):
                check("privacy.html", POLICY.replace(old, new))

    def test_plain_language(self):
        for phrase in ("encrypts backups locally", "encrypts backups before upload"):
            html = POLICY.replace("writes client-side <b>encrypted</b> files", phrase)
            html = html.replace("sent\n to any third party", "shared with third parties")
            check("privacy.html", html)
            with self.assertRaises(ValueError):
                check("privacy.html", html.replace("encrypts", "does not encrypt"))

    def test_privacy_link(self):
        with self.assertRaises(ValueError):
            check("index.html", HOME.replace("privacy.html", "missing.html"))


if __name__ == "__main__":
    unittest.main()
