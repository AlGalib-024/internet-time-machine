import io
import json
import unittest
from app import lookup


def fake(snap):
    return lambda *a, **kw: io.BytesIO(json.dumps({'archived_snapshots':snap}).encode())


class Tests(unittest.TestCase):
    def test_capture(self):
        snap = dict(timestamp='20060101235959', available=True, status='200',
                    url='http://web.archive.org/web/20060101235959/http://example.org/')
        result = lookup('example.org','2005',fake(dict(closest=snap)))
        self.assertEqual(result['date'],'01 Jan 2006')
        self.assertTrue(result['link'].startswith('https://web.archive.org/'))
        snap['url']='https://other.example/'
        self.assertEqual(lookup('example.org','2005',fake(dict(closest=snap)))['state'],'offline')

    def test_missing(self):
        self.assertEqual(lookup('example.org','2005',fake({}))['state'],'missing')

    def test_timeout(self):
        def timeout(*a, **kw):
            raise TimeoutError
        result = lookup('example.org','2005',timeout)
        self.assertEqual(result['state'],'offline')
        self.assertIn('2005*/https://example.org',result['calendar'])

    def test_invalid(self):
        for site, year in [('bad','2005'),('ftp://example.org','2005'),('example.org','1990')]:
            with self.assertRaises(ValueError):
                lookup(site,year)
