import copy
import unittest
from tailwatch import analyze, number, render


def snapshot():
    return {'captured_at': '2026-12-02T00:00:00+00:00', 'sources': [], 'sha256': 'test',
            'response': {'data': [{'id': 'solana_A', 'attributes': {
                'address': 'A', 'name': '<script>alert(1)</script>',
                'reserve_in_usd': '100000', 'volume_usd': {'h24': '1000000'},
                'price_change_percentage': {'h24': '-30'}}}]}}


class Tests(unittest.TestCase):
    def test_missing_not_zero(self):
        s = snapshot()
        s['response']['data'][0]['attributes']['reserve_in_usd'] = None
        row = analyze(s)['rows'][0]
        self.assertIsNone(row['volume_liquidity_ratio'])
        self.assertIn('Liquidity unavailable', row['flags'])
        self.assertNotIn('Liquidity below $50,000', row['flags'])

    def test_loss_and_boundary(self):
        old = snapshot()
        new = copy.deepcopy(old)
        new['response']['data'][0]['attributes']['reserve_in_usd'] = '75000'
        row = analyze(new, old)['rows'][0]
        self.assertEqual(row['liquidity_change_pct'], -25)
        self.assertIn('Liquidity fell at least 25% since baseline', row['flags'])
        self.assertIn('Absolute 24h price move at least 30%', row['flags'])

    def test_disappearance_is_unknown(self):
        new = snapshot()
        new['response']['data'] = []
        report = analyze(new, snapshot())
        self.assertEqual(report['unavailable_pool_ids'], ['solana_A'])

    def test_zero_and_invalid_numbers(self):
        for value in ['NaN', 'Infinity', '-Infinity', None, 'bad']:
            self.assertIsNone(number(value))
        s = snapshot()
        s['response']['data'][0]['attributes']['reserve_in_usd'] = '0'
        self.assertIsNone(analyze(s)['rows'][0]['volume_liquidity_ratio'])

    def test_html_escapes_untrusted_pool_names(self):
        page = render(analyze(snapshot()))
        self.assertNotIn('<script>', page)
        self.assertIn('&lt;script&gt;', page)


if __name__ == '__main__':
    unittest.main()
